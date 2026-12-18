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


# ------------------------------------------------ com perdas e dispersão
def test_lossy_engine_reduces_to_exact_lossless():
    cases = [
        ("microstrip", 6, 4, 10, 1.4, 4.6, 2000, 0.5, 1.0),
        ("microstrip", 6, 6, 5, 2.1, 4.6, 2000, 0.5, 3.3, 25, 1e12),
        ("stripline", 6, 6, 12, 0.7, 4.6, 3000, 0.3, 1.0, 10, 1e12),
        ("microstrip", 6, 4, 10, 1.4, 4.6, 3000, 0.1, 1.0),
    ]
    for args in cases:
        r = X.crosstalk_lossy(*args, tand=0, rho_ohm_m=0, dispersion=False)
        assert r["next_v"] == pytest.approx(r["lossless_next_v"], rel=0.02), args
        assert r["fext_v"] == pytest.approx(r["lossless_fext_v"], rel=0.02, abs=2e-4), args


def test_djordjevic_sarkar_dielectric():
    assert X.dielectric(4.6, 0.02, 1e9, 1e9) == pytest.approx((4.6, 0.02))
    dk = [X.dielectric(4.6, 0.02, f)[0] for f in (1e6, 1e8, 1e9, 1e10, 1e11)]
    assert dk == sorted(dk, reverse=True)  # Dk cai com a frequência (causal)
    assert X.dielectric(4.6, 0.0, 1e10) == (4.6, 0.0)


# qucsator_rf (Qucs) MCOUPLED, Kirschning/Kirschning, portas de 50 Ω: (f GHz, S21, S31, S41).
# Até 2 GHz a diferença do p1 (o Qucs tem 0.27488*(...) onde o artigo e o KiCad têm
# 0.27488+(...)·u) é desprezível; com tanδ o nosso Dk(f) causal difere do Er fixo do Qucs.
QUCS_DISP = [
    (0.5, complex(0.483873, -0.750291), complex(-0.123325, 0.031046), complex(0.208483, 0.088795)),
    (1.0, complex(-0.225044, -0.848407), complex(-0.001411, 0.109930), complex(0.217075, -0.072909)),
    (1.5, complex(-0.925400, -0.343049), complex(-0.024404, 0.083711), complex(0.006351, -0.049154)),
    (2.0, complex(-0.699659, 0.565057), complex(0.187553, 0.111194), complex(0.192217, 0.122966)),
]
QUCS_DIEL = [
    (0.5, complex(0.481022, -0.744228), complex(-0.121747, 0.031212), complex(0.207147, 0.087430)),
    (1.0, complex(-0.222911, -0.835845), complex(-0.002458, 0.108392), complex(0.214453, -0.070899)),
    (1.5, complex(-0.899867, -0.332006), complex(-0.019033, 0.084893), complex(0.014583, -0.045156)),
    (2.0, complex(-0.681071, 0.544361), complex(0.179810, 0.104399), complex(0.187793, 0.114604)),
]


@pytest.mark.parametrize("refs,tand,tol", [(QUCS_DISP, 0.0, 0.002), (QUCS_DIEL, 0.02, 0.015)])
def test_sparams_vs_qucsator(refs, tand, tol):
    ours = X.coupled_sparams("microstrip", 6, 4, 10, 0.0, 4.6, 2000, [r[0] for r in refs], tand=tand, rho_ohm_m=0)
    for o, (_, s21, s31, s41) in zip(ours, refs):
        assert abs(o["s21"] - s21) < tol and abs(o["s31"] - s31) < tol and abs(o["s41"] - s41) < tol


def _alpha_c_db_per_in(kind, w, h, t, er, f):
    """Perda no condutor da linha isolada pela regra de Wheeler do módulo."""
    from math import pi, sqrt
    rs = sqrt(pi * f * X._MU0 * 1.72e-8)
    dz, _ = X._wheeler_dz_dn(kind, w, 1e4, h, t)
    f_ = X.coupled_microstrip if kind == "microstrip" else X.coupled_stripline
    z = f_(w, 1e4, h, t, er)["z_even"]
    return rs / X._ETA0 * dz / (2 * z) * 8.686 * 0.0254


@pytest.mark.parametrize("w,b,t,er", [(8, 20, 1.4, 4.6), (4, 20, 0.7, 4.6), (14, 30, 1.4, 3.5)])
def test_conductor_loss_stripline_vs_pozar(w, b, t, er):
    from math import log, pi, sqrt
    f = 1e9
    rs = sqrt(pi * f * X._MU0 * 1.72e-8)
    z = X.coupled_stripline(w, 1e4, b, t, er)["z_even"]
    W, B, T = (x * 25.4e-6 for x in (w, b, t))
    if sqrt(er) * z < 120:  # Pozar, Microwave Engineering, eq. de αc da stripline
        a = 2.7e-3 * rs * er * z / (30 * pi * (B - T)) * (1 + 2 * W / (B - T) + (B + T) / (B - T) * log((2 * B - T) / T) / pi)
    else:
        a = 0.16 * rs / (z * B) * (1 + B / (0.5 * W + 0.7 * T) * (0.5 + 0.414 * T / W + log(4 * pi * W / T) / (2 * pi)))
    assert _alpha_c_db_per_in("stripline", w, b, t, er, f) == pytest.approx(a * 8.686 / 39.37, rel=0.06)


@pytest.mark.parametrize("w,h,t,er", [(10, 10, 1.4, 4.6), (5, 5, 0.7, 3.5), (20, 10, 1.4, 4.6), (6, 10, 0.7, 4.6)])
def test_conductor_loss_microstrip_vs_pucel(w, h, t, er):
    """Pucel, Massé & Hartwig (forma de Gupta); o Qucs (Hammerstad) dá 10–20 % a mais."""
    from math import log, pi, sqrt
    f = 1e9
    rs = sqrt(pi * f * X._MU0 * 1.72e-8)
    dw = t / pi * (1 + log(2 * h / t)) if w / h >= 1 / (2 * pi) else t / pi * (1 + log(4 * pi * w / t))
    we = w + dw
    big = h if w / h >= 1 / (2 * pi) else 2 * pi * w
    a_ = 1 + h / we * (1 + log(2 * big / t) / pi)
    m = X.coupled_microstrip(w, 1e4, h, t, er)
    z, ee = m["z_even"], m["er_even"]
    if w / h <= 1:
        a = 1.38 * a_ * rs / (h * z) * (32 - (we / h) ** 2) / (32 + (we / h) ** 2)
    else:
        a = 6.1e-5 * a_ * rs * z * ee / h * (we / h + 0.667 * (we / h) / (we / h + 1.444))
    assert _alpha_c_db_per_in("microstrip", w, h, t, er, f) == pytest.approx(a * 1000, rel=0.08)


def _engine_const_rlgc(args, rs, rl, R, G):
    """Motor no tempo do módulo com R e G constantes (para comparar com o SPICE)."""
    import cmath
    r = X.crosstalk(*args)
    L, Lm = r["l_nh_in"] * 1e-9 / 0.0254, r["lm_nh_in"] * 1e-9 / 0.0254
    C, Cm = r["c_pf_in"] * 1e-12 / 0.0254, r["cm_pf_in"] * 1e-12 / 0.0254
    ell = args[6] * 25.4e-6
    modes = [(L + Lm, C - Cm), (L - Lm, C + Cm)]

    def abcd(f, mode):
        if f == 0:
            return 1.0, R * ell, G * ell, 1.0
        lm, cm = modes[mode]
        zs, ys = R + 2j * cmath.pi * f * lm, G + 2j * cmath.pi * f * cm
        g, zc = cmath.sqrt(zs * ys), cmath.sqrt(zs / ys)
        return cmath.cosh(g * ell), zc * cmath.sinh(g * ell), cmath.sinh(g * ell) / zc, cmath.cosh(g * ell)

    z0 = r["z0"]
    rs, rl = (z0 if rs is None else rs), (z0 if rl is None else rl)
    tr, td = args[7] * 1e-9, r["td_ns"] * 1e-9
    t_win, f_max = max(64 * td, 24 * tr, 2e-9), 20 / tr
    n = 1
    while n < 2 * f_max * t_win:
        n *= 2
    near, far, _, dt = X._step_response(abcd, rs, 0 if rl >= 1e9 else 1 / rl, args[8] * (rs + z0) / z0, tr, n,
                                        1 / t_win, f_max)
    stop = int(min(n, (40 * td + 6 * tr) / dt))
    return max(near[:stop], key=abs), max(far[:stop], key=abs)


# ngspice, escada RLGC acoplada (R em série e G para a terra por trilha, constantes)
SPICE_LOSSY = [
    (("microstrip", 6, 4, 10, 1.4, 4.6, 4000, 0.5, 1.0), None, None, 300.0, 0.0, 0.15610, -0.05501),
    (("microstrip", 6, 4, 10, 1.4, 4.6, 4000, 0.5, 1.0), None, None, 300.0, 0.02, 0.15201, -0.05253),
    (("microstrip", 6, 6, 5, 2.1, 4.6, 3000, 0.3, 3.3), 25, 1e9, 500.0, 0.01, 0.13750, 0.37045),
    (("stripline", 6, 6, 12, 0.7, 4.6, 4000, 0.3, 1.0), 10, 1e9, 400.0, 0.0, 0.01236, 0.05774),
]


@pytest.mark.parametrize("args,rs,rl,R,G,next_ref,fext_ref", SPICE_LOSSY)
def test_lossy_time_engine_vs_spice(args, rs, rl, R, G, next_ref, fext_ref):
    n, f = _engine_const_rlgc(args, rs, rl, R, G)
    assert n == pytest.approx(next_ref, rel=0.015)
    assert f == pytest.approx(fext_ref, rel=0.04)


def test_losses_physics():
    base = dict(t=1.4, er=4.6, length_mil=10000, risetime_ns=0.05, voltage_v=1.0)
    lossy = X.crosstalk_lossy("microstrip", 6, 4, 10, **base)
    assert abs(lossy["fext_v"]) < abs(lossy["lossless_fext_v"])  # perdas suavizam a borda → FEXT menor
    assert lossy["far_risetime_ns"] > 0.04 * 4  # 50 ps chegam bem mais lentos em 10"
    rough = X.crosstalk_lossy("microstrip", 6, 4, 10, roughness_um=2.0, **base)
    assert rough["far_risetime_ns"] > lossy["far_risetime_ns"]  # rugosidade = mais perda
