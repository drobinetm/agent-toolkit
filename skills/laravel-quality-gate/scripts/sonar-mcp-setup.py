#!/usr/bin/env python3
"""Check and repair the containerized SonarQube MCP config so its analyzers persist.

Why: the sonarsource/sonarqube-mcp container downloads its analyzers (plugins) into
/app/storage at every start. Started with `--rm` and no volume, every start repeats a
download that takes minutes and can fail silently, leaving a language (e.g. PHP) without
analyzer: scans then "succeed" with 0 issues. A persistent volume fixes it.

Commands (stdlib only, python3.8+):
  check                 report configs, volume status and which languages are enabled
  apply [--yes]         plan (default) or perform the repair: patch config + create volume + seed
  wait [--timeout S]    poll running MCP containers until the language analyzer is enabled

The script never prints secrets and never touches env files. `apply` changes nothing
unless --yes is given (the skill passes it only after the user confirmed).
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, time

IMAGE_RE = re.compile(r"sonarsource/sonarqube-mcp|mcp/sonarqube")
STORAGE = "/app/storage"
DEFAULT_VOLUME = "sonarqube-mcp-storage"
HOME = os.path.expanduser("~")


# ---------- helpers ----------
def sh(args, check=False, timeout=120, inp=None):
    r = subprocess.run(args, capture_output=True, text=True, timeout=timeout, input=inp)
    if check and r.returncode != 0:
        raise RuntimeError("%s failed: %s" % (" ".join(args[:3]), r.stderr.strip()[:300]))
    return r


def runtime_name(cmd):
    b = os.path.basename(cmd or "")
    return b if b in ("podman", "docker") else None


def image_index(args):
    for i, a in enumerate(args):
        if IMAGE_RE.search(a):
            return i
    return -1


def has_storage_mount(args):
    for i, a in enumerate(args):
        vals = []
        if a in ("-v", "--volume", "--mount") and i + 1 < len(args):
            vals.append(args[i + 1])
        elif a.startswith("--volume=") or a.startswith("--mount="):
            vals.append(a.split("=", 1)[1])
        elif a.startswith("-v") and len(a) > 2:
            vals.append(a[2:])
        for v in vals:
            if (":" + STORAGE) in v or ("target=" + STORAGE) in v or ("dst=" + STORAGE) in v:
                return True
    return False


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


# ---------- config discovery ----------
class Entry:
    def __init__(self, agent, path, data, container, runtime, args, setter, label):
        self.agent, self.path, self.data = agent, path, data
        self.container, self.runtime, self.args = container, runtime, args
        self.setter, self.label = setter, label

    @property
    def persistent(self):
        return has_storage_mount(self.args)


def find_entries():
    out, notes = [], []

    def claude_server(path, data, servers, label):
        s = servers.get("sonarqube") if isinstance(servers, dict) else None
        if not isinstance(s, dict):
            return
        rt = runtime_name(s.get("command"))
        args = list(s.get("args") or [])
        container = bool(rt) and image_index(args) >= 0

        def setter(new_args, s=s):
            s["args"] = new_args
        out.append(Entry("claude", path, data, container, rt, args, setter, label))

    cj = os.path.join(HOME, ".claude.json")
    d = load_json(cj)
    if d is not None:
        claude_server(cj, d, d.get("mcpServers"), "user")
        for pname, p in (d.get("projects") or {}).items():
            if isinstance(p, dict):
                claude_server(cj, d, p.get("mcpServers"), "project:" + pname)
    mj = os.path.join(os.getcwd(), ".mcp.json")
    d = load_json(mj)
    if d is not None:
        claude_server(mj, d, d.get("mcpServers"), "project-file")

    for op in (os.path.join(HOME, ".config", "opencode", "opencode.json"),
               os.path.join(os.getcwd(), "opencode.json")):
        if not os.path.exists(op):
            continue
        d = load_json(op)
        if d is None:
            notes.append("opencode config %s is not plain JSON (JSONC?): edit it by hand" % op)
            continue
        mcp = d.get("mcp") or {}
        # OpenCode has two layouts: V1 `mcp.<name>` and V2 `mcp.servers.<name>`; files may mix both.
        spots = [("mcp", mcp), ("mcp.servers", mcp.get("servers") if isinstance(mcp.get("servers"), dict) else {})]
        for where, holder in spots:
            s = holder.get("sonarqube")
            if not isinstance(s, dict):
                continue
            cmd = list(s.get("command") or [])
            rt = runtime_name(cmd[0]) if cmd else None
            args = cmd[1:]
            container = bool(rt) and image_index(args) >= 0

            def setter(new_args, s=s, cmd0=cmd[0] if cmd else ""):
                s["command"] = [cmd0] + new_args
            scope = ("user" if op.startswith(HOME) else "project-file") + ":" + where
            out.append(Entry("opencode", op, d, container, rt, args, setter, scope))
    return out, notes


# ---------- containers ----------
def running_containers(rt):
    r = sh([rt, "ps", "--format", "{{.ID}} {{.Image}}"])
    res = []
    for line in r.stdout.splitlines():
        parts = line.split(None, 1)
        if len(parts) == 2 and IMAGE_RE.search(parts[1]):
            res.append(parts[0])
    return res


def storage_mounted(rt, cid):
    """True when the running container has something mounted at /app/storage (a volume or bind)."""
    r = sh([rt, "inspect", cid, "--format", "{{range .Mounts}}{{.Destination}} {{end}}"])
    return STORAGE in r.stdout.split()


def container_state(rt, cid):
    cmd = ("grep -E 'enabled languages' %s/logs/mcp.log 2>/dev/null | tail -1; echo '---'; "
           "ls %s/plugins 2>/dev/null" % (STORAGE, STORAGE))
    r = sh([rt, "exec", cid, "sh", "-c", cmd], timeout=60)
    langs, plugins = [], []
    head, _, tail = r.stdout.partition("---")
    m = re.search(r"enabled languages: \[([^\]]*)\]", head)
    if m:
        langs = [x.strip() for x in m.group(1).split(",") if x.strip()]
    plugins = [x for x in tail.split() if x.endswith(".jar")]
    return langs, plugins


# ---------- commands ----------
def cmd_check(_a):
    entries, notes = find_entries()
    print("entries=%d" % len(entries))
    for n in notes:
        print("note=" + n)
    if not entries:
        print("sonarqube_mcp_config=none")
    rts = set()
    for e in entries:
        print("config=%s agent=%s scope=%s container=%s runtime=%s persistent_storage=%s" % (
            e.path, e.agent, e.label, "yes" if e.container else "no", e.runtime or "none",
            "yes" if e.persistent else "no"))
        if e.runtime:
            rts.add(e.runtime)
    for rt in sorted(rts):
        if not shutil.which(rt):
            print("runtime=%s status=not-installed" % rt)
            continue
        ids = running_containers(rt)
        print("running_containers[%s]=%d" % (rt, len(ids)))
        for cid in ids:
            langs, plugins = container_state(rt, cid)
            print("container=%s php=%s enabled_languages=%s plugins=%d storage_volume=%s" % (
                cid, "enabled" if "PHP" in langs else "NOT-enabled", ",".join(langs) or "none-yet", len(plugins),
                "mounted" if storage_mounted(rt, cid) else "NOT-mounted"))
        if any(e.persistent for e in entries if e.runtime == rt) and ids and not any(storage_mounted(rt, c) for c in ids):
            print("warning=config has the volume but no running container mounts it: the agent still runs the old "
                  "config. Fully restart the agent session (new Claude Code session / restart OpenCode), then re-run check.")


def find_seed_source(rt):
    """Running MCP container whose analyzers include PHP; returns id or None."""
    for cid in running_containers(rt):
        langs, plugins = container_state(rt, cid)
        if "PHP" in langs or any("sonar-php" in p for p in plugins):
            return cid
    return None


def seed_volume(rt, volume, image, source_cid):
    tmp = tempfile.mkdtemp(prefix="sonar-seed-")
    try:
        sh([rt, "cp", "%s:%s/plugins/." % (source_cid, STORAGE), tmp], check=True, timeout=300)
        os.chmod(tmp, 0o755)
        for root, dirs, files in os.walk(tmp):
            for n in files:
                os.chmod(os.path.join(root, n), 0o644)
        sh([rt, "run", "--rm", "-v", "%s:/dst" % volume, "-v", "%s:/src:ro" % tmp,
            "--entrypoint", "sh", image, "-c",
            "mkdir -p /dst/plugins && cp -r /src/. /dst/plugins/ && ls /dst/plugins | wc -l"],
           check=True, timeout=300)
        return True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def write_json_atomic(path, data):
    mode = os.stat(path).st_mode & 0o777
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), prefix=".sonar-setup-")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.chmod(tmp, mode)
    os.replace(tmp, path)


def cmd_apply(a):
    entries, notes = find_entries()
    for n in notes:
        print("note=" + n)
    todo = [e for e in entries if e.container and not e.persistent]
    if not entries:
        print("result=nothing-to-do reason=no-sonarqube-mcp-config (install it first, see references/sonar-mcp.md)")
        return 0
    if not todo:
        print("result=nothing-to-do reason=%s" % (
            "all-container-entries-already-persistent" if any(e.container for e in entries)
            else "sonarqube-mcp-is-not-a-container-config"))
        return 0
    vol = a.volume
    for e in todo:
        i = image_index(e.args)
        new_args = e.args[:i] + ["-v", "%s:%s" % (vol, STORAGE)] + e.args[i:]
        print("plan: %s [%s] %s" % (e.path, e.label, "insert '-v %s:%s' before image" % (vol, STORAGE)))
        print("plan: %s volume create %s (if missing)" % (e.runtime, vol))
        print("plan: seed volume with already-downloaded analyzers from a running MCP container (if any)")
    if not a.yes:
        print("result=dry-run (nothing changed; re-run with --yes after the user confirmed)")
        return 0

    done_vols = set()
    for e in todo:
        rt, image = e.runtime, e.args[image_index(e.args)]
        if not shutil.which(rt):
            print("error=%s not installed" % rt)
            return 1
        if (rt, vol) not in done_vols:
            if sh([rt, "volume", "inspect", vol]).returncode != 0:
                sh([rt, "volume", "create", vol], check=True)
                print("volume=created %s" % vol)
            else:
                print("volume=exists %s" % vol)
            src = find_seed_source(rt)
            if src:
                seed_volume(rt, vol, image, src)
                print("seed=copied analyzers from container %s" % src)
            else:
                print("seed=skipped (no running MCP container has the PHP analyzer; first start will download, can take 20+ min; use `wait`)")
            done_vols.add((rt, vol))
        # patch config: back up, then re-read the file right before writing to
        # minimise the window for races with the agent that also writes it.
        backup = "%s.bak-%s" % (e.path, time.strftime("%Y%m%d-%H%M%S"))
        shutil.copy2(e.path, backup)
        print("backup=" + backup)
        e2 = [x for x in find_entries()[0] if x.path == e.path and x.label == e.label]
        if not e2:
            print("error=entry vanished")
            return 1
        e2 = e2[0]
        if e2.persistent:
            continue
        i = image_index(e2.args)
        e2.setter(e2.args[:i] + ["-v", "%s:%s" % (vol, STORAGE)] + e2.args[i:])
        write_json_atomic(e.path, e2.data)
        chk = [x for x in find_entries()[0] if x.path == e.path and x.label == e.label][0]
        print("patched=%s persistent_storage=%s" % (e.path, "yes" if chk.persistent else "NO"))
        if not chk.persistent:
            return 1
    print("result=applied. NEXT: reconnect the sonarqube MCP (Claude Code: /mcp -> reconnect; OpenCode: restart), then run `wait`.")
    return 0


def cmd_wait(a):
    entries, _ = find_entries()
    rts = sorted({e.runtime for e in entries if e.runtime}) or [x for x in ("podman", "docker") if shutil.which(x)]
    want = a.language.upper()
    deadline = time.time() + a.timeout
    last = ""
    while time.time() < deadline:
        for rt in rts:
            if not shutil.which(rt):
                continue
            for cid in running_containers(rt):
                langs, plugins = container_state(rt, cid)
                if want in langs:
                    print("ready container=%s %s=enabled languages=%s" % (cid, want, ",".join(langs)))
                    return 0
                last = "container=%s languages=%s plugins=%d" % (cid, ",".join(langs) or "none-yet", len(plugins))
        time.sleep(a.interval)
    print("timeout %s analyzer not enabled after %ss (%s). Check %s/logs/mcp.log for 'Failed to download plugin'." % (
        want, a.timeout, last or "no running MCP container", STORAGE))
    return 2


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    ap = sub.add_parser("apply")
    ap.add_argument("--yes", action="store_true", help="perform the changes (after user confirmation)")
    ap.add_argument("--volume", default=DEFAULT_VOLUME)
    wp = sub.add_parser("wait")
    wp.add_argument("--language", default="php")
    wp.add_argument("--timeout", type=int, default=1800)
    wp.add_argument("--interval", type=int, default=20)
    a = p.parse_args()
    try:
        return {"check": cmd_check, "apply": cmd_apply, "wait": cmd_wait}[a.cmd](a) or 0
    except (RuntimeError, subprocess.TimeoutExpired) as ex:
        print("error=%s" % ex)
        return 1


if __name__ == "__main__":
    sys.exit(main())
