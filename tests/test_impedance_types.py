"""Tipos de impedância e par diferencial: coplanar, broadside e o crosstalk "Unsupported", lidos do Saturn V8.48.

As linhas internas e os pares acoplados pela borda deixaram de ser os do Saturn na 1.7: a prova deles é
test_field_solver.py. Cobre: os tipos internos usam só o base (0.5 oz = 0.7 mil).
"""

import pytest

from titan_pcb.conductor_impedance import (
    asymmetric_stripline_impedance,
    coplanar_waveguide_impedance,
    dual_stripline_impedance,
    embedded_microstrip_impedance,
    stripline_impedance,
)
from titan_pcb.differential import KINDS, PROTOCOLS, crosstalk, differential_pair, target_window

KEYS = ("zo_ohm", "lo_nh_in", "co_pf_in", "tpd_ps_in")


def test_embedded_microstrip_warning():
    assert embedded_microstrip_impedance(17, 10, 8, 4.6, 2.8)["warning"]  # 8 + 2.8 >= 10
    assert not embedded_microstrip_impedance(17, 10, 8, 4.6, 0.7)["warning"]


def test_line_constants_are_consistent():
    for r in (stripline_impedance(5, 10), dual_stripline_impedance(5, 10, 8), asymmetric_stripline_impedance(5, 10, 8),
              embedded_microstrip_impedance(5, 10, 8)):
        zo, lo, co, tpd = (r[k] for k in KEYS)
        assert zo == pytest.approx((lo * 1000 / co) ** 0.5) and tpd == pytest.approx((lo * 1000 * co) ** 0.5)
    assert stripline_impedance(5, 10)["tpd_ps_in"] == pytest.approx(181.7685, abs=5e-5)  # 1,017 ns/pé · √4,6


def test_impossible_geometry():
    for f, a in ((stripline_impedance, (0, 10)), (stripline_impedance, (5, -1)), (dual_stripline_impedance, (5, 10, 0)),
                 (asymmetric_stripline_impedance, (5, 10, 0)), (embedded_microstrip_impedance, (-5, 10, 8))):
        with pytest.raises(ValueError, match="maiores que 0"):
            f(*a)


@pytest.mark.parametrize(
    "w,h,g,er,zo",
    [(17, 10, 8, 4.6, 49.5187), (5, 10, 8, 4.6, 86.6408), (10, 5, 8, 4.6, 47.7846), (10, 20, 8, 4.6, 76.2120),
     (10, 10, 1, 4.6, 43.3618), (17, 12, 9, 3.5, 60.9965), (4, 12, 14, 3.5, 117.4091), (25, 8, 14, 3.5, 40.6807)],
)
def test_coplanar_waveguide(w, h, g, er, zo):
    assert coplanar_waveguide_impedance(w, h, g, er)["zo_ohm"] == pytest.approx(zo, abs=5e-5)


# Par diferencial, padrão do Saturn: W=10, S=5, H=15 (H2=5), 1 V, 100 mil, 1 ns
# -> Zdiff, Zo, Zodd, Zeven, Kb, Kb', dB, dB', NEXT, NEXT'
DIFF_DEFAULT = {
    "broadside_shld": (43.730, None, 21.865),
    "broadside_nshld": (47.315, None, 23.657),
}
DIFF_KEYS = ("zdiff_ohm", "zo_ohm", "zodd_ohm", "zeven_ohm", "kb", "kb_unterm", "kb_db", "kb_unterm_db", "next_v", "next_unterm_v")
DIFF_TOL = (5e-4,) * 4 + (5e-5,) * 2 + (5e-4,) * 2 + (5e-5,) * 2


@pytest.mark.parametrize("kind,ref", DIFF_DEFAULT.items())
def test_differential_default(kind, ref):
    r = differential_pair(kind, 10, 5, 15, 5)
    for k, e, t in zip(DIFF_KEYS, ref, DIFF_TOL):
        if e is None:
            assert r[k] is None
        else:
            assert r[k] == pytest.approx(e, abs=t + 1e-9), (k, r[k], e)


# (tipo, W, S, H, H2, Er, base, plating, V, L, tr) -> mesma ordem de DIFF_KEYS
DIFF_CASES = [
    (("broadside_shld", 8, 16, 30, None, 3.2, 1.4, 0.0, 3.3, 1500, 0.2), (111.193, None, 55.597)),
    (("broadside_nshld", 4, 16, 49, None, 3.2, 2.8, 0.7, 3.3, 1500, 0.2), (127.250, None, 63.625)),
]


@pytest.mark.parametrize("args,ref", DIFF_CASES)
def test_differential_cases(args, ref):
    r = differential_pair(*args)
    for k, e, t in zip(DIFF_KEYS, ref, DIFF_TOL):
        assert (r[k] is None) if e is None else r[k] == pytest.approx(e, abs=t + 1e-9), (k, r[k], e)


# Crosstalk Calculator (Unsupported): (stripline, S, H, H1, H2, Er, V, L, tr) -> dB, V
XTALK = [
    ((False, 10, 30, 20, 10, 4.6, 5, 250, 1), (-2.23327, 3.86640)),  # padrão do Saturn
    ((True, 10, 30, 20, 10, 4.6, 5, 250, 1), (-16.12537, 0.78109)),
    ((False, 25, 60, 5, 4, 2.2, 3.3, 5000, 0.5), (-1.39048, 2.81183)),  # linha longa: satura
    ((False, 25, 30, 5, 4, 4.6, 1, 250, 0.5), (-4.58055, 0.59016)),
    ((True, 4, 30, 12, 4, 10, 3.3, 50, 1), (-24.98917, 0.18580)),
    ((True, 10, 30, 12, 4, 4.6, 1, 5000, 1), (-17.58251, 0.13209)),
    ((True, 4, 60, 5, 8, 2.2, 3.3, 1000, 3), (-6.07386, 1.63991)),
]


@pytest.mark.parametrize("args,ref", XTALK)
def test_crosstalk(args, ref):
    r = crosstalk(*args)
    assert (r["coefficient_db"], r["coupled_v"]) == (pytest.approx(ref[0], abs=5e-6), pytest.approx(ref[1], abs=5e-6))


def test_differential_misc():
    assert set(KINDS) == {"edge_ext", "edge_int_sym", "edge_int_asym", "edge_embed", *DIFF_DEFAULT}
    r = differential_pair("edge_ext", 10, 5, 15)
    assert (r["w_h"], r["s_h"], r["warning"]) == (pytest.approx(10 / 15), pytest.approx(5 / 15), False)
    assert differential_pair("edge_ext", 10, 151, 15)["warning"] is True  # S/H > 10
    assert differential_pair("broadside_shld", 95, 16, 30)["warning"] is True  # W/H > 3
    w = target_window(r["zdiff_ohm"])  # 100 ohm ± 12.5 % (posição padrão da barra)
    assert (w["plus_ohm"], w["minus_ohm"], w["ok"]) == (pytest.approx(112.5), pytest.approx(87.5), True)
    names = {p["name"]: p["zdiff_ohm"] for p in PROTOCOLS}
    assert len(PROTOCOLS) == 18
    assert (names["USB 2.X"], names["PCIe Gen3"], names["DisplayPort Eaglelake"], names["Custom"]) == (90, 85, 95, None)
