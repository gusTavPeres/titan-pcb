"""Aviso de versão nova: consulta a última Release no GitHub (só stdlib)."""

from __future__ import annotations

import json
import urllib.request

from . import __version__

REPO = "gusTavPeres/titan-pcb"
RELEASES_URL = f"https://github.com/{REPO}/releases/latest"


def _parts(tag: str) -> tuple[int, ...]:
    return tuple(int(p) for p in tag.lstrip("vV").split(".") if p.isdigit())


def is_newer(tag: str, current: str = __version__) -> bool:
    return _parts(tag) > _parts(current)


def newer_release(timeout: float = 5.0) -> str | None:
    """Tag da última Release se for mais nova que esta; None se não houver ou sem rede."""
    req = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/releases/latest",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "titan-pcb"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            tag = json.load(r)["tag_name"]
    except Exception:  # sem rede, repo sem release, limite da API: só não avisa
        return None
    return tag if is_newer(tag) else None
