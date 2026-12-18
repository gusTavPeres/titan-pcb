"""Crosstalk (NEXT/FEXT): validado contra solver de campo (atlc) e SPICE (ngspice).

As referências foram geradas fora do pytest (atlc 4.6.1, diferenças finitas,
5 px/mil, caixa de terra a 10H; ngspice 45, escada LC acoplada com segmentos
<< tr) e gravadas aqui. O próprio atlc a 5 px/mil erra ~1–3 % em Z, então as
tolerâncias somam o erro do modelo e o do solver.
"""

import pytest

from titan_pcb import crosstalk as X

# (geometria, W, S, H, T, Er, atlc: Zpar, Zímpar, εpar, εímpar)  — mils
ATLC = [
    ("microstrip", 6, 2, 10, 0.2, 4.6, 118.25, 52.315, 3.31, 2.735),
    ("microstrip", 6, 2, 10, 1.4, 4.6, 112.808, 42.649, 3.203, 2.321),
    ("microstrip", 6, 4, 10, 0.2, 3.5, 125.879, 68.271, 2.623, 2.236),
    ("microstrip", 6, 4, 10, 0.2, 4.6, 111.758, 61.238, 3.328, 2.779),
    ("microstrip", 6, 4, 10, 0.2, 10.0, 78.334, 43.747, 6.774, 5.446),
    ("microstrip", 6, 4, 10, 1.4, 3.5, 119.546, 58.398, 2.555, 2.024),
    ("microstrip", 6, 4, 10, 1.4, 4.6, 106.466, 52.866, 3.221, 2.47),
    ("microstrip", 6, 4, 10, 1.4, 10.0, 75.16, 38.532, 6.464, 4.65),
    ("microstrip", 6, 8, 10, 0.2, 4.6, 103.223, 71.327, 3.341, 2.836),
    ("microstrip", 6, 8, 10, 1.4, 4.6, 97.911, 63.785, 3.23, 2.597),
    ("microstrip", 6, 15, 10, 0.2, 3.5, 107.674, 88.891, 2.618, 2.329),
    ("microstrip", 6, 15, 10, 0.2, 4.6, 95.648, 79.501, 3.318, 2.912),
    ("microstrip", 6, 15, 10, 0.2, 10.0, 67.131, 56.475, 6.736, 5.771),
    ("microstrip", 6, 15, 10, 1.4, 3.5, 101.082, 80.628, 2.542, 2.196),
    ("microstrip", 6, 15, 10, 1.4, 4.6, 90.13, 72.527, 3.197, 2.714),
    ("microstrip", 6, 15, 10, 1.4, 10.0, 63.828, 52.189, 6.374, 5.242),
    ("microstrip", 10, 2, 10, 0.2, 4.6, 90.159, 43.889, 3.449, 2.797),
    ("microstrip", 10, 2, 10, 1.4, 4.6, 87.146, 36.956, 3.365, 2.424),
    ("microstrip", 10, 4, 10, 0.2, 4.6, 86.277, 50.386, 3.462, 2.848),
    ("microstrip", 10, 4, 10, 1.4, 4.6, 83.316, 44.697, 3.378, 2.579),
    ("microstrip", 10, 8, 10, 0.2, 4.6, 80.868, 57.639, 3.467, 2.915),
    ("microstrip", 10, 8, 10, 1.4, 4.6, 77.856, 52.77, 3.381, 2.713),
    ("microstrip", 10, 15, 10, 0.2, 4.6, 75.761, 63.512, 3.438, 3.001),
    ("microstrip", 10, 15, 10, 1.4, 4.6, 72.58, 59.174, 3.344, 2.837),
    ("microstrip", 15, 4, 10, 0.2, 3.5, 76.59, 47.29, 2.799, 2.342),
    ("microstrip", 15, 4, 10, 0.2, 10.0, 47.045, 29.997, 7.419, 5.821),
    ("microstrip", 15, 4, 10, 1.4, 3.5, 74.474, 42.495, 2.755, 2.176),
    ("microstrip", 15, 4, 10, 1.4, 10.0, 45.998, 27.494, 7.223, 5.199),
    ("microstrip", 15, 15, 10, 0.2, 3.5, 68.776, 58.003, 2.777, 2.459),
    ("microstrip", 15, 15, 10, 0.2, 10.0, 42.373, 36.433, 7.317, 6.233),
    ("microstrip", 15, 15, 10, 1.4, 3.5, 66.442, 54.616, 2.729, 2.365),
    ("microstrip", 15, 15, 10, 1.4, 10.0, 41.218, 34.697, 7.092, 5.859),
    ("microstrip", 20, 2, 10, 0.2, 4.6, 57.492, 33.055, 3.668, 2.947),
    ("microstrip", 20, 2, 10, 1.4, 4.6, 56.317, 28.971, 3.61, 2.622),
    ("microstrip", 20, 2, 10, 2.8, 4.6, 55.456, 25.675, 3.565, 2.371),
    ("microstrip", 20, 4, 10, 0.2, 4.6, 55.888, 36.755, 3.673, 3.01),
    ("microstrip", 20, 4, 10, 1.4, 4.6, 54.714, 33.666, 3.615, 2.786),
    ("microstrip", 20, 4, 10, 2.8, 4.6, 53.881, 31.113, 3.571, 2.601),
    ("microstrip", 20, 8, 10, 0.2, 4.6, 53.506, 40.72, 3.668, 3.089),
    ("microstrip", 20, 8, 10, 1.4, 4.6, 52.284, 38.285, 3.61, 2.929),
    ("microstrip", 20, 8, 10, 2.8, 4.6, 51.447, 36.288, 3.565, 2.795),
    ("microstrip", 20, 15, 10, 0.2, 4.6, 51.062, 43.885, 3.633, 3.184),
    ("microstrip", 20, 15, 10, 1.4, 4.6, 49.732, 41.841, 3.569, 3.059),
    ("microstrip", 20, 15, 10, 2.8, 4.6, 48.834, 40.208, 3.522, 2.955),
    ("stripline", 8, 3, 20, 0.2, 4.6, 63.263, 38.61, 4.6, 4.6),
    ("stripline", 8, 3, 20, 1.4, 4.6, 56.618, 30.939, 4.6, 4.6),
    ("stripline", 8, 6, 20, 0.2, 4.6, 59.134, 44.301, 4.6, 4.6),
    ("stripline", 8, 6, 20, 1.4, 4.6, 52.62, 37.355, 4.6, 4.6),
    ("stripline", 8, 12, 20, 0.2, 4.6, 54.881, 49.238, 4.6, 4.6),
    ("stripline", 8, 12, 20, 1.4, 4.6, 48.388, 42.606, 4.6, 4.6),
    ("stripline", 8, 25, 20, 0.2, 4.6, 52.473, 51.756, 4.6, 4.6),
    ("stripline", 8, 25, 20, 1.4, 4.6, 45.944, 45.211, 4.6, 4.6),
    ("stripline", 14, 3, 20, 0.2, 4.6, 43.857, 30.115, 4.6, 4.6),
    ("stripline", 14, 3, 20, 1.4, 4.6, 39.843, 25.01, 4.6, 4.6),
    ("stripline", 14, 3, 20, 2.8, 4.6, 36.19, 21.148, 4.6, 4.6),
    ("stripline", 14, 6, 20, 0.2, 4.6, 41.781, 33.57, 4.6, 4.6),
    ("stripline", 14, 6, 20, 1.4, 4.6, 37.796, 29.101, 4.6, 4.6),
    ("stripline", 14, 6, 20, 2.8, 4.6, 34.268, 25.526, 4.6, 4.6),
    ("stripline", 14, 12, 20, 0.2, 4.6, 39.545, 36.43, 4.6, 4.6),
    ("stripline", 14, 12, 20, 1.4, 4.6, 35.526, 32.251, 4.6, 4.6),
    ("stripline", 14, 12, 20, 2.8, 4.6, 32.067, 28.787, 4.6, 4.6),
    ("stripline", 14, 25, 20, 0.2, 4.6, 38.236, 37.84, 4.6, 4.6),
    ("stripline", 14, 25, 20, 1.4, 4.6, 34.166, 33.751, 4.6, 4.6),
    ("stripline", 14, 25, 20, 2.8, 4.6, 30.719, 30.304, 4.6, 4.6),
]


def _kb(ze, zo, ee, eo):
    c = X._C_MIL_PER_NS
    ve, vo = c / ee**0.5, c / eo**0.5
    lp, lm, cm, cp = ze / ve, zo / vo, 1 / (ze * ve), 1 / (zo * vo)
    return ((lp - lm) / (lp + lm) + (cp - cm) / (cp + cm)) / 4


@pytest.mark.parametrize("kind,w,s,h,t,er,ze,zo,ee,eo", ATLC)
def test_modes_vs_field_solver(kind, w, s, h, t, er, ze, zo, ee, eo):
    f = X.coupled_microstrip if kind == "microstrip" else X.coupled_stripline
    m = f(w, s, h, t, er)
    assert m["z_even"] == pytest.approx(ze, rel=0.08)
    assert m["z_odd"] == pytest.approx(zo, rel=0.08)
    assert m["er_even"] == pytest.approx(ee, rel=0.05)
    assert m["er_odd"] == pytest.approx(eo, rel=0.06)
    kb, kb_ref = _kb(m["z_even"], m["z_odd"], m["er_even"], m["er_odd"]), _kb(ze, zo, ee, eo)
    s_over_h = s / (h if kind == "microstrip" else h / 2)  # stripline: altura até cada plano
    if s_over_h <= 0.8:  # acoplamento forte, onde o crosstalk importa
        assert kb == pytest.approx(kb_ref, rel=0.08)
    else:
        assert kb == pytest.approx(kb_ref, abs=0.005)


# (args de crosstalk, NEXT e FEXT da escada LC no ngspice)
SPICE = [
    (("microstrip", 6, 4, 10, 1.4, 4.6, 2000, 0.5, 1.0, None, None), 0.17342, -0.03796),
    (("microstrip", 6, 6, 5, 2.1, 4.6, 2000, 0.5, 3.3, 25, 1e9), 0.16910, 0.52382),
    (("microstrip", 10, 5, 10, 1.4, 4.6, 1000, 1.0, 1.0, 100, 30), 0.05808, -0.00785),
    (("stripline", 6, 6, 12, 0.7, 4.6, 3000, 0.3, 1.0, 10, 1e9), 0.01444, -0.03561),
    (("stripline", 8, 3, 20, 1.4, 4.0, 2000, 0.5, 1.0, None, None), 0.15212, 0.0),
]


@pytest.mark.parametrize("args,next_ref,fext_ref", SPICE)
def test_time_domain_vs_spice(args, next_ref, fext_ref):
    r = X.crosstalk(*args)
    assert r["next_v"] == pytest.approx(next_ref, rel=0.015)
    assert r["fext_v"] == pytest.approx(fext_ref, rel=0.04, abs=1e-5)


def _sampled_peaks(r, length, tr, v):
    """Diagrama de ricochete amostrado (implementação independente da do módulo)."""
    ze, zo, z0 = r["z_even"], r["z_odd"], r["z0"]
    tde, tdo = length * r["er_even"] ** 0.5 / X._C_MIL_PER_NS, length * r["er_odd"] ** 0.5 / X._C_MIL_PER_NS
    ramp = lambda t: min(max(t / tr, 0.0), 1.0)  # noqa: E731

    def mode(zm, td, t, far):
        launch = v * zm / (zm + z0)
        g = (z0 - zm) / (z0 + zm)
        if far:
            return sum(launch * (1 + g) * g ** (2 * k) * ramp(t - (2 * k + 1) * td) for k in range(30))
        return launch * ramp(t) + sum(launch * g**k * g ** (k - 1) * (1 + g) * ramp(t - 2 * k * td) for k in range(1, 30))

    ts = [i * tr / 400 for i in range(int((8 * max(tde, tdo) + 3 * tr) / (tr / 400)))]
    near = [mode(ze, tde, t, False) - mode(zo, tdo, t, False) for t in ts]
    far = [mode(ze, tde, t, True) - mode(zo, tdo, t, True) for t in ts]
    return max(near, key=abs), max(far, key=abs)


@pytest.mark.parametrize("length,tr", [(500, 1.0), (2000, 0.5), (6000, 0.5), (3000, 0.1)])
def test_peaks_match_independent_bounce(length, tr):
    r = X.crosstalk("microstrip", 6, 4, 10, 1.4, 4.6, length, tr, 1.0)
    n, f = _sampled_peaks(r, length, tr, 1.0)
    assert r["next_v"] == pytest.approx(n, abs=2e-4)
    assert r["fext_v"] == pytest.approx(f, abs=2e-4)


def test_first_order_estimates_and_physics():
    weak = X.crosstalk("microstrip", 5, 15, 5, 0.7, 3.5, 2000, 0.5, 1.0)
    assert weak["next_v"] == pytest.approx(weak["next_est_v"], rel=0.01)  # acoplamento fraco: 1ª ordem vale
    assert weak["fext_v"] == pytest.approx(weak["fext_est_v"], rel=0.01)
    assert weak["fext_v"] < 0  # microstrip: FEXT negativo (Lm/L > Cm/C)
    strip = X.crosstalk("stripline", 6, 6, 12, 0.7, 4.6, 2000, 0.5, 1.0)
    assert strip["kf"] == pytest.approx(0, abs=1e-12) and strip["fext_v"] == pytest.approx(0, abs=1e-9)
    short = X.crosstalk("microstrip", 6, 4, 10, 1.4, 4.6, 200, 1.0, 1.0)
    assert short["next_v"] < short["kb"] * 0.2  # bem abaixo da saturação (200 mil << Lsat)
    assert X.crosstalk("microstrip", 6, 4, 10, 1.4, 4.6, 2000, 0.5, 2.0)["next_v"] == pytest.approx(
        2 * X.crosstalk("microstrip", 6, 4, 10, 1.4, 4.6, 2000, 0.5, 1.0)["next_v"])  # linear na tensão
    with pytest.raises(ValueError):
        X.crosstalk("coplanar", 6, 4, 10)
    with pytest.raises(ValueError):
        X.crosstalk("microstrip", 6, 0, 10)
