"""Crosstalk entre duas trilhas paralelas (NEXT e FEXT), por modos par/ímpar.

Diferente da calculadora "Unsupported" do Saturn (differential.crosstalk, que
nem o Saturn garante), aqui o caminho é o da teoria de linhas acopladas:

1. impedâncias e permissividades efetivas dos modos par e ímpar:
   - microstrip: Kirschning & Jansen (IEEE MTT-32, 1984), estático; espessura
     pelas capacitâncias no ar/dielétrico com as larguras efetivas de
     Hammerstad & Jensen e as paredes como placas paralelas;
   - stripline: Cohn (IRE MTT-3, 1955), exato para espessura zero
     (integrais elípticas) com a correção de espessura do próprio Cohn e a
     stripline isolada de Wheeler (1978);
2. L, Lm, C, Cm por unidade de comprimento saem exatos dos modos:
   L ± Lm = Z_e,o / v_e,o  e  C ∓ Cm = 1 / (Z_e,o · v_e,o);
3. NEXT (backward) e FEXT (forward) com terminações casadas:
   Kb = (Lm/L + Cm/C) / 4,   V_next = Kb · V · min(1, len / Lsat),
   Lsat = tr · v / 2 (v = velocidade média dos modos),
   Kf = (Cm/C − Lm/L) / 2,   V_far = Kf · V · TD / tr  (TD = len / v).

Validado contra solver de campo (atlc, diferenças finitas) e simulação no
tempo de linhas acopladas (ngspice): ver tests/test_crosstalk.py.
Unidades: mils, ns, V. Tudo estático (sem dispersão nem perdas).
"""

from __future__ import annotations

import cmath
from math import atan, cos, cosh, exp, log, pi, sin, sqrt, tanh

_ETA0 = 376.730313668  # impedância do vácuo (ohm)
_C_MIL_PER_NS = 299_792_458.0 / 0.0254e-3 * 1e-9  # c em mil/ns (~11803)


# ------------------------------------------------------------ microstrip
def _hj_ab(u: float, er: float) -> tuple[float, float]:
    a = 1 + log((u**4 + (u / 52) ** 2) / (u**4 + 0.432)) / 49 + log(1 + (u / 18.1) ** 3) / 18.7
    b = 0.564 * ((er - 0.9) / (er + 3)) ** 0.053
    return a, b


def _hj_er(u: float, er: float) -> float:
    a, b = _hj_ab(u, er)
    return (er + 1) / 2 + (er - 1) / 2 * (1 + 10 / u) ** (-a * b)


def _hj_z_air(u: float) -> float:
    """Microstrip isolada no ar, Hammerstad & Jensen exato (sem o f(u) fixo do Saturn)."""
    f = 6 + (2 * pi - 6) * exp(-((30.666 / u) ** 0.7528))
    return _ETA0 / (2 * pi) * log(f / u + sqrt(1 + (2 / u) ** 2))


def _kj_static(u: float, g: float, er: float) -> tuple[float, float, float, float]:
    """Kirschning & Jansen estático, espessura zero: (Zpar, Zímpar, εpar, εímpar)."""
    v = u * (20 + g * g) / (10 + g * g) + g * exp(-g)
    er_e = _hj_er(v, er)
    es = _hj_er(u, er)
    d = 0.593 + 0.694 * exp(-0.562 * u)
    bo = 0.747 * er / (0.15 + er)
    co = bo - (bo - 0.207) * exp(-0.414 * u)
    ao = 0.7287 * (es - (er + 1) / 2) * (1 - exp(-0.179 * u))
    er_o = ((er + 1) / 2 + ao - es) * exp(-co * g**d) + es
    z1 = _hj_z_air(u) / sqrt(es)
    q1 = 0.8695 * u**0.194
    q2 = 1 + 0.7519 * g + 0.189 * g**2.31
    q3 = 0.1975 + (16.6 + (8.4 / g) ** 6) ** -0.387 + log(g**10 / (1 + (g / 3.4) ** 10)) / 241
    q4 = q1 / q2 * 2 / (exp(-g) * u**q3 + (2 - exp(-g)) * u**-q3)
    ze = sqrt(es / er_e) * z1 / (1 - z1 * sqrt(es) * q4 / _ETA0)
    q5 = 1.794 + 1.14 * log(1 + 0.638 / (g + 0.517 * g**2.43))
    q6 = 0.2305 + log(g**10 / (1 + (g / 5.8) ** 10)) / 281.3 + log(1 + 0.598 * g**1.154) / 5.1
    q7 = (10 + 190 * g * g) / (1 + 82.3 * g**3)
    q8 = exp(-6.5 - 0.95 * log(g) - (g / 0.15) ** 5)
    q9 = log(q7) * (q8 + 1 / 16.5)
    q10 = (q2 * q4 - q5 * exp(log(u) * q6 * u**-q9)) / q2
    zo = sqrt(es / er_o) * z1 / (1 - z1 * sqrt(es) * q10 / _ETA0)
    return ze, zo, er_e, er_o


def coupled_microstrip(w: float, s: float, h: float, t: float = 0.0, er: float = 4.6) -> dict[str, float]:
    """Modos par/ímpar da microstrip acoplada pela borda.

    Espessura zero: Kirschning & Jansen. Com espessura, cada modo é montado
    pelas capacitâncias: no ar (K&J com εr = 1 e a largura efetiva de ar de
    Hammerstad & Jensen) e com o dielétrico (K&J com εr e a largura efetiva de
    dielétrico), mais a capacitância de placas paralelas entre as paredes
    (2·ε0·t/s) no modo ímpar. Z = 1/(c·√(C·C_ar)), εeff = C/C_ar.
    ponytail: a correção de espessura de Jansen (a do Qucs) erra até 50 % no
    εeff ímpar contra o atlc, porque engrossar a trilha põe mais campo no AR;
    este arranjo foi o melhor de 5 variantes medidas (Kb ±7 % com S/H ≤ 0,8).
    """
    if min(w, s, h) <= 0 or t < 0 or er < 1:
        raise ValueError("W, S e H devem ser > 0, T >= 0 e Er >= 1")
    u, g, tn = w / h, s / h, t / h
    if tn > 0:  # larguras efetivas de Hammerstad & Jensen (ar e dielétrico)
        du_air = tn / pi * log(1 + 4 * exp(1) / (tn / tanh(sqrt(6.517 * u)) ** 2))
        du_diel = 0.5 * (1 + 1 / cosh(sqrt(er - 1))) * du_air
    else:
        du_air = du_diel = 0.0
    ze_d, zo_d, ee_d, eo_d = _kj_static(u + du_diel, g, er)
    ze_a, zo_a, _, _ = _kj_static(u + du_air, g, 1.0)
    y_wall = 2 * t / (_ETA0 * s)  # (2·ε0·t/s)·c, parede a parede pelo ar
    ye_d, ye_a = sqrt(ee_d) / ze_d, 1 / ze_a  # C·c de cada modo (1/ohm)
    yo_d, yo_a = sqrt(eo_d) / zo_d + y_wall, 1 / zo_a + y_wall
    return {
        "z_even": 1 / sqrt(ye_d * ye_a),
        "z_odd": 1 / sqrt(yo_d * yo_a),
        "er_even": ye_d / ye_a,
        "er_odd": yo_d / yo_a,
    }


# ------------------------------------------------------------- stripline
def _ellip_ratio(k: float) -> float:
    """K(k')/K(k) por média aritmético-geométrica (precisão de máquina)."""
    def agm_k(m: float) -> float:
        a, b = 1.0, sqrt(1 - m * m)
        for _ in range(60):
            a, b = (a + b) / 2, sqrt(a * b)
            if abs(a - b) < 1e-15:
                break
        return pi / (2 * a)
    return agm_k(sqrt(1 - k * k)) / agm_k(k)


def _stripline_wheeler(w: float, b: float, t: float, er: float) -> float:
    """Stripline isolada (centrada) com espessura, Wheeler 1978 (~0,5 %)."""
    x = t / b
    m = 6 / (3 + 2 * x / (1 - x))
    dw = x / (pi * (1 - x)) * (1 - 0.5 * log((x / (2 - x)) ** 2 + (0.0796 * x / (w / b + 1.1 * x)) ** m)) if t else 0.0
    wp = w / (b - t) + dw
    n = 8 / (pi * wp)
    return 30 / sqrt(er) * log(1 + 4 / (pi * wp) * (n + sqrt(n * n + 6.27)))


def coupled_stripline(w: float, s: float, b: float, t: float = 0.0, er: float = 4.6) -> dict[str, float]:
    """Modos par/ímpar da stripline acoplada pela borda, centrada entre planos a b."""
    if min(w, s, b) <= 0 or t < 0 or er < 1 or t >= b:
        raise ValueError("W, S e B devem ser > 0, 0 <= T < B e Er >= 1")
    a1, a2 = pi * w / (2 * b), pi * (w + s) / (2 * b)
    ze0 = 30 * pi / sqrt(er) * _ellip_ratio(tanh(a1) * tanh(a2))
    zo0 = 30 * pi / sqrt(er) * _ellip_ratio(tanh(a1) / tanh(a2))
    if t == 0:
        ze, zo = ze0, zo0
    else:  # Cohn 1955 (eqs. 18, 20, 22), como no Wcalc, com √εr no termo de placas paralelas
        x = t / b
        y = 1 / (1 - x)
        f_t = 2 * y * log(y + 1) - (y - 1) * log(y * y - 1)  # franja com espessura / (ε/π)
        f_0 = 2 * log(2)  # franja com espessura zero / (ε/π)
        zs0 = 30 * pi / sqrt(er) * _ellip_ratio(tanh(a1))  # isolada, espessura zero (exata)
        zs = _stripline_wheeler(w, b, t, er)  # isolada, com espessura
        ze = 1 / (1 / zs - (f_t / f_0) * (1 / zs0 - 1 / ze0))
        if s >= 5 * t:
            zo = 1 / (1 / zs + (f_t / f_0) * (1 / zo0 - 1 / zs0))
        else:  # paredes próximas: soma a capacitância de placas paralelas entre as trilhas
            # ponytail: o Wcalc usa εr nestes dois termos; √εr é o que fecha a
            # dimensão (1/Z = C·v) e bate com o atlc (−1,2 % contra −8 %).
            k = sqrt(er) / _ETA0
            zo = 1 / (1 / zo0 + (1 / zs - 1 / zs0) - 2 * k / pi * (f_t - f_0) + 2 * k * t / s)
    return {"z_even": ze, "z_odd": zo, "er_even": er, "er_odd": er}


# ------------------------------------------------------------- crosstalk
def _mode_waves(zm: float, td: float, vs: float, rs: float, rl: float, n: int):
    """Linha de um modo (fonte vs/2 com rs, carga rl): ondas (atraso, amplitude) nas pontas."""
    launch = vs / 2 * zm / (zm + rs)
    gs, gl = (rs - zm) / (rs + zm), (rl - zm) / (rl + zm)
    near = [(0.0, launch)] + [(2 * k * td, launch * gl**k * gs ** (k - 1) * (1 + gs)) for k in range(1, n)]
    far = [((2 * k + 1) * td, launch * (1 + gl) * (gl * gs) ** k) for k in range(n)]
    return near, far


def _peak(waves: list[tuple[float, float]], tr: float) -> float:
    """Pico (com sinal) da soma de rampas; a soma é linear por partes, basta olhar as quinas."""
    times = sorted({d for d, _ in waves} | {d + tr for d, _ in waves})
    best = 0.0
    for t in times:
        v = sum(a * min(max((t - d) / tr, 0.0), 1.0) for d, a in waves)
        if abs(v) > abs(best):
            best = v
    return best


def crosstalk(
    kind: str,
    w: float,
    s: float,
    h: float,
    t: float = 1.4,
    er: float = 4.6,
    length_mil: float = 1000.0,
    risetime_ns: float = 1.0,
    voltage_v: float = 1.0,
    r_source: float | None = None,
    r_load: float | None = None,
    waveforms: bool = False,
) -> dict[str, float]:
    """NEXT e FEXT na vítima para um degrau (rampa 0–100 % em risetime_ns) na agressora.

    kind: "microstrip" (h = altura do dielétrico) ou "stripline" (h = distância
    entre os planos, trilhas centradas). voltage_v = amplitude que entra numa
    linha isolada de impedância Z0. r_source/r_load = impedância do driver e do
    receptor, iguais nas duas trilhas (None = casado em Z0; use 1e12 para aberto).
    next_v/fext_v são os picos EXATOS da linha sem perdas (modos par/ímpar com
    todas as reflexões); kb/kf e next_est_v/fext_est_v são as estimativas de
    primeira ordem para terminações casadas. Tensões em V, tempos em ns, mil.
    Com waveforms=True também t_ns/near_v/far_v (exatos: a soma de rampas é
    linear por partes, então os pontos de quebra bastam).
    """
    if kind == "microstrip":
        m = coupled_microstrip(w, s, h, t, er)
    elif kind == "stripline":
        m = coupled_stripline(w, s, h, t, er)
    else:
        raise ValueError("kind deve ser 'microstrip' ou 'stripline'")
    if length_mil <= 0 or risetime_ns <= 0:
        raise ValueError("comprimento e tempo de subida devem ser > 0")
    ze, zo = m["z_even"], m["z_odd"]
    ve = _C_MIL_PER_NS / sqrt(m["er_even"])  # mil/ns
    vo = _C_MIL_PER_NS / sqrt(m["er_odd"])
    l_p, l_m = ze / ve, zo / vo  # L+Lm, L-Lm (ohm·ns/mil = nH/mil)
    c_m, c_p = 1 / (ze * ve), 1 / (zo * vo)  # C-Cm, C+Cm (ns/(ohm·mil) = nF/mil)
    l_self, l_mut = (l_p + l_m) / 2, (l_p - l_m) / 2
    c_self, c_mut = (c_p + c_m) / 2, (c_p - c_m) / 2
    kl, kc = l_mut / l_self, c_mut / c_self
    v = 1 / sqrt(l_self * c_self)  # velocidade "de uma linha" (média dos modos)
    td = length_mil / v
    lsat = risetime_ns * v / 2
    kb = (kl + kc) / 4
    kf = (kc - kl) / 2
    z0 = sqrt(l_self / c_self)
    rs = z0 if r_source is None else r_source
    rl = z0 if r_load is None else r_load
    if rs < 0 or rl < 0:
        raise ValueError("impedâncias de driver e receptor devem ser >= 0")
    vs = voltage_v * (rs + z0) / z0  # tensão em aberto que põe voltage_v numa linha Z0
    n = 60  # reflexões de cada modo (Zpar e Zímpar ≠ Z0: mesmo "casado" há ricochete)
    tde, tdo = length_mil / ve, length_mil / vo
    ne, fe = _mode_waves(ze, tde, vs, rs, rl, n)
    no, fo = _mode_waves(zo, tdo, vs, rs, rl, n)
    return {
        **m,
        "z0": z0,
        "z_diff": 2 * zo,
        "z_common": ze / 2,
        "l_nh_in": l_self * 1000,
        "lm_nh_in": l_mut * 1000,
        "c_pf_in": c_self * 1e6,
        "cm_pf_in": c_mut * 1e6,
        "kl": kl,
        "kc": kc,
        "kb": kb,
        "kf": kf,
        "td_ns": td,
        "lsat_mil": lsat,
        "next_est_v": kb * voltage_v * min(1.0, length_mil / lsat),
        "fext_est_v": kf * voltage_v * td / risetime_ns,
        "next_v": _peak([(d, a) for d, a in ne] + [(d, -a) for d, a in no], risetime_ns),
        "fext_v": _peak([(d, a) for d, a in fe] + [(d, -a) for d, a in fo], risetime_ns),
        "skew_ns": length_mil * abs(1 / ve - 1 / vo),
    } | (_sampled(ne, no, fe, fo, risetime_ns, 6 * max(tde, tdo) + 3 * risetime_ns) if waveforms else {})


def _sampled(ne, no, fe, fo, tr: float, t_end: float) -> dict:
    near = [(d, a) for d, a in ne] + [(d, -a) for d, a in no]
    far = [(d, a) for d, a in fe] + [(d, -a) for d, a in fo]
    times = sorted({0.0, t_end} | {d for d, _ in near + far if d <= t_end} | {d + tr for d, _ in near + far if d + tr <= t_end})

    def at(waves, t):
        return sum(a * min(max((t - d) / tr, 0.0), 1.0) for d, a in waves)

    return {"t_ns": times, "near_v": [at(near, t) for t in times], "far_v": [at(far, t) for t in times]}


# ================================================== com perdas e dispersão
# O caminho sem perdas acima é exato e instantâneo. Aqui cada modo vira uma
# linha com perdas e dependente da frequência, resolvida no domínio da
# frequência com o driver e o receptor reais, e volta ao tempo por FFT.
_MU0 = 4e-7 * pi
_C0 = 299_792_458.0
_M_PER_MIL = 25.4e-6
_RHO_CU = 1.72e-8  # ohm·m (cobre recozido, 20 °C)


def dielectric(er: float, tand: float, f_hz: float, f_ref_hz: float = 1e9) -> tuple[float, float]:
    """Dk e Df na frequência pelo modelo causal de Djordjevic-Sarkar (1 kHz–1 THz).

    Ajustado para dar exatamente (er, tand) em f_ref_hz.
    """
    w1, w2 = 2 * pi * 1e3, 2 * pi * 1e12

    def f_shape(w: float) -> complex:
        return cmath.log((w2 + 1j * w) / (w1 + 1j * w)) / log(w2 / w1)

    if tand <= 0:
        return er, 0.0
    fr = f_shape(2 * pi * f_ref_hz)
    de = -er * tand / fr.imag
    e_inf = er - de * fr.real
    e = e_inf + de * f_shape(2 * pi * f_hz)
    return e.real, -e.imag / e.real


def _kj_er_single(u: float, fn: float, er: float, ee0: float) -> float:
    p1 = 0.27488 + (0.6315 + 0.525 / (1 + 0.0157 * fn) ** 20) * u - 0.065683 * exp(-8.7513 * u)
    p2 = 0.33622 * (1 - exp(-0.03442 * er))
    p3 = 0.0363 * exp(-4.6 * u) * (1 - exp(-((fn / 38.7) ** 4.97)))
    p4 = 1 + 2.751 * (1 - exp(-((er / 15.916) ** 8)))
    p = p1 * p2 * ((0.1844 + p3 * p4) * fn) ** 1.5763
    return er - (er - ee0) / (1 + p)


def _kj_zl_single(u: float, fn: float, er: float, ee0: float, eef: float, z0: float) -> tuple[float, float]:
    """Dispersão de Z da microstrip isolada (K&J): devolve (expoente r17, Z(f))."""
    r1 = 0.03891 * er**1.4
    r2 = 0.267 * u**7
    r3 = 4.766 * exp(-3.228 * u**0.641)
    r4 = 0.016 + (0.0514 * er) ** 4.524
    r5 = (fn / 28.843) ** 12
    r6 = 22.20 * u**1.92
    r7 = 1.206 - 0.3144 * exp(-r1) * (1 - exp(-r2))
    r8 = 1 + 1.275 * (1 - exp(-0.004625 * r3 * er**1.674 * (fn / 18.365) ** 2.745))
    r9 = 5.086 * r4 * r5 / (0.3838 + 0.386 * r4) * exp(-r6) / (1 + 1.2992 * r5) * (er - 1) ** 6 / (1 + 10 * (er - 1) ** 6)
    r10 = 0.00044 * er**2.136 + 0.0184
    r11 = (fn / 19.47) ** 6 / (1 + 0.0962 * (fn / 19.47) ** 6)
    r12 = 1 / (1 + 0.00245 * u * u)
    r13 = 0.9408 * eef**r8 - 0.9603
    r14 = (0.9408 - r9) * ee0**r8 - 0.9603
    r15 = 0.707 * r10 * (fn / 12.3) ** 1.097
    r16 = 1 + 0.0503 * er * er * r11 * (1 - exp(-((u / 15) ** 6)))
    r17 = r7 * (1 - 1.1241 * r12 / r16 * exp(-0.026 * fn**1.15656 - r15))
    return r17, z0 * (r13 / r14) ** r17


def _kj_coupled_dispersion(u: float, g: float, er: float, ze: float, zo: float, ee: float, eo: float,
                           fn: float) -> tuple[float, float, float, float]:
    """Dispersão dos modos da microstrip acoplada (Kirschning & Jansen 1984). fn = f[GHz]·h[mm].

    ponytail: o Qucs escreve p1 = 0.27488 * (...); o artigo (e a linha isolada do
    próprio Qucs) usa 0.27488 + (...)·u, que é o que está aqui.
    """
    if fn <= 0:
        return ze, zo, ee, eo
    p1 = 0.27488 + (0.6315 + 0.525 / (1 + 0.0157 * fn) ** 20) * u - 0.065683 * exp(-8.7513 * u)
    p2 = 0.33622 * (1 - exp(-0.03442 * er))
    p3 = 0.0363 * exp(-4.6 * u) * (1 - exp(-((fn / 38.7) ** 4.97)))
    p4 = 1 + 2.751 * (1 - exp(-((er / 15.916) ** 8)))
    p5 = 0.334 * exp(-3.3 * (er / 15) ** 3) + 0.746
    p6 = p5 * exp(-((fn / 18) ** 0.368))
    p7 = 1 + 4.069 * p6 * g**0.479 * exp(-1.347 * g**0.595 - 0.17 * g**2.5)
    fe = p1 * p2 * ((p3 * p4 + 0.1844 * p7) * fn) ** 1.5763
    eef = er - (er - ee) / (1 + fe)

    p8 = 0.7168 * (1 + 1.076 / (1 + 0.0576 * (er - 1)))
    p9 = p8 - 0.7913 * (1 - exp(-((fn / 20) ** 1.424))) * atan(2.481 * (er / 8) ** 0.946)
    p10 = 0.242 * (er - 1) ** 0.55
    p11 = 0.6366 * (exp(-0.3401 * fn) - 1) * atan(1.263 * (u / 3) ** 1.629)
    p12 = p9 + (1 - p9) / (1 + 1.183 * u**1.376)
    p13 = 1.695 * p10 / (0.414 + 1.605 * p10)
    p14 = 0.8928 + 0.1072 * (1 - exp(-0.42 * (fn / 20) ** 3.215))
    p15 = abs(1 - 0.8928 * (1 + p11) * exp(-p13 * g**1.092) * p12 / p14)
    fo = p1 * p2 * ((p3 * p4 + 0.1844) * fn * p15) ** 1.5763
    eof = er - (er - eo) / (1 + fo)

    q11 = 0.893 * (1 - 0.3 / (1 + 0.7 * (er - 1)))
    x = (fn / 20) ** 4.91
    q12 = 2.121 * x / (1 + q11 * x) * exp(-2.87 * g) * g**0.902
    q13 = 1 + 0.038 * (er / 8) ** 5.1
    x = (er / 15) ** 4
    q14 = 1 + 1.203 * x / (1 + x)
    q15 = 1.887 * exp(-1.5 * g**0.84) * g**q14 / (
        1 + 0.41 * (fn / 15) ** 3 * u ** (2 / q13) / (0.125 + u ** (1.626 / q13)))
    q16 = q15 * (1 + 9 / (1 + 0.403 * (er - 1) ** 2))
    q17 = 0.394 * (1 - exp(-1.47 * (u / 7) ** 0.672)) * (1 - exp(-4.25 * (fn / 20) ** 1.87))
    q18 = 0.61 * (1 - exp(-2.31 * (u / 8) ** 1.593)) / (1 + 6.544 * g**4.17)
    q19 = 0.21 * g**4 / (1 + 0.18 * g**4.9) / (1 + 0.1 * u * u) / (1 + (fn / 24) ** 3)
    q20 = q19 * (0.09 + 1 / (1 + 0.1 * (er - 1) ** 2.7))
    x = u**2.5
    q21 = abs(1 - 42.54 * g**0.133 * exp(-0.812 * g) * x / (1 + 0.033 * x))
    e_single = _kj_er_single(u, fn, er, ee)
    q0, _ = _kj_zl_single(u, fn, er, ee, e_single, ze)
    re_ = (fn / 28.843) ** 12
    qe = 0.016 + (0.0514 * er * q21) ** 4.524
    pe = 4.766 * exp(-3.228 * u**0.641)
    x = (er - 1) ** 6
    de = 5.086 * qe * re_ / (0.3838 + 0.386 * qe) * exp(-22.2 * u**1.92) / (1 + 1.2992 * re_) * x / (1 + 10 * x)
    ce = 1 + 1.275 * (1 - exp(-0.004625 * pe * er**1.674 * (fn / 18.365) ** 2.745)) - q12 + q16 - q17 + q18 + q20
    zef = ze * ((0.9408 * e_single**ce - 0.9603) / ((0.9408 - de) * ee**ce - 0.9603)) ** q0

    e_single = _kj_er_single(u, fn, er, eo)
    _, zl_f = _kj_zl_single(u, fn, er, eo, e_single, zo)
    q29 = 15.16 / (1 + 0.196 * (er - 1) ** 2)
    x = (er - 1) ** 2
    q25 = 0.3 * fn * fn / (10 + fn * fn) * (1 + 2.333 * x / (5 + x))
    x = ((er - 1) / 13) ** 12
    q26 = 30 - 22.2 * x / (1 + 3 * x) - q29
    x = (er - 1) ** 1.5
    q27 = 0.4 * g**0.84 * (1 + 2.5 * x / (5 + x))
    x = (er - 1) ** 3
    q28 = 0.149 * x / (94.5 + 0.038 * x)
    q22 = 0.925 * (fn / q26) ** 1.536 / (1 + 0.3 * (fn / 30) ** 1.536)
    q23 = 1 + 0.005 * fn * q27 / (1 + 0.812 * (fn / 15) ** 1.9) / (1 + 0.025 * u * u)
    x = u**0.894
    q24 = 2.506 * q28 * x / (3.575 + x) * ((1 + 1.3 * u) * fn / 99.25) ** 4.29
    zof = zl_f + (zo * (eof / eo) ** q22 - zl_f * q23) / (1 + q24 + (0.46 * g) ** 2.2 * q25)
    return zef, zof, eef, eof


def _modes(kind: str, w: float, s: float, h: float, t: float, er: float, f_hz: float, dispersion: bool):
    if kind == "microstrip":
        m = coupled_microstrip(w, s, h, t, er)
        z = (m["z_even"], m["z_odd"], m["er_even"], m["er_odd"])
        if dispersion:
            z = _kj_coupled_dispersion(w / h, s / h, er, *z, f_hz * 1e-9 * h * 0.0254)
        return z
    m = coupled_stripline(w, s, h, t, er)
    return m["z_even"], m["z_odd"], m["er_even"], m["er_odd"]


def _wheeler_dz_dn(kind: str, w: float, s: float, h: float, t: float) -> tuple[float, float]:
    """dZ/dn (ohm por metro de recuo) dos modos no ar: regra de Wheeler.

    Recuar n em todas as superfícies de metal: trilha W-2n e T-2n, gap S+2n,
    distância ao(s) plano(s) +2n (trilha e plano recuam).
    """
    f = coupled_microstrip if kind == "microstrip" else coupled_stripline
    n = 1e-3 * min(w, s, max(t, 0.05))
    a = f(w, s, h, t, 1.0)
    b = f(w - 2 * n, s + 2 * n, h + 2 * n, max(t - 2 * n, 0.0), 1.0)
    k = 1 / (n * _M_PER_MIL)
    return (b["z_even"] - a["z_even"]) * k, (b["z_odd"] - a["z_odd"]) * k


def _fft_inverse(x: list[complex]) -> list[complex]:
    """IDFT sem o 1/N (radix-2, len potência de 2)."""
    n = len(x)
    a = list(x)
    j = 0
    for i in range(1, n):  # bit reversal
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j |= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    size = 2
    while size <= n:
        wn = cmath.exp(2j * pi / size)
        half = size // 2
        tw = [wn**k for k in range(half)]
        for start in range(0, n, size):
            for k in range(half):
                u_, v_ = a[start + k], a[start + k + half] * tw[k]
                a[start + k], a[start + k + half] = u_ + v_, u_ - v_
        size *= 2
    return a


def _modal_lines(kind, w, s, h, t, er, length_mil, tand, f_ref_ghz, rho_ohm_m, roughness_um, dispersion,
                 f_lo, f_hi):
    """Matriz ABCD de cada modo (0 = par, 1 = ímpar) por frequência, de f_lo a f_hi.

    Os parâmetros (L, C, R_ac, tanδ·q) são calculados numa grade log de 200
    pontos e interpolados: variam devagar e isso deixa a FFT rápida.
    """
    if rho_ohm_m > 0 and t <= 0:
        raise ValueError("espessura do cobre deve ser > 0 para calcular perdas no cobre")
    ell = length_mil * _M_PER_MIL
    dz = _wheeler_dz_dn(kind, w, s, h, t) if rho_ohm_m > 0 else (0.0, 0.0)
    r_dc = rho_ohm_m / (w * t * _M_PER_MIL**2) if rho_ohm_m > 0 else 0.0
    grid = [f_lo * (f_hi / f_lo) ** (i / 199) for i in range(200)]
    table = []
    for f in grid:
        er_f, tand_f = dielectric(er, tand, f, f_ref_ghz * 1e9)
        ze, zo, ee, eo = _modes(kind, w, s, h, t, er_f, f, dispersion)
        rs_f = sqrt(pi * f * _MU0 * rho_ohm_m)  # resistência de superfície
        if roughness_um > 0 and rho_ohm_m > 0:  # rugosidade (Hammerstad)
            rs_f *= 1 + 2 / pi * atan(1.4 * (roughness_um * 1e-6 / (rho_ohm_m / rs_f)) ** 2)
        row = []
        for zm, em, dzm in ((ze, ee, dz[0]), (zo, eo, dz[1])):
            q = 1.0 if kind == "stripline" else (er_f / em * (em - 1) / (er_f - 1) if er_f > 1 else 0.0)
            row.append((zm * sqrt(em) / _C0, sqrt(em) / (_C0 * zm), rs_f / _ETA0 * dzm, tand_f * q))
        table.append(row)
    span = log(grid[-1] / grid[0])

    def abcd(f: float, mode: int):
        if f <= 0:
            return 1.0, r_dc * ell, 0.0, 1.0
        lf = min(max(log(f / grid[0]) / span * 199, 0.0), 199.0)
        i = min(int(lf), 198)
        a = lf - i
        l_m, c_m, r_ac, tq = (x + (y - x) * a for x, y in zip(table[i][mode], table[i + 1][mode]))
        w_ = 2 * pi * f
        # impedância interna do cobre: R_dc em baixa f, (1+j)·R_ac no pelicular
        z_int = r_dc * cmath.sqrt(1 + 2j * (r_ac / r_dc) ** 2) if r_dc > 0 else r_ac * (1 + 1j)
        zs = 1j * w_ * l_m + z_int
        ys = 1j * w_ * c_m * (1 - 1j * tq)
        g = cmath.sqrt(zs * ys)
        zc = cmath.sqrt(zs / ys)
        ch, sh = cmath.cosh(g * ell), cmath.sinh(g * ell)
        return ch, zc * sh, sh / zc, ch

    return abcd


def _ends(abcd, rs: float, gl: float):
    """Tensões (ponta próxima, distante) de uma linha com fonte de 1 V, rs e carga 1/gl."""
    a, b, c, d = abcd
    v2 = 1 / (a + b * gl + rs * (c + d * gl))
    return v2 * (a + b * gl), v2


def coupled_sparams(kind: str, w: float, s: float, h: float, t: float, er: float, length_mil: float,
                    freqs_ghz: list[float], z_ref: float = 50.0, *, tand: float = 0.02, f_ref_ghz: float = 1.0,
                    rho_ohm_m: float = _RHO_CU, roughness_um: float = 0.0, dispersion: bool = True) -> list[dict]:
    """Parâmetros S do par com 4 portas de z_ref: s21 (passagem), s41 (NEXT), s31 (FEXT), s11.

    Portas: 1 → 2 agressora; 4 = ponta próxima da vítima, 3 = distante (como no Qucs).
    """
    fs = [f * 1e9 for f in freqs_ghz]
    abcd = _modal_lines(kind, w, s, h, t, er, length_mil, tand, f_ref_ghz, rho_ohm_m, roughness_um, dispersion,
                        min(fs), max(fs) * 1.0001)
    out = []
    for f in fs:
        ne, fe = _ends(abcd(f, 0), z_ref, 1 / z_ref)
        no, fo = _ends(abcd(f, 1), z_ref, 1 / z_ref)
        out.append({"f_ghz": f * 1e-9, "s11": ne + no - 1, "s21": fe + fo, "s31": fe - fo, "s41": ne - no})
    return out


def _rise_10_90(v: list[float], dt: float) -> float:
    """Tempo de 10 % a 90 % do valor final (o último ponto da janela)."""
    final = v[-1]
    t10 = next(i for i, x in enumerate(v) if x >= 0.1 * final)
    t90 = next(i for i, x in enumerate(v) if x >= 0.9 * final)
    return (t90 - t10) * dt


def _step_response(abcd, rs: float, gl: float, vs: float, tr: float, n: int, df: float, f_max: float):
    """Tensões no tempo (vítima perto, vítima longe, agressora longe) para rampa 0→vs em tr.

    Resposta à derivada da rampa (pulso vs/tr durante tr) por IFFT e integração.
    """
    spec = [[0j] * n for _ in range(3)]
    taper_start = 0.15 * f_max
    for k in range(n // 2 + 1):
        f = k * df
        if f > f_max:
            break
        x = pi * f * tr
        sinc = 1.0 if x == 0 else sin(x) / x
        win = 1.0 if f <= taper_start else 0.5 * (1 + cos(pi * (f - taper_start) / (f_max - taper_start)))
        xs = vs / 2 * sinc * cmath.exp(-1j * x) * win * df  # fonte de cada modo = vs/2
        ne, fe = _ends(abcd(f, 0), rs, gl)
        no, fo = _ends(abcd(f, 1), rs, gl)
        for arr, hv in zip(spec, (ne - no, fe - fo, fe + fo)):
            arr[k] = hv * xs
            if 0 < k < n // 2:
                arr[n - k] = arr[k].conjugate()
    dt = 1 / (df * n)

    def integrate(sp):
        out, acc = [], 0.0
        for v in _fft_inverse(sp):
            acc += v.real * dt
            out.append(acc)
        return out

    near, far, aggr = (integrate(sp) for sp in spec)
    return near, far, aggr, dt


def crosstalk_lossy(
    kind: str,
    w: float,
    s: float,
    h: float,
    t: float = 1.4,
    er: float = 4.6,
    length_mil: float = 1000.0,
    risetime_ns: float = 1.0,
    voltage_v: float = 1.0,
    r_source: float | None = None,
    r_load: float | None = None,
    *,
    tand: float = 0.02,
    f_ref_ghz: float = 1.0,
    rho_ohm_m: float = _RHO_CU,
    roughness_um: float = 0.0,
    dispersion: bool = True,
    waveforms: bool = False,
) -> dict:
    """Crosstalk com perdas no cobre e no dielétrico e dispersão em frequência.

    Mesmos argumentos de crosstalk() (er e tand valem em f_ref_ghz; o Dk(f)/Df(f)
    segue Djordjevic-Sarkar). Cobre: DC → efeito pelicular (regra de Wheeler por
    modo, com indutância interna) × rugosidade de Hammerstad (rms em µm).
    Dielétrico: G = ω·C·tanδ·q (q = fração do campo no dielétrico).
    Devolve next_v, fext_v (picos), far_risetime_ns (10–90 % do sinal que chega
    na ponta distante da agressora) e, com waveforms=True, t_ns/near_v/far_v.
    """
    if kind not in ("microstrip", "stripline"):
        raise ValueError("kind deve ser 'microstrip' ou 'stripline'")
    if length_mil <= 0 or risetime_ns <= 0:
        raise ValueError("comprimento e tempo de subida devem ser > 0")
    lossless = crosstalk(kind, w, s, h, t, er, length_mil, risetime_ns, voltage_v, r_source, r_load)
    z0 = lossless["z0"]
    rs = z0 if r_source is None else r_source
    rl = z0 if r_load is None else r_load
    gl = 0.0 if rl >= 1e9 else 1 / rl
    vs = voltage_v * (rs + z0) / z0
    tr = risetime_ns * 1e-9

    # janela (cobre as reflexões) e banda (ponytail: 20/tr com afunilamento
    # desde 3/tr: erro < 1,5 % contra a solução exata sem perdas)
    td = length_mil / _C_MIL_PER_NS * sqrt(er) * 1e-9
    t_win = max(64 * td, 24 * tr, 2e-9)
    f_max = 20 / tr
    if 2 * f_max * t_win > 2**18:  # ~1 s em Python puro; além disso trava a interface
        raise ValueError("trecho longo demais para esse tempo de subida no cálculo com perdas "
                         "(encurte, use subida mais lenta ou calcule sem perdas)")
    n = 1
    while n < 2 * f_max * t_win:
        n *= 2
    df = 1 / t_win
    abcd = _modal_lines(kind, w, s, h, t, er, length_mil, tand, f_ref_ghz, rho_ohm_m, roughness_um, dispersion,
                        df, f_max)

    near, far, aggr, dt = _step_response(abcd, rs, gl, vs, tr, n, df, f_max)
    stop = int(min(n, (40 * td + 6 * tr) / dt))  # ignora a cauda (enrolamento da FFT)
    out = {
        **{k: lossless[k] for k in ("z0", "z_diff", "kb", "kf", "lsat_mil", "td_ns")},
        "next_v": max(near[:stop], key=abs),
        "fext_v": max(far[:stop], key=abs),
        "far_risetime_ns": _rise_10_90(aggr[:stop], dt) * 1e9,
        "lossless_next_v": lossless["next_v"],
        "lossless_fext_v": lossless["fext_v"],
        "fft_points": n,
    }
    if waveforms:
        out.update(t_ns=[i * dt * 1e9 for i in range(stop)], near_v=near[:stop], far_v=far[:stop])
    return out
