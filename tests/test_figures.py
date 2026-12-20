"""Toda figura desenha sem erro, com números finitos e dentro da própria área."""

import math
import random

import pytest

from titan_pcb import figures, forms


def _check(fig):
    assert fig is not None and fig.items, "figura vazia"
    for it in fig.items:
        nums = [v for v in it[1:] if isinstance(v, (int, float)) and not isinstance(v, bool)]
        for p in (it[1] if it[0] in ("poly", "line") else ()):
            nums += list(p)
        assert all(math.isfinite(v) for v in nums), it
        if it[0] in ("poly", "line"):
            for x, y in it[1]:
                assert -6 <= x <= fig.width + 6 and -6 <= y <= fig.height + 6, (it[0], x, y)
        if it[0] == "text":
            assert it[3].strip(), "texto vazio (quebra o measure_text da Toga)"
        if it[0] in ("rect", "circle", "text"):
            x, y = it[1], it[2]
            assert -6 <= x <= fig.width + 6 and -6 <= y <= fig.height + 6, (it[0], x, y)
    assert fig.to_svg().startswith("<svg")


PAGES = [i for i, t in enumerate(forms.TABS) if t[0] in figures.FIGURES]


@pytest.mark.parametrize("index", PAGES, ids=[forms.TABS[i][0] for i in PAGES])
def test_figure_defaults_and_random(index):
    title, fields, _, _ = forms.TABS[index]
    base = {k: forms.show_default(d) for k, _, d, *_ in forms.OPTION_FIELDS}
    rng = random.Random(index)
    drawn = 0
    for trial in range(120):
        texts = {}
        for key, _, default, *choices in fields:
            if trial == 0 or choices and rng.random() < 0.5:
                texts[key] = rng.choice(choices[0]) if choices and trial else forms.show_default(default)
            elif isinstance(default, (int, float)):
                texts[key] = forms.show_default(type(default)(default * rng.uniform(0.2, 4)))
            else:
                texts[key] = forms.show_default(default)
        opts = base | {"units": "mm" if trial % 2 else "mil"}
        if opts["units"] == "mm":
            texts = forms.convert_lengths(fields, texts, True)
        try:
            v = forms._values_in_mil(index, texts, forms.make_options(opts))
            rows = forms.TABS[index][2](v, forms.make_options(opts))
        except forms.ERRORS:
            continue
        fig = figures.FIGURES[title](v, forms.make_options(opts), rows)
        if fig is None:
            continue
        _check(fig)
        drawn += 1
    assert drawn >= 10, f"poucas figuras desenhadas ({drawn})"
