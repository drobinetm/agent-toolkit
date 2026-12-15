from pathlib import Path
import re

import pytest

ROOT = Path(__file__).resolve().parents[1]
CV = ROOT / "documents/master/cv.md"


@pytest.mark.skipif(
    not CV.is_file(),
    reason="documents/master/cv.md is personal data and is not committed to the repo",
)
def test_master_cv_exists_and_has_block_ids():
    text = CV.read_text(encoding="utf-8")
    ids = re.findall(r"<!--\s*block:(p\d{4,})\s*-->", text)
    assert ids
    assert len(ids) == len(set(ids))
    assert ids == [f"p{i:04d}" for i in range(1, len(ids) + 1)]


def test_original_template_exists():
    assert (ROOT / "documents/master/template.docx").is_file()


def test_safety_instructions_exist():
    text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "Never invent" in text
    assert "Never overwrite the original DOCX" in text
