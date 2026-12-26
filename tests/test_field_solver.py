"""Impedâncias contra um solucionador de campo 2D (volumes finitos, extrapolação de Richardson), escrito à parte
na revisão de 26/12/2026. Ele próprio erra até 0,4 % contra as soluções exatas. É a referência das linhas internas e
dos pares desde a 1.7: antes o teste era contra o Saturn, e travava também os erros dele."""

import pytest

from titan_pcb import conductor_impedance as ci
from titan_pcb import differential

# (W, H1, H2, cobre, Er, Zo): inclui W largo, Er baixo e alto e planos bem desiguais, onde a IPC-2141 falha
STRIP = [
    (5, 5, 5, 0.7, 4.2, 44.41),
    (17, 10, 10, 0.7, 4.2, 34.14),
    (60, 10, 10, 0.7, 4.2, 13.14),
    (3, 2, 2, 0.7, 4.2, 33.23),
    (5, 5, 15, 0.7, 2.2, 74.29),
    (5, 5, 15, 0.7, 10.2, 34.5),
    (20, 5, 10, 0.7, 3.38, 25.23),
    (6, 3, 40, 0.7, 4.2, 40.06),
    (8, 4, 30, 1.4, 4.2, 38.6),
    (4, 4, 8, 1.4, 4.2, 47.2),
    (40, 5, 15, 0.7, 4.2, 14.32),
]
# (W, dielétrico total, altura do condutor, cobre, Er, Zo)
EMBED = [
    (5, 8, 5, 0.7, 4.2, 60.99),
    (8, 6, 5, 0.7, 4.2, 51.75),
    (20, 8, 5, 0.7, 4.2, 29.02),
    (4, 6, 3, 1.4, 4.2, 49.1),
    (5, 30, 10, 0.7, 4.2, 77.0),
    (10, 12, 10, 0.7, 9.8, 44.28),
]
# (W, H, cobre, Er, Zo)
MICRO = [
    (17, 10, 2.1, 4.6, 49.85),
    (6, 4, 1.4, 4.2, 54.02),
    (100, 59, 2.1, 4.6, 52.02),
    (4, 20, 1.4, 3.5, 129.79),
    (20, 5, 2.1, 10.2, 19.73),
    (3, 3, 0.7, 2.2, 86.44),
]
# (tipo, W, S, H, cobre, Er, Zímpar)
BROAD = [
    ("broadside_shld", 10, 10, 20.0, 0.7, 4.6, 27.02),
    ("broadside_shld", 5, 5, 26.4, 0.7, 4.2, 37.84),
    ("broadside_shld", 20, 8, 50.8, 1.4, 4.2, 21.58),
    ("broadside_nshld", 10, 10, 20.0, 0.7, 4.6, 41.42),
    ("broadside_nshld", 5, 8, 29.4, 0.7, 4.2, 52.03),
    ("broadside_nshld", 15, 5, 47.8, 1.4, 3.5, 21.89),
]
# (tipo, W, S, H, H2, cobre, Er, Zímpar, Zpar)
PAIR = [
    ('edge_ext', 10, 5, 15, None, 2.1, 4.6, 47.02, 103.57),
    ('edge_ext', 12, 6, 59, None, 2.1, 4.6, 50.79, 182.02),
    ('edge_ext', 20, 8, 59, None, 2.1, 4.6, 49.32, 151.11),
    ('edge_ext', 6, 6, 5, None, 1.4, 4.2, 51.1, 69.57),
    ('edge_ext', 15, 10, 8, None, 2.1, 10.2, 28.56, 36.03),
    ('edge_int_sym', 5, 5, 12, None, 0.7, 4.2, 41.78, 52.64),
    ('edge_int_sym', 4, 4, 20, None, 1.4, 4.2, 42.35, 79.17),
    ('edge_int_sym', 10, 6, 10, None, 0.7, 3.5, 29.78, 32.3),
    ('edge_int_asym', 5, 5, 5, 15, 0.7, 4.2, 43.93, 62.63),
    ('edge_int_asym', 4, 3, 10, 20, 0.7, 4.2, 44.19, 103.26),
    ('edge_int_asym', 10, 2, 20, 8, 0.7, 4.2, 29.5, 62.48),
    ('edge_int_asym', 8, 10, 4, 30, 1.4, 3.5, 38.83, 45.5),
    ('edge_embed', 5, 5, 5, 8, 0.7, 4.2, 47.25, 73.25),
    ('edge_embed', 20, 10, 5, 8, 0.7, 4.2, 26.9, 30.93),
    ('edge_embed', 4, 4, 3, 6, 1.4, 4.2, 38.38, 58.2),
    ('edge_embed', 6, 3, 10, 12, 0.7, 4.2, 44.18, 109.91),
]


def _err(got: float, ref: float) -> float:
    return abs(got / ref - 1)


@pytest.mark.parametrize("w,h1,h2,t,er,ref", STRIP)
def test_stripline(w, h1, h2, t, er, ref):
    z = ci.asymmetric_stripline_impedance(w, h1, h2, er, t)["zo_ohm"]
    assert _err(z, ref) < 0.016, z
    assert ci.asymmetric_stripline_impedance(w, h2, h1, er, t)["zo_ohm"] == z  # tanto faz qual plano é o de cima
    if h1 == h2:
        assert ci.stripline_impedance(w, h1, er, t)["zo_ohm"] == pytest.approx(z)


@pytest.mark.parametrize("w,h,t,er,ref", MICRO)
def test_microstrip(w, h, t, er, ref):
    assert _err(ci.microstrip_impedance(w, h, er, 0, t)["zo_ohm"], ref) < 0.012


@pytest.mark.parametrize("kind,w,s,h,t,er,odd", BROAD)
def test_broadside_pair(kind, w, s, h, t, er, odd):
    r = differential.differential_pair(kind, w, s, h, None, er, t, 0.0)
    assert _err(r["zodd_ohm"], odd) < 0.04 and r["warning"] == (t > s / 4)  # cobre grosso perto do meio avisa


def test_pair_warnings_follow_the_nearest_plane():
    pair = differential.differential_pair
    assert not pair("edge_int_asym", 5, 5, 5, 60, 4.2, 0.7)["warning"]  # o plano longe não atrapalha (erro -3 %)
    assert pair("edge_embed", 5, 5, 3, 6, 4.2, 2.8)["warning"]  # 2 oz sobre 3 mil: -14 %
    assert pair("edge_ext", 1.5, 5, 10, None, 4.2, 0.7, 1.4)["warning"]  # trilha mais estreita que o cobre
    assert pair("edge_embed", 10, 5, 5, 5.5, 4.6, 0.7)["uncovered"]
    with pytest.raises(ValueError, match="dielétrico total"):
        pair("edge_embed", 10, 5, 15, 5)
    r = pair("edge_ext", 8, 80, 8, None, 4.6, 0.7, 1.4)
    assert r["zodd_ohm"] <= r["zo_ohm"] <= r["zeven_ohm"]


def test_dual_is_offset_stripline():
    assert ci.dual_stripline_impedance(5, 5, 9.3, 4.2, 0.7)["zo_ohm"] == pytest.approx(
        ci.asymmetric_stripline_impedance(5, 5, 15, 4.2, 0.7)["zo_ohm"])


def test_wider_trace_never_raises_impedance():
    # as fórmulas do Saturn saltavam para cima em W/(H1+H2) = 0,35 e ficavam negativas com W largo
    for f in (lambda w: ci.asymmetric_stripline_impedance(w, 5, 15), lambda w: ci.stripline_impedance(w, 10),
              lambda w: ci.dual_stripline_impedance(w, 5, 10), lambda w: ci.embedded_microstrip_impedance(w, 8, 5)):
        zs = [f(0.5 * 1.1**k)["zo_ohm"] for k in range(70)]
        assert all(a > b > 0 for a, b in zip(zs, zs[1:])), zs


@pytest.mark.parametrize("w,h1,h2,t,er,ref", EMBED)
def test_embedded_microstrip(w, h1, h2, t, er, ref):
    assert _err(ci.embedded_microstrip_impedance(w, h1, h2, er, t)["zo_ohm"], ref) < 0.05


@pytest.mark.parametrize("kind,w,s,h,h2,t,er,odd,even", PAIR)
def test_differential_pair(kind, w, s, h, h2, t, er, odd, even):
    r = differential.differential_pair(kind, w, s, h, h2, er, t, 0.0)
    limit = 0.08 if kind == "edge_embed" else 0.05
    assert _err(r["zodd_ohm"], odd) < limit and r["zdiff_ohm"] == 2 * r["zodd_ohm"]
    assert _err(r["zeven_ohm"], even) < limit + 0.02
    assert r["zodd_ohm"] < r["zo_ohm"] < r["zeven_ohm"] and 0 < r["kb"] < r["kb_unterm"] < 1
