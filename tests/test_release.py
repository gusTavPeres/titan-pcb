"""Travas de release: versão única em todos os alvos e verificador de atualização."""

import re
from pathlib import Path

import titan_pcb
from titan_pcb import update

ROOT = Path(__file__).resolve().parent.parent


def test_version_same_everywhere():
    if not (ROOT / "pyproject.toml").exists():  # dentro do app empacotado (briefcase run --test)
        return
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    versions = set(re.findall(r'\nversion = "([^"]+)"', pyproject))
    assert versions == {titan_pcb.__version__}, versions  # [project] e [tool.briefcase]
    assert f"## {titan_pcb.__version__}" in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")


def test_is_newer():
    assert update.is_newer("v1.0.1", "1.0.0")
    assert update.is_newer("v1.10.0", "1.9.9")
    assert not update.is_newer("v1.0.0", "1.0.0")
    assert not update.is_newer("v0.9.0", "1.0.0")
