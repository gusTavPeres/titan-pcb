"""Nenhuma entrada, por mais absurda, pode derrubar uma página: só resultado ou erro tratado."""

import random

import pytest

from titan_pcb import forms

JUNK = ["0", "-1", "-0.5", "1e9", "1e-9", "abc", "", "0,5", "1e400", "nan", "inf", "3", "12.5", "250"]


def _random_text(rng, default):
    if rng.random() < 0.15:
        return rng.choice(JUNK)
    if isinstance(default, int):
        return str(rng.randint(-2, 60))
    return f"{rng.uniform(0.01, 300):.3g}"


@pytest.mark.parametrize("index", range(len(forms.TABS)), ids=[t[0] for t in forms.TABS])
def test_page_never_crashes(index):
    rng = random.Random(index)
    _, fields, _, _ = forms.TABS[index]
    base = {k: forms.show_default(d) for k, _, d, *_ in forms.OPTION_FIELDS}
    for trial in range(400):
        texts = {}
        for key, _, default, *choices in fields:
            texts[key] = rng.choice(choices[0]) if choices else _random_text(rng, default)
        opts_txt = dict(base)
        if trial % 3 == 0:  # às vezes as opções também são absurdas
            for key, _, default, *choices in forms.OPTION_FIELDS:
                opts_txt[key] = rng.choice(choices[0]) if choices else _random_text(rng, default)
        try:
            rows = forms.calculate(index, texts, forms.make_options(opts_txt))
        except forms.ERRORS:
            continue
        assert all(isinstance(a, str) and isinstance(b, str) for a, b in rows), (texts, rows)
