"""Tipos de impedância e par diferencial — valores lidos do Saturn V8.48.

Cobre: os tipos internos usam só o base (0.5 oz = 0.7 mil); o Edge Cpld Ext
usa base + plating. Precisão = a exibida pelo Saturn.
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


def _check(r, ref, zo_dec):
    got = [r[k] for k in KEYS[: len(ref)]]
    tol = [10.0**-zo_dec / 2 + 1e-9] + [5e-5 + 1e-9] * 3
    for g, e, t in zip(got, ref, tol):
        assert g == pytest.approx(e, abs=t), (got, ref)


# (W, H, Er, T) -> Zo, Lo, Co, Tpd
STRIPLINE = {
    (17, 10, 4.6, 0.7): (28.303, 5.1446, 6.4222, 181.7685),
    (5, 5, 4.6, 0.7): (40.971, 7.4472, 4.4366, 181.7685),
    (5, 20, 4.6, 0.7): (78.345, 14.2406, 2.3201, 181.7685),
    (30, 5, 4.6, 0.7): (-5.447, -0.9901, -33.3709, 181.7685),
    (17, 10, 2.2, 0.7): (40.926, 5.1446, 3.0715, 125.7046),
    (17, 10, 10, 0.7): (19.196, 5.1446, 13.9613, 268.0030),
    (10, 10, 4.6, 0.35): (42.877, 7.7936, 4.2393, 181.7685),
    (10, 10, 4.6, 2.8): (38.859, 7.0634, 4.6776, 181.7685),
    (17, 12, 3.5, 1.4): (37.477, 5.9421, 4.2307, 158.5527),
    (4, 12, 3.5, 2.8): (68.584, 10.8743, 2.3118, 158.5527),
    (25, 8, 3.5, 0.35): (13.566, 2.1510, 11.6873, 158.5527),
}

# (W, H1, H2, Er, T) -> Zo, Lo, Co, Tpd
EMBED = {
    (17, 10, 8, 4.6, 0.7): (36.5154, 6.1276, 4.5956, 167.8093),
    (17, 10, 8, 4.6, 0.35): (37.2647, 6.2534, 4.5032, 167.8093),
    (17, 10, 8, 4.6, 2.8): (32.3721, 5.4323, 5.1838, 167.8093),
    (17, 10, 4, 4.6, 0.7): (14.5437, 2.6104, 12.3415, 179.4903),
    (17, 30, 8, 4.6, 0.7): (33.8335, 6.1276, 5.3530, 181.1111),
    (5, 10, 8, 4.6, 0.7): (70.1610, 11.7737, 2.3918, 167.8093),
    (17, 10, 8, 2.2, 0.7): (52.8011, 6.1276, 2.1979, 116.0509),
    (10, 50, 5, 15, 0.7): (19.1253, 6.2643, 17.1259, 327.5382),
    (17, 24, 12, 3.5, 1.4): (51.3710, 7.9425, 3.0097, 154.6112),
    (4, 29, 12, 3.5, 2.8): (80.5440, 12.5920, 1.9410, 156.3366),
    (25, 25, 8, 3.5, 0.35): (27.5226, 4.3373, 5.7259, 157.5916),
}

# (W, H, C, Er, T) -> Zo, Lo, Co, Tpd
DUAL = {
    (17, 10, 8, 4.6, 0.7): (32.693, 5.9425, 5.5599, 181.7685),
    (5, 10, 8, 4.6, 0.7): (68.648, 12.4780, 2.6478, 181.7685),
    (10, 20, 8, 4.6, 0.7): (67.295, 12.2321, 2.7011, 181.7685),
    (10, 10, 20, 4.6, 0.7): (51.691, 9.3958, 3.5164, 181.7685),
    (10, 10, 8, 4.6, 0.35): (49.380,),
    (10, 10, 8, 4.6, 2.8): (45.585,),
    (17, 12, 9, 3.5, 1.4): (43.277, 6.8617, 3.6637, 158.5527),
    (4, 12, 14, 3.5, 2.8): (81.920, 12.9887, 1.9355, 158.5527),
    (25, 8, 14, 3.5, 0.35): (16.470, 2.6113, 9.6270, 158.5527),
}

# Stripline Asym (W, H1, H2, Er, T) -> Zo por fórmula
ASYM_DEFAULT = {
    (2, 5, 5, 4.6, 0.7): 60.884,  # modo estreito (W/(H1+H2) < 0.35)
    (2, 10, 40, 4.6, 0.7): 89.889,
    (5, 20, 40, 4.6, 0.7): 85.729,
    (10, 5, 10, 4.6, 0.7): 35.659,  # modo largo
    (10, 5, 40, 4.6, 0.7): 34.566,
    (40, 40, 40, 4.6, 0.7): 47.238,
    (10, 5, 10, 2.2, 0.7): 51.564,
    (10, 5, 10, 10, 0.7): 24.185,
    (10, 5, 10, 4.6, 0.35): 35.884,
    (10, 5, 10, 4.6, 2.8): 33.221,
}
ASYM_IPC = {
    (2, 5, 40, 4.6, 0.7): 98.500,
    (10, 5, 10, 4.6, 0.7): 21.930,
    (10, 5, 100, 4.6, 0.7): 82.669,
    (20, 5, 10, 4.6, 0.7): -12.353,
    (40, 40, 40, 4.6, 0.7): 42.926,
    (10, 5, 10, 1.5, 0.7): 36.967,
    (10, 5, 10, 15, 0.7): 8.516,
    (10, 5, 10, 4.6, 0.35): 21.823,
    (10, 5, 10, 4.6, 2.8): 22.554,
}


@pytest.mark.parametrize("args,ref", STRIPLINE.items())
def test_stripline(args, ref):
    w, h, er, t = args
    _check(stripline_impedance(w, h, er, t), ref, 3)


@pytest.mark.parametrize("args,ref", EMBED.items())
def test_embedded_microstrip(args, ref):
    _check(embedded_microstrip_impedance(*args), ref, 4)


def test_embedded_microstrip_warning():
    assert embedded_microstrip_impedance(17, 10, 8, 4.6, 2.8)["warning"]  # 8 + 2.8 >= 10
    assert not embedded_microstrip_impedance(17, 10, 8, 4.6, 0.7)["warning"]


@pytest.mark.parametrize("args,ref", DUAL.items())
def test_dual_stripline(args, ref):
    _check(dual_stripline_impedance(*args), ref, 3)


@pytest.mark.parametrize("args,zo", ASYM_DEFAULT.items())
def test_asym_default(args, zo):
    _check(asymmetric_stripline_impedance(*args), (zo,), 3)


@pytest.mark.parametrize("args,zo", ASYM_IPC.items())
def test_asym_ipc2141(args, zo):
    _check(asymmetric_stripline_impedance(*args, formula="ipc2141"), (zo,), 3)


# (W, H1, H2, Er, T) -> Default (Zo, Lo, Co, Tpd), IPC-2141 Zo, Wadell Zo.
# Lo/Co: resolvendo duas vezes no Saturn (na 1ª ele usa o Zo anterior).
# Wadell: o Saturn usa a correção da última conta IPC-2141 -> IPC antes, mesmas entradas.
ASYM_FULL = {
    (17, 10, 8, 4.6, 0.7): ((31.368, 5.7017, 5.7947, 181.7685), None, None),
    (10, 5, 10, 4.6, 0.7): ((35.659,), 21.930, 21.920),
    (17, 12, 9, 3.5, 1.4): ((39.239, 6.2215, 4.0407, 158.5527), 36.030, 35.879),
    (4, 12, 14, 3.5, 2.8): ((71.034, 11.2627, 2.2321, 158.5527), 83.332, 78.311),
    (25, 8, 14, 3.5, 0.35): ((29.769, 4.7200, 5.3261, 158.5527), 0.934, 1.020),
}


@pytest.mark.parametrize("args,ref", ASYM_FULL.items())
def test_asym_full(args, ref):
    default, ipc, wadell = ref
    _check(asymmetric_stripline_impedance(*args), default, 3)
    for formula, zo in (("ipc2141", ipc), ("wadell", wadell)):
        if zo is not None:
            _check(asymmetric_stripline_impedance(*args, formula=formula), (zo,), 3)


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
    "edge_ext": (100.979, 77.504, 50.490, 118.971, 0.2111, 0.4041, -13.512, -7.870, 0.0064, 0.0123),
    "edge_int_sym": (56.955, 33.200, 28.477, 38.706, 0.0766, 0.1523, -22.319, -16.349, 0.0028, 0.0055),
    "edge_int_asym": (59.693, 36.650, 29.846, 45.004, 0.1023, 0.2025, -19.801, -13.871, 0.0037, 0.0074),
    "edge_embed": (173.761, 106.444, 86.881, 130.412, 0.1012, 0.2003, -19.897, -13.965, 0.0023, 0.0046),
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
    (("edge_ext", 8, 16, 6, None, 3.2, 1.4, 0.0, 3.3, 1500, 0.2),
     (119.082, 61.836, 59.541, 64.219, 0.0189, 0.0378, -34.469, -28.451, 0.0624, 0.1247)),
    (("edge_ext", 4, 16, 25, None, 3.2, 2.8, 0.7, 3.3, 1500, 0.2),
     (186.301, 125.822, 93.151, 169.953, 0.1492, 0.2919, -16.524, -10.695, 0.4924, 0.9633)),
    (("edge_int_sym", 4, 16, 25, None, 3.2, 2.8, 0.7, 3.3, 1500, 0.2),
     (130.690, 69.402, 65.345, 73.710, 0.0301, 0.0602, -30.427, -24.414, 0.0994, 0.1985)),
    (("edge_int_asym", 8, 16, 6, 12, 3.2, 1.4, 0.0, 3.3, 1500, 0.2),
     (101.567, 52.582, 50.783, 54.445, 0.0174, 0.0348, -35.188, -29.170, 0.0574, 0.1148)),
    (("edge_int_asym", 4, 16, 25, 12, 3.2, 2.8, 0.7, 3.3, 1500, 0.2),
     (142.396, 80.592, 71.198, 91.225, 0.0619, 0.1233, -24.168, -18.180, 0.2042, 0.4069)),
    (("edge_embed", 4, 16, 25, 12, 3.2, 2.8, 0.7, 3.3, 1500, 0.2),
     (308.393, 177.944, 154.196, 205.350, 0.0715, 0.1423, -22.914, -16.938, 0.2360, 0.4695)),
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
    assert set(KINDS) == set(DIFF_DEFAULT)
    r = differential_pair("edge_ext", 10, 5, 15)
    assert (r["w_h"], r["s_h"], r["warning"]) == (pytest.approx(10 / 15), pytest.approx(5 / 15), False)
    assert differential_pair("edge_ext", 10, 50, 15)["warning"] is True  # S/H > 3
    w = target_window(r["zdiff_ohm"])  # 100 ohm ± 12.5 % (posição padrão da barra)
    assert (w["plus_ohm"], w["minus_ohm"], w["ok"]) == (pytest.approx(112.5), pytest.approx(87.5), True)
    names = {p["name"]: p["zdiff_ohm"] for p in PROTOCOLS}
    assert len(PROTOCOLS) == 18
    assert (names["USB 2.X"], names["PCIe Gen3"], names["DisplayPort Eaglelake"], names["Custom"]) == (90, 85, 95, None)
