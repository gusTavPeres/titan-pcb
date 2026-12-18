"""Troca a versão em todos os lugares de uma vez: python tools/bump.py 1.1.0

Depois: anote no CHANGELOG.md, commit, `git tag v1.1.0 && git push --follow-tags`.
O CI testa em Linux/Windows/macOS e só então gera e publica os instaladores.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = {  # arquivo -> padrão com a versão no grupo 2
    "titan_pcb/__init__.py": r'(__version__ = ")([^"]+)(")',
    "pyproject.toml": r'(\nversion = ")([^"]+)(")',  # [project] e [tool.briefcase]
}

new = sys.argv[1].lstrip("v") if len(sys.argv) == 2 else sys.exit(__doc__)
if not re.fullmatch(r"\d+\.\d+\.\d+", new):
    sys.exit("versão deve ser X.Y.Z")
for name, pattern in FILES.items():
    path = ROOT / name
    text, n = re.subn(pattern, rf"\g<1>{new}\g<3>", path.read_text(encoding="utf-8"))
    if not n:
        sys.exit(f"versão não encontrada em {name}")
    path.write_text(text, encoding="utf-8")
    print(f"{name}: {n} ocorrência(s) -> {new}")
