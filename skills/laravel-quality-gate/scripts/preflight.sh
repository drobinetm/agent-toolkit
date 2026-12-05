#!/usr/bin/env bash
# Detect whether the current project can run the quality gate.
# Prints key=value lines (stable, machine-readable). Always exits 0; the caller decides.
#
#   project=laravel|php|other
#   php=ok|missing
#   vendor=present|missing
#   pint=ready|declared-not-installed|missing
#   pint_bin=<path>|none        pint_source=project|tools|global|path|none
#   pint_elsewhere=<path>       (only when not ready here but found in a sibling git worktree)
#   phpstan_bin=<path>|none     phpstan_source=project|tools|global|path|none
#   phpstan_elsewhere=<path>    (same idea)
#   phpstan_config=<file>|none
#   phpstan_missing_includes=<space separated paths>|none
#   larastan=ready|no-config|no-extension|broken-config|declared-not-installed|missing
#
# Tools are searched in: <root>/vendor/bin, <root>/tools/*/vendor/bin, <root>/.tools/*/vendor/bin,
# composer global bin dirs, PATH. Never assume "vendor/bin" is the only place.
# Intentionally no `set -u`/`set -e`: empty arrays/globs must not abort detection (bash 3.2 safe).

root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$root" || exit 0

has_composer_dep() { # package name in composer.json (require or require-dev)
  [ -f composer.json ] && grep -qE "\"$1\"[[:space:]]*:" composer.json
}

find_bin() { # $1 = tool name; prints "path|source" or nothing
  local t="$1" c g p
  [ -x "vendor/bin/$t" ] && { echo "vendor/bin/$t|project"; return; }
  for c in tools/*/vendor/bin/"$t" .tools/*/vendor/bin/"$t"; do
    [ -x "$c" ] && { echo "$c|tools"; return; }
  done
  g=""
  if command -v composer >/dev/null 2>&1; then
    g="$(composer global config bin-dir --absolute --quiet 2>/dev/null)"
  fi
  for c in "$g" "$HOME/.composer/vendor/bin" "$HOME/.config/composer/vendor/bin"; do
    [ -n "$c" ] && [ -x "$c/$t" ] && { echo "$c/$t|global"; return; }
  done
  p="$(command -v "$t" 2>/dev/null || true)"
  [ -n "$p" ] && { echo "$p|path"; return; }
}

find_elsewhere() { # $1 = tool name; look in the other git worktrees of this repo
  local t="$1" wt c
  git worktree list --porcelain 2>/dev/null | sed -n 's/^worktree //p' | while IFS= read -r wt; do
    [ "$wt" = "$root" ] && continue
    for c in "$wt/vendor/bin/$t" "$wt"/tools/*/vendor/bin/"$t"; do
      [ -x "$c" ] && { echo "$c"; break; }
    done
  done | head -n1
}

missing_includes() { # $1 = phpstan config; follows nested includes, lists paths that do not exist
  local queue="$1" seen=" " f dir inc p out=""
  while [ -n "$queue" ]; do
    f="${queue%% *}"; [ "$queue" = "$f" ] && queue="" || queue="${queue#* }"
    case "$seen" in *" $f "*) continue ;; esac
    seen="$seen$f "
    [ -f "$f" ] || continue
    dir="$(dirname "$f")"
    while IFS= read -r inc; do
      [ -z "$inc" ] && continue
      case "$inc" in *%*) continue ;; esac          # %rootDir% etc: cannot resolve statically
      p="$dir/$inc"; p="${p#./}"
      if [ -f "$p" ]; then queue="${queue:+$queue }$p"; else out="${out:+$out }$p"; fi
    done < <(awk '/^includes:/{f=1;next} /^[^[:space:]#]/{f=0} f' "$f" \
             | sed -n -E "s/^[[:space:]]*-[[:space:]]+['\"]?([^'\"[:space:]#]+)['\"]?.*/\1/p")
  done
  echo "${out:-none}"
}

report_tool() { # $1 = tool, $2 = composer package
  local t="$1" pkg="$2" res bin src
  res="$(find_bin "$t")"
  if [ -n "$res" ]; then bin="${res%|*}"; src="${res#*|}"; else bin=none; src=none; fi
  echo "${t}_bin=$bin"; echo "${t}_source=$src"
  if [ "$bin" = none ]; then
    local el; el="$(find_elsewhere "$t")"
    [ -n "$el" ] && echo "${t}_elsewhere=$el"
  fi
}

# Project type
if [ -f artisan ] && [ -f composer.json ]; then project=laravel
elif [ -f composer.json ]; then project=php
else project=other; fi
echo "project=$project"

if command -v php >/dev/null 2>&1; then echo "php=ok"; else echo "php=missing"; fi
if [ -d vendor ]; then echo "vendor=present"; else echo "vendor=missing"; fi

# Pint
pres="$(find_bin pint)"
if [ -n "$pres" ]; then echo "pint=ready"
elif has_composer_dep "laravel/pint"; then echo "pint=declared-not-installed"
else echo "pint=missing"; fi
report_tool pint laravel/pint

# PHPStan + Larastan
cfg=none
for f in phpstan.neon phpstan.neon.dist phpstan.dist.neon; do
  [ -f "$f" ] && { cfg="$f"; break; }
done
echo "phpstan_config=$cfg"
report_tool phpstan phpstan/phpstan

sres="$(find_bin phpstan)"; bin=none; base=""
if [ -n "$sres" ]; then
  bin="${sres%|*}"
  case "$bin" in */vendor/bin/phpstan) base="${bin%/bin/phpstan}" ;; esac
fi

mi=none
[ "$cfg" != none ] && mi="$(missing_includes "$cfg")"
echo "phpstan_missing_includes=$mi"

pkg=no
for d in "$base" vendor; do
  [ -n "$d" ] && { [ -d "$d/larastan/larastan" ] || [ -d "$d/nunomaduro/larastan" ]; } && { pkg=yes; break; }
done
inc=no
[ "$cfg" != none ] && grep -qE 'larastan/(larastan/)?extension\.neon' "$cfg" && inc=yes

if [ "$bin" != none ] && { [ "$pkg" = yes ] || [ "$inc" = yes ]; }; then
  if [ "$cfg" = none ]; then echo "larastan=no-config"
  elif [ "$inc" != yes ]; then echo "larastan=no-extension"       # installed, config lacks the larastan include
  elif [ "$mi" != none ]; then echo "larastan=broken-config"       # config includes files that do not exist
  else echo "larastan=ready"; fi
elif has_composer_dep "larastan/larastan" || has_composer_dep "nunomaduro/larastan" || [ "$inc" = yes ]; then
  echo "larastan=declared-not-installed"
else
  echo "larastan=missing"
fi
exit 0
