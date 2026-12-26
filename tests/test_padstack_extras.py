"""Modos extras de Padstack, Thermal, Ohm's Law, Conversion, Bandwidth e PPM.

Valores lidos do Saturn PCB Toolkit V8.48 (imperial, opções padrão); a
tolerância é meia unidade da última casa exibida pelo Saturn.
"""

import math

import pytest

from titan_pcb import bandwidth, conversion, ohms_law, padstack, ppm_xtal, thermal


def near(x, shown: str):
    """x arredondado como o Saturn mostra: compara com meia unidade da última casa."""
    dec = len(shown.split(".")[1]) if "." in shown else 0
    return x == pytest.approx(float(shown), abs=0.5 * 10.0 ** -dec + 1e-9)


# --- Padstack: Thru-Hole Pad ------------------------------------------------

@pytest.mark.parametrize("hole, ring, iso, ext, plane, spoke", [
    (32, 12, 12, "56.00", "80.00", 10), (10, 12, 12, "34.00", "58.00", 6),
    (15.7, 12, 12, "39.70", "63.70", 8), (47, 12, 12, "71.00", "95.00", 15),
    (94.2, 12, 12, "118.20", "142.20", 20), (125, 12, 12, "149.00", "173.00", 25),
    (1, 12, 12, "25.00", "49.00", 6), (100, 5, 8, "110.00", "126.00", 20),
    (100, 20, 3, "140.00", "146.00", 20),
])
def test_thru_hole_plated(hole, ring, iso, ext, plane, spoke):
    r = padstack.thru_hole_pad(hole, ring, iso)
    assert near(r["external_layer_pad"], ext) and near(r["internal_signal_pad"], ext)
    assert near(r["internal_plane_pad"], plane) and near(r["thermal_outer_diameter"], plane)
    assert near(r["thermal_inner_diameter"], ext)
    assert r["spoke_width"] == spoke


def test_spoke_width_steps():
    # limites achados por busca binária no Saturn (anel não influi)
    saturn = {14: 6, 14.0031: 8, 22: 8, 22.0078: 10, 45: 10, 45.0078: 15,
              65: 15, 65.001: 20, 124: 20, 124.0078: 25, 250: 25}
    for hole, w in saturn.items():
        assert padstack.spoke_width(hole) == w, hole


@pytest.mark.parametrize("hole, ring, iso, ext, sig, plane", [
    (32, 12, 12, "32.00", "56.00", "68.00"), (100, 5, 8, "100.00", "110.00", "118.00"),
    (100, 20, 3, "100.00", "140.00", "143.00"), (100, 0, 0, "100.00", "100.00", "100.00"),
])
def test_thru_hole_non_plated(hole, ring, iso, ext, sig, plane):
    r = padstack.thru_hole_pad(hole, ring, iso, plated=False)
    assert near(r["external_layer_pad"], ext) and near(r["internal_signal_pad"], sig)
    assert near(r["internal_plane_pad"], plane)
    assert r["spoke_width"] is None and r["thermal_inner_diameter"] is None


@pytest.mark.parametrize("name, ext, sig, plane", [
    ("Std Tooling", 125, 149, 161), ("NP MTG #2", 106, 130, 142), ("NP MTG #4", 136, 160, 172),
    ("NP MTG #6", 156, 180, 192), ("NP MTG #8", 185, 209, 221), ("NP MTG #10", 209, 233, 245),
])
def test_hole_type_presets(name, ext, sig, plane):
    r = padstack.thru_hole_pad(32, 12, 12, hole_type=name)  # furo digitado é ignorado
    assert (r["external_layer_pad"], r["internal_signal_pad"], r["internal_plane_pad"]) == (ext, sig, plane)
    r = padstack.thru_hole_pad(32, 5, 8, hole_type="Std Tooling")
    assert (r["internal_signal_pad"], r["internal_plane_pad"]) == (135, 143)


def test_hole_limits():
    with pytest.raises(ValueError):
        padstack.thru_hole_pad(0.5, 12, 12)
    with pytest.raises(ValueError):
        padstack.thru_hole_pad(300, 12, 12)


# --- Padstack: BGA e condutores --------------------------------------------

def test_bga_land_table():
    saturn = [  # esfera, land nominal, máx, mín (mm)
        (0.75, 0.55, 0.60, 0.50), (0.65, 0.50, 0.55, 0.45), (0.60, 0.45, 0.50, 0.40),
        (0.55, 0.40, 0.45, 0.35), (0.50, 0.40, 0.45, 0.35), (0.45, 0.35, 0.40, 0.30),
        (0.40, 0.30, 0.35, 0.25), (0.35, 0.30, 0.35, 0.25), (0.30, 0.25, 0.25, 0.20),
        (0.25, 0.20, 0.20, 0.17), (0.20, 0.17, 0.20, 0.14), (0.17, 0.15, 0.18, 0.12),
        (0.15, 0.13, 0.15, 0.10),
    ]
    assert padstack.BGA_BALLS_MM == [s[0] for s in saturn]
    for ball, land, hi, lo in saturn:
        r = padstack.bga_land(ball)
        assert (r["land_mm"], r["land_max_mm"], r["land_min_mm"]) == (land, hi, lo)
    with pytest.raises(ValueError):
        padstack.bga_land(0.8)


@pytest.mark.parametrize("args, pad, ring", [
    ((100, 12, 12, 32, 7), "64.00", "16.00"), ((50, 8, 6, 20, 5), "30.00", "5.00"),
    ((60, 10, 10, 36, 7), "30.00", "-3.00"), ((73.5, 6.5, 5.2, 13.3, 4), "56.60", "21.65"),
])
def test_conductor_th(args, pad, ring):
    r = padstack.conductor_between_th_pads(*args)
    assert near(r["max_pad_diameter"], pad) and near(r["annular_ring"], ring)
    assert r["ring_ok"] == (float(ring) >= args[4])


@pytest.mark.parametrize("args, pad, ring", [
    ((100, 10, 10, 32, 7), "50.00", "9.00"), ((80, 6, 5, 20, 5), "53.00", "16.50"),
    ((73.5, 6.5, 5.2, 13.3, 4), "44.90", "15.80"),
])
def test_two_conductors_th(args, pad, ring):
    r = padstack.two_conductors_between_th_pads(*args)
    assert near(r["max_pad_diameter"], pad) and near(r["annular_ring"], ring)


def test_conductors_bga():
    for args, w in [((40, 13, 6), "15.000"), ((31.5, 11.8, 4.3), "11.100"), ((39.37, 19.7, 5), "9.670")]:
        assert near(padstack.conductor_between_bga_pads(*args)["max_conductor_width"], w)
    for args, w in [((40, 13, 6), "4.500"), ((31.5, 11.8, 4.3), "3.400"),
                    ((39.37, 19.7, 5), "2.335"), ((50, 13, 6.1), "9.350")]:
        assert near(padstack.two_conductors_between_bga_pads(*args)["max_conductor_width"], w)


@pytest.mark.parametrize("a, b, diag, dmin, dmax", [
    (100, 100, "141.42", 150, 155), (10, 10, "14.14", 23, 28), (20, 30, "36.06", 45, 50),
    (25, 25, "35.36", 44, 49), (40, 40, "56.57", 65, 71), (50, 50, "70.71", 79, 85),
    (62.5, 62.5, "88.39", 97, 102), (100, 50, "111.80", 120, 126), (31.4, 31.4, "44.41", 53, 58),
    (7, 7, "9.90", 18, 24), (33.3, 12.1, "35.43", 44, 49), (200, 10, "200.25", 209, 214),
])
def test_corner_to_corner(a, b, diag, dmin, dmax):
    r = padstack.corner_to_corner(a, b)
    assert near(r["diagonal"], diag)
    assert (r["min_drill"], r["max_drill"]) == (dmin, dmax)
    assert r["min_drill"] - 2 >= math.hypot(a, b) + 0.15 / 0.0254 - 0.1  # com 1 mil de plating por parede, o pino entra


# --- Thermal ----------------------------------------------------------------

@pytest.mark.parametrize("rd, pd, rh, ph, amb, tj, ths", [
    (3, 5, 25, 5, 22, "37.000", "147.000"), (10, 2, 1.5, 7, 22, "42.000", "32.500"),
    (3.3, 1.25, 0.7, 12.5, 40, "44.125", "48.750"), (0, 0, 0, 0, 22, "22.000", "22.000"),
])
def test_thermal_sections(rd, pd, rh, ph, amb, tj, ths):
    assert near(thermal.junction_temperature(rd, pd, amb), tj)
    assert near(thermal.heat_sink_temperature(rh, ph, amb), ths)


# --- Ohm's Law --------------------------------------------------------------

@pytest.mark.parametrize("db, zi, zo, pi, t", [
    (10, 50, 75, ("77.11", "207.43", "87.14"), ("18.08", "48.63", "43.03")),
    (20, 50, 75, ("58.46", "97.05", "303.12"), ("38.64", "64.14", "12.37")),
    (10, 75, 50, ("207.43", "77.11", "87.14"), ("48.63", "18.08", "43.03")),
    (6, 50, 300, ("44.47", "-186.56", "91.49"), ("-80.40", "337.32", "163.95")),
    (3, 50, 50, ("292.40", "292.40", "17.61"), ("8.55", "8.55", "141.93")),
    (40, 50, 600, ("50.28", "644.53", "8659.39"), ("46.55", "596.66", "3.46")),
])
def test_attenuators_general(db, zi, zo, pi, t):
    p = ohms_law.pi_attenuator(db, zi, zo)
    q = ohms_law.t_attenuator(db, zi, zo)
    for key, sp, st in zip(("r1_ohm", "r2_ohm", "r3_ohm"), pi, t):
        assert near(p[key], sp) and near(q[key], st)


def test_resistor_networks_with_voltage():
    s = ohms_law.resistors_series_voltage([100, 220, 330], 12)
    assert [round(v, 4) for v in s["volts_each"]] == [1.8462, 4.0615, 6.0923]
    assert [round(w, 4) for w in s["watts_each"]] == [0.0341, 0.0750, 0.1125]
    s = ohms_law.resistors_series_voltage([10, 22.5, 4.7], 3.3)
    assert [round(v, 4) for v in s["volts_each"]] == [0.8871, 1.9960, 0.4169]
    assert [round(w, 4) for w in s["watts_each"]] == [0.0787, 0.1771, 0.0370]
    s = ohms_law.resistors_series_voltage([330] * 5, 5)
    assert all(near(v, "1.0000") and near(w, "0.0030") for v, w in zip(s["volts_each"], s["watts_each"]))
    p = ohms_law.resistors_parallel_voltage([100, 220, 330, 470], 12)
    assert [round(a, 4) for a in p["amps_each"]] == [0.1200, 0.0545, 0.0364, 0.0255]
    assert [round(w, 4) for w in p["watts_each"]] == [1.4400, 0.6545, 0.4364, 0.3064]
    p = ohms_law.resistors_parallel_voltage([10, 22.5], 3.3)
    assert [round(a, 4) for a in p["amps_each"]] == [0.3300, 0.1467]
    assert [round(w, 4) for w in p["watts_each"]] == [1.0890, 0.4840]


def test_led_current():
    r = ohms_law.led_current(12, 2, 1000)
    assert near(r["current_a"] * 1000, "10.0") and near(r["power_w"], "0.1000")


# --- Conversion -------------------------------------------------------------

@pytest.mark.parametrize("dbm, g, att, vin, out, ratio, vout", [
    (-60, 23, 10, 1, "-47.00", "14.1254", "14.1254"), (-60, 23, 0, 1, "-37.00", "14.1254", "14.1254"),
    (0, 0, 0, 1, "0.00", "1.0000", "1.0000"), (-10, 6, 3, 2.5, "-7.00", "1.9953", "4.9882"),
    (13, -3, 1, 0.1, "9.00", "0.7079", "0.0708"),
])
def test_db_gain_section(dbm, g, att, vin, out, ratio, vout):
    assert near(conversion.dbm_chain(dbm, g, att), out)
    assert near(conversion.db_to_voltage_ratio(g), ratio)
    assert near(conversion.volts_out(vin, g), vout)


def test_polar_rectangular_and_angles():
    for (re_, im), (m, a) in {(3, 4): ("5.0000", "53.1301"), (-1, 1): ("1.4142", "135.0000"), (-50, 0): ("50.0000", "180.0000"),
                              (0, -2): ("2.0000", "-90.0000"), (1.5, -2.25): ("2.7042", "-56.3099"),
                              (50, 0): ("50.0000", "0.0000")}.items():
        mag, ang = conversion.rectangular_to_polar(re_, im)
        assert near(mag, m) and near(ang, a), (re_, im)
    for (m, a), (re_, im) in {(5, 53.1301): ("3.0000", "4.0000"), (2, 135): ("-1.4142", "1.4142"),
                              (1.4142, -45): ("1.0000", "-1.0000"), (10, 90): ("0.0000", "10.0000"),
                              (3.3, -200): ("-3.1010", "1.1287"), (1, 1): ("0.9998", "0.0175")}.items():
        x, y = conversion.polar_to_rectangular(m, a)
        assert near(x, re_) and near(y, im), (m, a)
    for d, r in {1: "0.0175", 45: "0.7854", 180: "3.1416", -30: "-0.5236", 1000: "17.4533"}.items():
        assert near(conversion.degrees_to_radians(d), r)
    for r, d in {1: "57.2958", 3.14159: "180.0000", -0.5: "-28.6479", 0.0174533: "1.0000",
                 1000: "57295.8279"}.items():
        assert near(conversion.radians_to_degrees(r), d)


# --- Bandwidth (entrada por frequência) e PPM -------------------------------

@pytest.mark.parametrize("mhz, lam, lmax", [
    (100, "118.02853", "16.86120"), (1, "11802.85268", "1686.12012"), (2400, "4.91786", "0.70255"),
    (33.3, "354.44002", "50.63424"), (0.5, "23605.70535", "3372.24025"),
])
def test_bandwidth_frequency_input(mhz, lam, lmax):
    r = bandwidth.frequency_domain_hz(mhz * 1e6)
    assert near(r["lambda_air_m"] / 0.0254, lam) and near(r["max_length_m"] / 0.0254, lmax)


def test_ppm_both_ways():
    for (c, m), (var, ppm) in {(32000, 32001): ("1.00", "31.25"), (32768, 32767): ("-1.00", "-30.52"),
                               (25e6, 25000123.4): ("123.40", "4.94"), (1e6, 1e6): ("0.00", "0.00")}.items():
        h = ppm_xtal.hertz_to_ppm(c, m)
        assert near(h["variation_hz"], var) and near(h["ppm"], ppm)
    for (c, p), (var, hi, lo) in {(50e6, 25): ("1250.00", "50001250.00", "49998750.00"),
                                  (32768, 20): ("0.66", "32768.66", "32767.34"),
                                  (1, 0.5): ("0.00", "1.00", "1.00"),
                                  (14.31818e6, 2.5): ("35.80", "14318215.80", "14318144.20")}.items():
        r = ppm_xtal.ppm_to_hertz(c, p)
        assert near(r["variation_hz"], var) and near(r["max_hz"], hi) and near(r["min_hz"], lo)
    with pytest.raises(ValueError):  # Saturn: "PPM Value cannot be less than or equal to zero."
        ppm_xtal.ppm_to_hertz(12e6, -30)


def test_bandwidth_slider_factors():
    for key, lmax in {"1/4": "2950.71317", "1/7": "1686.12012", "1/10": "1180.28527", "1/20": "590.14263"}.items():
        r = bandwidth.frequency_domain_hz(1e6, lambda_factor=bandwidth.LAMBDA_FACTORS[key])
        assert near(r["max_length_m"] / 0.0254, lmax), key
    saturn_sr = ["1417.76647", "1772.20809", "2126.64971", "2481.09133", "2835.53295", "3189.97457", "3544.41619"]
    for k, shown in zip(bandwidth.SR_FACTORS, saturn_sr):  # tr = 1000 ns, Er 4.6, microstrip
        assert near(bandwidth.ipc2251_max_length_m(1e-6, 4.6, sr_factor=k)["max_length_m"] / 0.0254, shown), k
