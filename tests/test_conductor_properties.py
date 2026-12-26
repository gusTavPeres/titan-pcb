"""Conductor Properties — valores lidos do Saturn PCB Toolkit V8.48 (imperial).

Tolerância = meia unidade da última casa exibida pelo Saturn (seção: 0.0051,
porque o Saturn arredonda empates x.xx5 ora para cima, ora para baixo). Temperatura com
carga é exibida em °F com 1 casa.

Desde a 1.7 a resistência NÃO é a do Saturn: ele corrige o cobre pela temperatura
duas vezes. Os valores dele continuam aqui como prova: `_twice(T)` é o fator a
mais, e o nosso resultado vezes ele tem de dar o que o Saturn mostra.
"""

import math

import pytest

from titan_pcb.conductor_properties import conductor_properties as cp
from titan_pcb.conductor_properties import conductor_width


def _f(c):
    return c * 1.8 + 32


def _twice(temp_c):
    """O que o Saturn multiplica a mais na resistência: uma tabela em degraus de 20 °C."""
    steps = ((-40, 0.519), (-20, 0.572), (0, 0.625), (20, 0.6787), (40, 0.732), (60, 0.785))
    return next((v for lim, v in steps if temp_c <= lim), 0.839) / 0.6787


def _db(k):
    return 10 * math.log10(k)


def test_resistance_is_copper():
    # 1,724e-8 ohm·m e 0,393 %/°C: 1 m de 1 mm² tem 17,24 mohm a 20 °C e 21,6 a 85 °C
    a, length = 1 / 0.0254**2, 1000 / 0.0254
    for temp, ohms in ((20, 0.01724), (85, 0.021644), (-20, 0.01453)):
        r = cp(1000, length, base_copper_oz=a / 1000 / 1.4, plating_oz=0, etch_factor="none", ambient_c=temp - 1, temp_rise_c=1)
        assert r["area_sq_mil"] == pytest.approx(a, rel=1e-6)
        assert r["resistance_ohm"] == pytest.approx(ohms, rel=1e-3)


@pytest.mark.parametrize("kw", [{}, {"parallel_count": 4}, {"parallel_count": 2, "plane": "1oz"},
                                {"parallel_count": 16, "plane": "2oz", "plane_distance_mil": 5.0, "temp_rise_c": 45}])
def test_load_equal_to_rating_gives_the_rated_rise(kw):
    """Carregar cada condutor com a corrente indicada tem de dar a elevação pedida (no Saturn: 156 °C em vez de 42)."""
    amps = cp(method="ipc2152_mod", **kw)["current_a"]
    r = cp(method="ipc2152_mod", load_current_a=amps, **kw)
    assert r["loaded_temp_c"] == pytest.approx(22 + kw.get("temp_rise_c", 20))
    assert r["loaded_voltage_drop_v"] == pytest.approx(r["voltage_drop_v"])
    assert r["current_density_a_per_sq_mil"] * r["area_sq_mil"] / kw.get("parallel_count", 1) == pytest.approx(amps)


def test_tg_warning_sees_the_load():
    assert not cp(ambient_c=100, load_current_a=1)["tg_exceeded"]
    assert cp(ambient_c=100, load_current_a=5)["tg_exceeded"]  # 217 °C com a carga
    with pytest.raises(ValueError):
        cp(load_current_a=-5)


def test_base_width_carries_the_current():
    for etch in ("2:1", "1:1", "none"):
        for method in ("ipc2152", "ipc2221"):
            w = conductor_width(1.0, method=method, etch_factor=etch)["base_width_mil"]
            assert cp(w, method=method, etch_factor=etch)["current_a"] == pytest.approx(1.0)


def test_defaults_ipc2152_without_modifiers():
    r = cp()  # 50 mil, 1000 mil, 0.5 oz + 1 oz, externa, dT 20, amb 22, 5 A
    assert r["area_sq_mil"] == pytest.approx(102.79, abs=0.0051)
    assert r["current_a"] == pytest.approx(2.5784, abs=5e-5)
    k = _twice(42)
    assert r["resistance_ohm"] * k == pytest.approx(0.00830, abs=5e-6)
    assert r["power_w"] * k == pytest.approx(0.05516, abs=5e-6)
    assert r["power_dbm"] + _db(k) == pytest.approx(17.4160, abs=5e-5)
    assert r["voltage_drop_v"] * k == pytest.approx(0.0214, abs=5e-5)
    assert r["loaded_voltage_drop_v"] * k == pytest.approx(0.0415, abs=5e-5)
    assert _f(r["loaded_temp_c"]) == pytest.approx(233.8, abs=0.05)
    assert _f(r["conductor_temp_c"]) == pytest.approx(107.6, abs=0.05)
    assert r["current_density_a_per_sq_mil"] == pytest.approx(0.0251, abs=5e-5)
    assert r["copper_thickness_mil"] == pytest.approx(2.10)
    assert r["skin_depth_mil"] == pytest.approx(2.59867, abs=5e-6)
    assert r["skin_depth_pct"] == 100
    assert not r["tg_exceeded"]


@pytest.mark.parametrize(
    "w, area, amps, ohms, loaded_f",
    [
        (3, 4.09, 0.2492, 0.20827, 32907.7),
        (10, 18.79, 0.7522, 0.04538, 2737.9),
        (250, 522.79, 8.3841, 0.00163, 82.7),
        (1000, 2097.79, 22.9585, 0.00041, 72.7),
    ],
)
def test_width_sweep_ipc2152(w, area, amps, ohms, loaded_f):
    r = cp(w)
    assert r["area_sq_mil"] == pytest.approx(area, abs=0.0051)
    assert r["current_a"] == pytest.approx(amps, abs=5e-5)
    assert r["resistance_ohm"] * _twice(42) == pytest.approx(ohms, abs=5e-6)
    assert _f(r["loaded_temp_c"]) == pytest.approx(loaded_f, abs=0.05)


@pytest.mark.parametrize(
    "rise, amb, amps, ohms, loaded_f",
    [
        (1, 22, 0.6901, 0.00720, 233.8),
        (5, 22, 1.4010, 0.00732, 233.8),
        (45, 22, 3.6839, 0.00967, 233.8),
        (100, 22, 5.2347, 0.01143, 233.8),
        (200, 22, 7.1014, 0.01464, 233.8),
        (20, -10, 2.5784, 0.00634, 176.2),
        (20, 60, 2.5784, 0.01009, 302.2),
    ],
)
def test_temperatures_ipc2152(rise, amb, amps, ohms, loaded_f):
    r = cp(temp_rise_c=rise, ambient_c=amb)
    assert r["current_a"] == pytest.approx(amps, abs=5e-5)
    assert r["resistance_ohm"] * _twice(amb + rise) == pytest.approx(ohms, abs=5e-6)
    assert _f(r["loaded_temp_c"]) == pytest.approx(loaded_f, abs=0.05)


@pytest.mark.parametrize(
    "rise, amb, ohms",  # L = 1e6 mils: degraus de rho a cada 20 °C
    [(1, 0, 6.10946), (20, 0, 6.60246), (21, 0, 7.14895), (41, 0, 8.26680), (61, 0, 9.47700),
     (20, 22, 8.29682), (1, -40, 4.27424), (1, -61, 3.46151), (1, -81, 3.06467)],
)
def test_resistance_steps(rise, amb, ohms):
    assert cp(length_mil=1e6, temp_rise_c=rise, ambient_c=amb)["resistance_ohm"] * _twice(amb + rise) == pytest.approx(ohms, abs=5e-6)


def test_internal_layer_has_no_plating():
    r = cp(internal=True)
    assert r["area_sq_mil"] == pytest.approx(34.75, abs=0.0051)
    assert r["current_a"] == pytest.approx(1.1746, abs=5e-5)
    k = _twice(42)
    assert r["resistance_ohm"] * k == pytest.approx(0.02454, abs=5e-6)
    assert r["power_dbm"] + _db(k) == pytest.approx(15.2967, abs=5e-5)
    assert r["loaded_voltage_drop_v"] * k == pytest.approx(0.1227, abs=5e-5)


@pytest.mark.parametrize(
    "w, internal, rise, amps, loaded_f",
    [
        (3, False, 20, 0.4984, None),
        (50, False, 20, 5.1567, 105.2),
        (1000, False, 20, 45.9169, 71.8),
        (50, False, 1, 1.3801, 105.2),
        (50, False, 100, 10.4694, 105.2),
        (3, True, 20, 0.1404, 121137.3),
        (50, True, 20, 1.1746, 1039.9),
        (1000, True, 20, 10.3574, None),
    ],
)
def test_ipc2221(w, internal, rise, amps, loaded_f):
    r = cp(w, method="ipc2221", internal=internal, temp_rise_c=rise)
    assert r["current_a"] == pytest.approx(amps, abs=5e-5)
    if loaded_f is not None:
        assert _f(r["loaded_temp_c"]) == pytest.approx(loaded_f, abs=0.05)


def test_defaults_ipc2152_with_modifiers():
    r = cp(method="ipc2152_mod")
    assert r["current_a"] == pytest.approx(3.7232, abs=5e-5)
    k = _twice(42)
    assert r["power_w"] * k == pytest.approx(0.11501, abs=5e-6)
    assert r["power_dbm"] + _db(k) == pytest.approx(20.6075, abs=5e-5)
    assert r["voltage_drop_v"] * k == pytest.approx(0.0309, abs=5e-5)
    assert _f(r["loaded_temp_c"]) == pytest.approx(142.0, abs=0.05)
    assert r["current_density_a_per_sq_mil"] == pytest.approx(0.0362, abs=5e-5)
    assert cp(method="ipc2152_mod", plane="1oz")["current_a"] == pytest.approx(5.7710, abs=5e-5)
    assert cp(method="ipc2152_mod", material="Kapton")["current_a"] == pytest.approx(3.7992, abs=5e-5)
    p = cp(method="ipc2152_mod", parallel_count=4)
    assert p["area_sq_mil"] == pytest.approx(411.18, abs=0.0051)
    assert p["current_a"] == pytest.approx(2.0799, abs=5e-5)
    p = cp(method="ipc2152_mod", plane="1oz", parallel_count=16)
    assert p["area_sq_mil"] == pytest.approx(1644.72, abs=0.0051)
    assert p["current_a"] == pytest.approx(1.8010, abs=5e-5)
    assert p["resistance_ohm"] * k == pytest.approx(0.00830, abs=5e-6)  # por condutor
    assert p["power_dbm"] + _db(k) == pytest.approx(14.2995, abs=5e-5)


# w, L, dT, amb, interna, base, plating, PCB, plano, dist, N, material, carga,
# -> corrente, seção, R, P, queda com carga, temperatura com carga (°F)
MOD_CASES = [
    (8, 25000, 59, 0, False, 0.25, 3.0, 9, None, 9, 3, 'FR-4 STD', 2, 0.7383, 78.15, 0.86887, 0.47366, 1.7377, 108.8),
    (8, 25000, 99, 22, True, 1.5, 1.0, 60, None, 9, 3, 'FR-4 STD', 0.5, 1.5784, 43.79, 2.00758, 5.00153, 1.0038, 72.6),
    (25, 25000, 5, 40, False, 2.0, 2.0, 20, '2oz', 45, 7, 'FR-4 STD', 0.5, 0.9075, 870.24, 0.17337, 0.14278, 0.0867, 104.2),
    (150, 25000, 10, 22, True, 0.5, 3.0, 10, '2oz', 70, 1, 'PCL-FR-226', 5, 1.9768, 104.75, 0.18293, 0.71483, 0.9147, 219.9),
    (80, 25000, 99, 0, False, 2.0, 1.5, 62, '2oz', 9, 16, 'FR-4 STD', 0.5, 9.8291, 6079.92, 0.07234, 6.98848, 0.0362, 32.0),
    (8, 100, 60, 22, False, 3.0, 1.5, 15, '1oz', 10, 7, 'Kapton', 0.5, 1.1430, 213.89, 0.00341, 0.00446, 0.0017, 73.1),
    (150, 1000, 20, 22, True, 1.5, 0.0, 9, None, 10, 1, 'Kapton', 2, 3.0502, 312.80, 0.00273, 0.02537, 0.0055, 85.4),
    (50, 25000, 1, 22, False, 1.0, 2.5, 45, '1oz', 99, 3, 'FR-4 STD', 12, 1.0363, 698.99, 0.07947, 0.08534, 0.9536, 188.1),
    (1000, 100, 59, 0, True, 3.0, 0.0, 45, '2oz', 9, 2, 'Isola P95', 0.5, 56.0358, 8382.36, 0.00002, 0.06783, 0.0000, 32.0),
    (25, 100, 5, 22, False, 2.5, 2.0, 62, '2oz', 10, 7, 'PCL-FR-226', 12, 1.6828, 963.58, 0.00055, 0.00155, 0.0066, 142.1),
    (8, 1000, 60, 0, False, 0.5, 2.5, 59, '2oz', 20, 1, 'PCL-FR-226', 5, 3.7446, 24.78, 0.03666, 0.51404, 0.1833, 240.3),
    (4, 100, 1, 22, True, 2.5, 1.5, 59, '1oz', 19, 7, 'PCL-FR-226', 5, 0.1375, 55.12, 0.00940, 0.00018, 0.0470, 580.4),
    (80, 100, 10, 40, True, 0.5, 2.0, 60, None, 3, 1, 'FR408', 12, 1.9247, 55.75, 0.00157, 0.00583, 0.0189, 1256.6),
    (1000, 1000, 61, 0, False, 5.0, 0.5, 60, None, 140, 3, 'Kapton', 2, 59.8065, 23011.07, 0.00013, 0.45428, 0.0003, 32.0),
    (25, 25000, 1, -20, False, 4.0, 0.0, 60, None, 90, 2, 'Ventec VT-47', 12, 0.8316, 248.64, 0.10642, 0.07360, 1.2770, 142.5),
    (25, 1000, 101, 22, False, 4.0, 0.0, 5, '2oz', 10, 1, 'RO4003', 5, 6.2941, 124.32, 0.00948, 0.37557, 0.0474, 179.3),
]


@pytest.mark.parametrize("case", MOD_CASES)
def test_ipc2152_with_modifiers_cases(case):
    w, L, rise, amb, internal, base, plating, pcb, plane, dist, n, mat, load, amps, area, ohms, watts, vload, loaded_f = case
    r = cp(w, L, method="ipc2152_mod", internal=internal, base_copper_oz=base, plating_oz=plating,
           temp_rise_c=rise, ambient_c=amb, load_current_a=load, pcb_thickness_mil=pcb, plane=plane,
           plane_distance_mil=dist, parallel_count=n, material=mat)
    k = _twice(amb + rise)
    assert r["current_a"] == pytest.approx(amps, abs=5e-5)
    assert r["area_sq_mil"] == pytest.approx(area, abs=0.0051)
    assert r["resistance_ohm"] * k == pytest.approx(ohms, abs=5e-6)
    assert r["power_w"] * k == pytest.approx(watts, abs=5e-6)
    assert r["loaded_voltage_drop_v"] * k == pytest.approx(vload, abs=5e-5)
    if n == 1:  # com paralelos o Saturn conta a carga de um só: ver test_load_equal_to_rating...
        assert _f(r["loaded_temp_c"]) == pytest.approx(loaded_f, abs=0.05)
    else:
        assert _f(r["loaded_temp_c"]) > loaded_f or load < 1


@pytest.mark.parametrize(
    "method, internal, rise, amps, width, area, ohms, watts",
    [
        ("ipc2152", False, 20, 0.5, 5.0953, 10.70, 0.07971, 0.01993),
        ("ipc2152", False, 20, 10, 317.4621, 666.67, 0.00128, 0.12793),
        ("ipc2152", False, 20, 30, 1444.7414, 3033.96, 0.00028, 0.25300),
        ("ipc2152", False, 45, 3, 36.8758, 77.44, 0.01284, 0.11552),
        ("ipc2152", True, 20, 5, 366.0996, 256.27, 0.00333, 0.08320),
        ("ipc2221", False, 20, 0.5, 1.9586, 4.11, 0.20735, 0.05184),
        ("ipc2221", False, 20, 5, 46.9099, 98.51, 0.00866, 0.21644),
        ("ipc2221", False, 45, 3, 14.1751, 29.77, 0.03339, 0.30052),
        ("ipc2221", True, 20, 10, 952.3862, 666.67, 0.00128, 0.12793),
        ("ipc2221", True, 45, 3, 110.6274, 77.44, 0.01284, 0.11552),
    ],
)
def test_solve_for_width(method, internal, rise, amps, width, area, ohms, watts):
    r = conductor_width(amps, method=method, internal=internal, temp_rise_c=rise)
    assert r["width_mil"] == pytest.approx(width, abs=5e-5)
    assert r["area_sq_mil"] == pytest.approx(area, abs=0.0051)
    assert r["resistance_ohm"] * _twice(22 + rise) == pytest.approx(ohms, abs=5e-6)
    assert r["power_w"] * _twice(22 + rise) == pytest.approx(watts, abs=5e-6)


@pytest.mark.parametrize(
    "f, skin, pct",
    [(0.001, 82.17714, 100), (0.01, 25.98669, 100), (0.1, 8.21771, 100), (3, 1.50034, 100),
     (10, 0.82177, 78.26), (100, 0.25987, 24.75), (1000, 0.08218, 7.83)],
)
def test_skin_depth(f, skin, pct):
    r = cp(freq_mhz=f)
    assert r["skin_depth_mil"] == pytest.approx(skin, abs=5e-6)
    assert r["skin_depth_pct"] == pytest.approx(pct, abs=0.005)
    assert cp(freq_mhz=f, temp_rise_c=80)["skin_depth_mil"] == pytest.approx(skin, abs=5e-6)


def test_etch_factor_and_limits():
    assert cp(method="ipc2221", etch_factor="none")["area_sq_mil"] == pytest.approx(105.00, abs=0.0051)
    r = cp(method="ipc2221", etch_factor="1:1")
    assert r["area_sq_mil"] == pytest.approx(100.59, abs=0.0051)
    assert r["current_a"] == pytest.approx(5.0763, abs=5e-5)
    assert r["resistance_ohm"] * _twice(42) == pytest.approx(0.00848, abs=5e-6)
    assert math.isnan(cp(freq_mhz=0)["skin_depth_mil"])  # caixa DC
    assert cp(temp_rise_c=120)["tg_exceeded"]
    with pytest.raises(ValueError):
        cp(4, base_copper_oz=4.0)  # largura <= espessura
    with pytest.raises(ValueError):
        cp(length_mil=1_300_000)
    with pytest.raises(ValueError):
        cp(temp_rise_c=201)
    with pytest.raises(ValueError):
        conductor_width(5, method="ipc2152_mod")


def test_conductor_width_mod_inverts_saturn_points():
    """Largura com modificadores: inverte correntes lidas do Saturn em 50 mil."""
    from titan_pcb.conductor_properties import conductor_width_mod
    cases = [
        (3.7232, {}),                                                   # padrão, com modificadores
        (5.7710, {"plane": "1oz", "plane_distance_mil": 10.0}),         # plano 0.5/1 oz a 10 mil
        (1.8010, {"plane": "1oz", "plane_distance_mil": 10.0, "parallel_count": 16}),
    ]
    for amps, kw in cases:
        r = conductor_width_mod(amps, **kw)
        assert r["width_mil"] == pytest.approx(50.0, abs=0.02), (amps, kw, r["width_mil"])
        assert r["current_a"] == pytest.approx(amps, rel=1e-9)
        assert {"width_mil", "area_sq_mil", "current_a", "resistance_ohm", "power_w", "voltage_drop_v"} <= set(r)


def test_conductor_width_mod_roundtrip_and_errors():
    from titan_pcb.conductor_properties import conductor_properties, conductor_width_mod
    for kw in ({}, {"internal": True}, {"etch_factor": "1:1", "pcb_thickness_mil": 31.0}, {"parallel_count": 4},
               {"temp_rise_c": 45.0, "plane": "2oz", "plane_distance_mil": 5.0, "material": "RO4350B"}):
        for amps in (0.5, 3.0, 20.0):
            r = conductor_width_mod(amps, **kw)
            got = conductor_properties(r["width_mil"], method="ipc2152_mod", **kw)["current_a"]
            if r["limited"]:  # trilha mínima já leva mais que o pedido
                assert got >= amps and r["current_a"] == pytest.approx(got)
            else:
                assert got == pytest.approx(amps, rel=1e-9), (kw, amps, r["width_mil"])
    small = conductor_width_mod(1e-6)
    assert small["limited"] and small["width_mil"] == pytest.approx(2.1, rel=1e-6)  # base = espessura
    assert not conductor_width_mod(3.7232)["limited"]
    with pytest.raises(ValueError):
        conductor_width_mod(0)
