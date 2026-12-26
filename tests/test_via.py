import math

import pytest

from titan_pcb.via import differential_via, via_properties

# Valores lidos do Saturn PCB Toolkit V8.48 (Via Properties). Cada valor é a
# string exibida; a tolerância é meia unidade da última casa mostrada.
# Desde a 1.7 três contas não são as dele; saturn() as traz de volta para comparar:
# a resistência sem a segunda correção de temperatura (e com ela potência e queda) e
# a resposta ao degrau com o Z da trilha (50 Ω), não com o da via.


def saturn(r):
    temp = r["via_temp_c"]
    k = next((v for lim, v in ((0, 0.625), (20, 0.6787), (40, 0.732), (60, 0.785)) if temp <= lim), 0.839) / 0.6787
    r = {**r, "power_dbm": r["power_dbm"] + 10 * math.log10(k), **{x: r[x] * k for x in ("resistance_ohm", "power_w", "voltage_drop_mv")}}
    if r["step_response_ps"] is not None:
        r["step_response_ps"] *= r["impedance_ohm"] / 50
    return r


def shown(s: str):
    dec = len(s.split(".")[1]) if "." in s else 0
    return pytest.approx(float(s), abs=0.5 * 10.0 ** -dec + 1e-12)


KEYS = ("capacitance_pf", "inductance_nh", "impedance_ohm", "resistance_ohm", "resonant_freq_mhz",
        "step_response_ps", "power_w", "area_sq_mil", "current_a")
INFO = ("power_dbm", "aspect_ratio", "current_density_a_mil2", "via_temp_f",
        "thermal_resistance_c_w", "thermal_resistance_per_via_c_w", "voltage_drop_mv")


def check(r, exp, keys=KEYS):
    r = saturn(r) if "via_temp_c" in r else r
    for k, e in zip(keys, exp):
        if e is None:
            assert r[k] is None, k
        else:
            assert r[k] == shown(e), (k, r[k], e)


def test_defaults():
    r = via_properties()
    check(r, ("0.4021", "1.3262", "57.429", "0.00153", "6891.661", "25.4032", "0.00599", "34.56", "1.9785"))
    check(r, ("7.7739", "6.20", "0.0573", "107.6", "179.3", "17.9", "3.0273"), INFO)
    assert not r["aspect_ratio_exceeded"]


MULTI = [  # (furo, pad, abertura, altura, plating, Er, elevação, ambiente) -> C L Zo R f T P A I
    ((8, 20, 40, 62, 1, 4.6, 20, 22), ("0.4021", "1.3965", "58.931", "0.00187", "6716.009", "26.0677", "0.00580", "28.27", "1.7611")),
    ((15, 20, 40, 62, 1, 4.6, 20, 22), ("0.4021", "1.1985", "54.594", "0.00105", "7249.525", "24.1492", "0.00636", "50.27", "2.4587")),
    ((4, 20, 40, 62, 1, 4.6, 20, 22), ("0.4021", "1.6148", "63.370", "0.00337", "6245.556", "28.0312", "0.00528", "15.71", "1.2523")),
    ((40, 60, 80, 62, 1, 4.6, 20, 22), ("1.2064", "0.8896", "27.155", "0.00041", "4858.176", "36.0363", "0.00739", "128.81", "4.2436")),
    ((10, 20, 40, 31, 1, 4.6, 20, 22), ("0.2011", "0.5540", "52.490", "0.00077", "15080.276", "11.6092", "0.00149", "34.56", "1.3953")),
    ((10, 20, 40, 250, 1, 4.6, 20, 22), ("1.6215", "7.1186", "66.258", "0.00617", "1481.378", "118.1809", "0.04522", "34.56", "2.7074")),
    ((10, 20, 40, 62, 0.1, 4.6, 20, 22), ("0.4021", "1.3262", "57.429", "0.01666", "6891.661", "25.4032", "0.00409", "3.17", "0.4953")),
    ((10, 30, 40, 62, 1, 4.6, 20, 22), ("1.2064", "1.3262", "33.156", "0.00153", "3978.902", "43.9997", "0.00599", "34.56", "1.9785")),
    ((10, 20, 60, 62, 1, 4.6, 20, 22), ("0.2011", "1.3262", "81.216", "0.00153", "9746.281", "17.9628", "0.00599", "34.56", "1.9785")),
    ((10, 20, 40, 62, 1, 1.0, 20, 22), ("0.0874", "1.3262", "123.171", "0.00153", "14780.967", "11.8443", "0.00599", "34.56", "1.9785")),
    ((10, 20, 40, 62, 1, 4.6, 100, 22), ("0.4021", "1.3262", "57.429", "0.00211", "6891.661", "25.4032", "0.03684", "34.56", "4.1796")),
    ((10, 20, 40, 62, 1, 4.6, 20, 50), ("0.4021", "1.3262", "57.429", "0.00180", "6891.661", "25.4032", "0.00705", "34.56", "1.9785")),
    ((12, 24, 50, 93, 0.7, 3.8, 35, 30), ("0.4600", "2.0948", "67.485", "0.00329", "5127.293", "34.1448", "0.02690", "27.93", "2.8602")),
    ((6, 16, 28, 47, 1.4, 4.2, 75, 10), ("0.3711", "1.0612", "53.475", "0.00152", "8019.861", "21.8296", "0.01159", "32.55", "2.7600")),
    ((20, 36, 60, 125, 2, 4.6, 150, 25), ("1.2161", "2.6790", "46.935", "0.00122", "2788.343", "62.7866", "0.31309", "138.23", "16.0141")),
    ((8, 18, 30, 15, 0.5, 3.5, 5, -5), ("0.1110", "0.2297", "45.486", "0.00065", "31511.676", "5.5557", "0.00006", "13.35", "0.3129")),
]


@pytest.mark.parametrize("args,exp", MULTI)
def test_multilayer(args, exp):
    d, pad, ap, h, t, er, rise, amb = args
    check(via_properties(d, pad, ap, h, t, er=er, temp_rise_c=rise, ambient_c=amb), exp)


def test_info_panel():
    r = via_properties(12, 24, 50, 93, 0.7, er=3.8, temp_rise_c=35, ambient_c=30, via_count=3)
    check(r, ("14.2969", "7.75", "0.1024", "149.0", "332.7", "110.9", "9.4038"), INFO)
    r = via_properties(8, 18, 30, 15, 0.5, er=3.5, temp_rise_c=5, ambient_c=-5)
    check(r, ("-11.9833", "1.88", "0.0234", "32.0", "112.3", "11.2", "0.2024"), INFO)
    # furo 1, altura 1000, plating 0.1: AR 1000:1
    r = via_properties(1, 3, 40, 1000, 0.1)
    check(r, ("19.3744", "1000.00", "0.5420", "107.6", "289141.6", "28914.2", "462.2624"), INFO)
    assert r["aspect_ratio_exceeded"]


def test_height_modifier_steps():
    # corrente em degraus de 10 mil de altura (furo 40, plating 3 -> 405.27 sq mils)
    obs = {1: "3.4737", 9: "3.4737", 11: "4.1685", 21: "5.0369", 30: "5.8185", 41: "6.5133", 51: "7.3817",
           60: "8.2502", 71: "8.6844", 81: "9.5528", 99: "10.4212", 250: "11.2897"}
    for h, e in obs.items():
        assert via_properties(40, 60, 80, h, 3)["current_a"] == shown(e), h


def test_temp_rise_bins():
    # furo 40, plating 3, altura 250: (k, c) mudam em 20 / 60 / 100 °C de elevação
    obs = {1: "3.0215", 20: "11.2897", 21: "12.1872", 40: "16.1821", 59: "19.2001", 60: "20.2461",
           99: "25.2368", 100: "25.9326", 200: "35.1802"}
    for rise, e in obs.items():
        assert via_properties(40, 60, 80, 250, 3, temp_rise_c=rise)["current_a"] == shown(e), rise


def test_temp_rise_above_limit_is_an_error():
    with pytest.raises(ValueError, match="200"):  # antes a tela dizia +300 °C e a conta usava 200
        via_properties(temp_rise_c=300)


def test_resistance_temperature_table():
    # furo 1, altura 1000, plating 0.1: resistividade tabelada por faixas de 20 °C
    obs = {(0, 1): "1.81732", (0, 20): "1.96397", (0, 21): "2.12653", (0, 40): "2.28470", (0, 42): "2.46798",
           (0, 60): "2.62867", (0, 61): "2.81904", (0, 200): "4.14529", (-1, 1): "1.66643", (-20, 1): "1.53138",
           (22, 1): "2.14318", (127, 1): "3.45831"}
    for (amb, rise), e in obs.items():
        r = saturn(via_properties(1, 3, 40, 1000, 0.1, temp_rise_c=rise, ambient_c=amb))
        assert r["resistance_ohm"] == shown(e), (amb, rise)


def test_out_of_range_is_an_error_not_a_silent_swap():
    # o Saturn troca calado: furo 0,3 (mm digitado em mil) vira 1 mil, altura 2000 vira 1000
    for args in ((0.3,), (-5,), (300, 400, 500), (40, 60, 80, 62, 10), (40, 60, 80, 62, 0.05), (10, 20, 40, 2000)):
        with pytest.raises(ValueError, match="fora da faixa"):
            via_properties(*args)
    assert via_properties(1, 3, 40, 1000, 0.1)["hole_mil"] == 1


def test_step_response_uses_the_trace_impedance():
    # Johnson: T10-90 = 2,2·C·Z0/2 com o Z0 da linha
    r = via_properties(10, 20, 22)
    assert r["step_response_ps"] == pytest.approx(1.1 * r["capacitance_pf"] * 50)


def test_two_layer_and_microvia():
    exp = (None, "1.1686", None, "0.00110", None, None, "0.01218", "53.53", "3.3347")
    r = via_properties(13, height_mil=59, plating_mil=1.2, temp_rise_c=45, layer_set="2layer")
    check(r, exp)
    check(r, ("10.8573", "4.54", "0.0623", "152.6", "110.1", "11.0", "3.6532"), INFO)
    r = via_properties(4, height_mil=3, plating_mil=0.6, layer_set="microvia")
    # o Saturn oculta R da microvia, mas a usa em P e na queda de tensão
    check(r, (None, None, None, None, None, "0.00004", "8.67", "0.3736"), KEYS[:3] + KEYS[4:])
    check(r, ("-13.8529", "0.75", "0.0431", "107.6", "34.6", "3.5", "0.1102"), INFO)
    assert via_properties(10, height_mil=20, plating_mil=3, layer_set="microvia")["aspect_ratio_exceeded"]


def test_program_options():
    pts = [({}, "2.0826", "1.1698"), ({"temp_rise_c": 60}, "3.4603", "1.8969"),
           ({"height_mil": 250, "plating_mil": 0.3}, "0.9972", "0.4659"),
           ({"height_mil": 250, "temp_rise_c": 10}, "1.5351", "0.8623"),
           ({"height_mil": 250, "temp_rise_c": 100}, "4.3996", "2.3749")]
    for kw, no_height, ipc2221 in pts:
        assert via_properties(**kw, via_height_enabled=False)["current_a"] == shown(no_height), kw
        for ver in ("2152", "2221"):  # sem modificadores e IPC-2221A dão o mesmo valor no Saturn
            assert via_properties(**kw, ipc_version=ver)["current_a"] == shown(ipc2221), kw


def test_invalid():
    with pytest.raises(ValueError):
        via_properties(20, 20, 40)
    with pytest.raises(ValueError):
        via_properties(10, 20, 20)


DIFF = [  # (furo, H, W, S, aniso %, Er, GBd, Zpar) -> stub, Zodd, Zdiff, perda, Er eff
    ((10, 40, 62, 60, 18, 4.6, 1, 100), ("304.19", "53.838", "107.677", "-0.6543", "7.626")),
    ((5, 40, 62, 60, 18, 4.6, 1, 100), ("320.77", "72.776", "145.552", "-3.5645", "6.858")),
    ((20, 40, 62, 60, 18, 4.6, 1, 100), ("273.37", "34.420", "68.840", "-3.5441", "9.442")),
    ((10, 200, 62, 60, 18, 4.6, 1, 100), ("382.24", "67.653", "135.306", "-2.8241", "4.829")),
    ((10, 40, 40, 60, 18, 4.6, 1, 100), ("280.59", "49.662", "99.325", "-0.0589", "8.962")),
    ((10, 40, 62, 20, 18, 4.6, 1, 100), ("417.25", "39.250", "78.500", "-2.2296", "4.053")),
    ((10, 40, 62, 200, 18, 4.6, 1, 100), ("249.33", "65.684", "131.369", "-2.5310", "11.351")),
    ((10, 40, 62, 60, 0, 4.6, 1, 100), ("317.58", "56.209", "112.418", "-1.0465", "6.996")),
    ((10, 40, 62, 60, 50, 4.6, 1, 100), ("284.05", "50.275", "100.550", "-0.0477", "8.745")),
    ((10, 40, 62, 60, 18, 1.0, 1, 100), ("652.41", "115.471", "230.941", "-8.7488", "1.658")),
    ((10, 40, 62, 60, 18, 10, 1, 100), ("206.31", "36.515", "73.030", "-2.9436", "16.578")),
    ((10, 40, 62, 60, 18, 4.6, 0.5, 50), ("608.37", "53.838", "107.677", "-7.9107", "7.626")),
    ((10, 40, 62, 60, 18, 4.6, 28, 120), ("10.86", "53.838", "107.677", "-0.9667", "7.626")),
    ((8, 30, 45, 40, 10, 3.7, 10, 85), ("34.99", "57.287", "114.573", "-2.7862", "5.765")),
    ((12, 50, 80, 90, 0, 4.0, 25.78, 100), ("12.88", "64.116", "128.232", "-2.2939", "6.401")),
]


@pytest.mark.parametrize("args,exp", DIFF)
def test_differential_via(args, exp):
    d, hh, ww, s, an, er, baud, z0 = args
    r = differential_via(d, hh, ww, s, er=er, anisotropy_pct=an, baud_gbd=baud, pair_z_ohm=z0)
    keys = ("max_stub_length_mil", "odd_mode_impedance_ohm", "differential_impedance_ohm",
            "insertion_loss_db", "er_effective")
    gamma = abs(r["differential_impedance_ohm"] - z0) / (r["differential_impedance_ohm"] + z0)
    check({**r, "insertion_loss_db": 40 * math.log10(1 - gamma)}, exp, keys)  # a conta do Saturn
    # a nossa: o mínimo de |S21| de um trecho de linha Zvia entre dois Zpar, em qualquer comprimento
    q = r["differential_impedance_ohm"] / z0
    worst = min(1 / math.hypot(math.cos(t), (q + 1 / q) / 2 * math.sin(t)) for t in (math.pi * n / 400 for n in range(401)))
    assert r["insertion_loss_db"] == pytest.approx(20 * math.log10(worst), abs=1e-6)
