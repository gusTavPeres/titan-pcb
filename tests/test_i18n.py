"""Tradução: todo texto que aparece na tela tem versão em inglês, e nada em inglês sai com cara de português."""

import ast
import importlib
import random
from pathlib import Path

import pytest

from titan_pcb import figures, forms, i18n

ROOT = Path(__file__).resolve().parents[1]
CATALOGS = ["i18n_core", "i18n_si", "i18n_power", "i18n_geometry", "i18n_circuits"]
PAGES = list(range(len(forms.TABS)))


@pytest.fixture
def english():
    i18n.USED = set()
    i18n.set_language("en")
    yield i18n.USED
    i18n.set_language("pt")
    i18n.USED = None


def _shown(texts, where):
    for t in texts:
        assert not i18n.looks_portuguese(t), f"{where}: texto em português no modo inglês: {t!r}"


def _missing(used):
    return sorted(k for k in used if k and k not in i18n.EN)


def _variations(index, n):
    """Padrões + variações aleatórias (como no teste das figuras), em mil e em mm."""
    fields = forms.TABS[index][1]
    rng = random.Random(index)
    for trial in range(n):
        texts = {}
        for key, _, default, *choices in fields:
            if trial and choices and rng.random() < 0.5:
                texts[key] = rng.choice(list(choices[0]))
            elif trial and isinstance(default, (int, float)):
                texts[key] = forms.show_default(type(default)(default * rng.uniform(0.0, 4)))
            else:
                texts[key] = forms.show_default(default)
        units = "mm" if trial % 2 else "mil"
        if units == "mm":
            texts = forms.convert_lengths(fields, texts, True)
        opts = {k: forms.show_default(d) for k, _, d, *_ in forms.OPTION_FIELDS} | {"units": units}
        if trial % 3 == 2:
            opts["etch"] = "nenhum"
        yield texts, opts


@pytest.mark.parametrize("index", PAGES, ids=[t[0] for t in forms.TABS])
def test_page_in_english(index, english):
    title, fields, _, note = forms.TABS[index]
    shown = [forms.page_title(title)] + ([i18n.tr(note)] if note else [])
    for key, label, default, *choices in fields:
        en = i18n.tr(label)
        shown.append(en)
        assert forms.is_length(label) == forms.is_length(en), f"“mil” sumiu (ou apareceu) na tradução de {label!r}"
        if choices:
            assert not isinstance(choices[0], forms.Data) or default in choices[0]
            shown += [forms.choice_text(choices[0], c) for c in choices[0] if not isinstance(choices[0], forms.Data)]
    entries = i18n.GLOSSARY.get(title)
    assert entries, f"sem “Como ler os resultados” para {title!r}"
    for entry in entries:
        assert len(entry) == 4 and all(s.strip() for s in entry), entry
    shown += [s for term, text in i18n.glossary(title) for s in (term, text)]
    ok = 0
    for texts, opts in _variations(index, 80):
        try:
            rows, fig = forms.calculate_with_figure(index, texts, forms.make_options(opts))
        except forms.ERRORS as e:
            shown.append(forms.error_text(e))
            continue
        ok += 1
        shown += [s for row in rows for s in row]
        if fig is not None:
            shown += [it[3] for it in fig.items if it[0] == "text"]
    assert ok, "nenhuma variação calculou"
    _shown(shown, title)
    assert not _missing(english), f"{title}: sem tradução: {_missing(english)}"


def test_options_tables_and_errors_in_english(english):
    shown = []
    for key, label, default, *choices in forms.OPTION_FIELDS:
        shown.append(i18n.tr(label))
        if choices and not isinstance(choices[0], forms.Data):
            shown += [forms.choice_text(choices[0], c) for c in choices[0]]
    for name in forms.TABLES:
        cols, _ = forms.table_rows(name)
        shown += [i18n.tr(name)] + cols
    for e in (ZeroDivisionError(), OverflowError(), ValueError("math domain error")):
        shown.append(forms.error_text(e))
    _shown(shown, "opções/tabelas")
    assert not _missing(english), _missing(english)


def _literal_keys(path):
    """Chaves literais de tr("…") no código-fonte (também os dois lados de um `a if c else b`)."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", getattr(node.func, "attr", None)) == "tr" \
                and node.args:
            arg = node.args[0]
            parts = [arg.body, arg.orelse] if isinstance(arg, ast.IfExp) else [arg]
            for p in parts:
                assert not isinstance(p, ast.JoinedStr), f"{path.name}:{node.lineno}: f-string dentro de tr()"
                if isinstance(p, ast.Constant) and isinstance(p.value, str):
                    yield node.lineno, p.value


def test_every_literal_tr_key_has_english():
    files = sorted((ROOT / "titan_pcb").glob("*.py")) + sorted((ROOT / "titan_pcb_app").rglob("*.py"))
    missing = [f"{f.name}:{line}: {key!r}" for f in files for line, key in _literal_keys(f)
               if key and key not in i18n.EN]
    assert not missing, "\n".join(missing)


def test_catalogs_agree_and_keep_placeholders():
    seen = {}
    for name in CATALOGS:
        try:
            mod = importlib.import_module(f"titan_pcb.{name}")
        except ModuleNotFoundError:
            continue
        for pt, en in mod.EN.items():
            assert i18n.placeholders(pt) == i18n.placeholders(en), f"{name}: marcadores diferentes em {pt!r}"
            assert not i18n.looks_portuguese(en) or pt == en, f"{name}: tradução com cara de português: {en!r}"
            if pt in seen:
                assert seen[pt][1] == en, f"{pt!r}: {seen[pt][0]} diz {seen[pt][1]!r}, {name} diz {en!r}"
            seen[pt] = (name, en)
        for page in getattr(mod, "GLOSSARY", {}):
            assert page in [t[0] for t in forms.TABS], f"{name}: página desconhecida no glossário: {page!r}"
            for _, _, term, text in mod.GLOSSARY[page]:
                _shown([term, text], f"{name}/{page}")


def test_language_switch_and_saved_choice(tmp_path):
    p = tmp_path / "settings.json"
    assert i18n.saved_language(p) in ("pt", "en")
    i18n.save_language(p, "en")
    assert i18n.saved_language(p) == "en"
    p.write_text("{lixo")
    assert i18n.saved_language(p) in ("pt", "en")
    with pytest.raises(ValueError):
        i18n.set_language("xx")
    assert figures.FIGURES  # importa sem ciclo


def test_app_menu_texts_have_english():
    """Os menus padrão do Toga são traduzidos por tabelas em titan_pcb_app/app.py (fora de tr("…"))."""
    tree = ast.parse((ROOT / "titan_pcb_app" / "app.py").read_text(encoding="utf-8"))
    tables = [n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
              and getattr(n.targets[0], "id", "").startswith("MENU_")]
    assert len(tables) == 2
    missing = [v.value for t in tables for v in t.values if v.value not in i18n.EN]
    assert not missing, missing


def test_default_language_from_system(monkeypatch):
    for var in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("LANG", "pt_BR.UTF-8")
    assert i18n.default_language() == "pt"
    monkeypatch.setenv("LANG", "en_US.UTF-8")
    assert i18n.default_language() == "en"
    monkeypatch.delenv("LANG")
    monkeypatch.setattr(i18n.locale, "getlocale", lambda: ("Portuguese_Brazil", "1252"))
    assert i18n.default_language() == "pt"
