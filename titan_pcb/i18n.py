"""Idioma da interface: português (textos-fonte) ou inglês.

`tr("Corrente p/ +{rise} °C", rise="20")` devolve o texto no idioma atual. A
chave é sempre o texto em português, com marcadores {nome}; as traduções em
inglês ficam nos catálogos i18n_*.py (um por grupo de páginas), junto com as
explicações de cada métrica (GLOSSARY, já nos dois idiomas). Só a interface é traduzida: valores
internos (escolhas, títulos das páginas) continuam em português.
"""

from __future__ import annotations

import json
import locale
import os
import re
import sys
from pathlib import Path

LANGUAGES = {"Português": "pt", "English": "en"}
_LANG = "pt"
EN: dict[str, str] = {}
GLOSSARY: dict[str, list[tuple[str, str, str, str]]] = {}  # página -> (termo, texto, term, text)
USED: set[str] | None = None  # os testes ligam isto para registrar as chaves usadas


def set_language(lang: str) -> None:
    global _LANG
    if lang not in ("pt", "en"):
        raise ValueError(f"idioma desconhecido: {lang}")
    _LANG = lang


def language() -> str:
    return _LANG


def default_language() -> str:
    """Português se o sistema estiver em português; senão inglês."""
    for var in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE"):
        if os.environ.get(var):
            return _pick(os.environ[var])
    if hasattr(sys, "getandroidapilevel"):  # Android não tem LANG: pergunta ao Java (Chaquopy)
        try:
            from java.util import Locale

            return _pick(str(Locale.getDefault().getLanguage()))
        except Exception:  # noqa: BLE001 - sem Java, cai no locale do Python
            pass
    try:
        loc = locale.getlocale()[0] or ""  # Windows: "pt_BR" ou "Portuguese_Brazil"
    except ValueError:
        loc = ""
    return _pick(loc)


def _pick(name: str) -> str:
    return "pt" if name.lower().startswith(("pt", "portuguese")) else "en"


def tr(text: str, **values) -> str:
    """Texto no idioma atual, com os marcadores preenchidos."""
    if USED is not None:
        USED.add(text)
    out = EN.get(text, text) if _LANG == "en" else text
    return out.format(**values) if values else out


def glossary(page: str) -> list[tuple[str, str]]:
    """(termo, explicação) das métricas da página, no idioma atual."""
    en = _LANG == "en"
    return [(e[2], e[3]) if en else (e[0], e[1]) for e in GLOSSARY.get(page, [])]


def saved_language(path) -> str:
    """Idioma gravado pela interface; sem arquivo (ou estragado), o do sistema."""
    try:
        lang = json.loads(Path(path).read_text(encoding="utf-8"))["language"]
    except (OSError, ValueError, KeyError, TypeError):
        return default_language()
    return lang if lang in ("pt", "en") else default_language()


def save_language(path, lang: str) -> None:
    path = Path(path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"language": lang}), encoding="utf-8")
    except OSError:
        pass  # ponytail: sem onde gravar, só não lembra na próxima abertura


_PT_MARKS = re.compile(r"[ãõçáéíóúâêôàÃÕÇÁÉÍÓÚÂÊÔ]|\b(?:de|da|das|dos|com|sem|não|para|uma|pela|pelo|entre|"
                       r"cada|também|largura|espessura|corrente|tensão|trilha|furo|placa|camada|abaixo|acima|perto|longe)\b",
                       re.IGNORECASE)


def looks_portuguese(text: str) -> bool:
    """Heurística para os testes: acento do português ou palavra típica."""
    return bool(_PT_MARKS.search(text))


def placeholders(text: str) -> set[str]:
    return set(re.findall(r"\{(\w+)[^}]*\}", text))


def _load_catalogs() -> None:
    import importlib

    for name in ("i18n_core", "i18n_si", "i18n_power", "i18n_geometry", "i18n_circuits"):
        try:
            mod = importlib.import_module(f".{name}", __package__)
        except ModuleNotFoundError as e:
            if e.name != f"{__package__}.{name}":
                raise
            continue
        EN.update(mod.EN)
        GLOSSARY.update(getattr(mod, "GLOSSARY", {}))


_load_catalogs()
