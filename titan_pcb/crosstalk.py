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

from math import cosh, exp, log, pi, sqrt, tanh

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
) -> dict[str, float]:
    """NEXT e FEXT na vítima para um degrau (rampa 0–100 % em risetime_ns) na agressora.

    kind: "microstrip" (h = altura do dielétrico) ou "stripline" (h = distância
    entre os planos, trilhas centradas). voltage_v = amplitude que entra numa
    linha isolada de impedância Z0. r_source/r_load = impedância do driver e do
    receptor, iguais nas duas trilhas (None = casado em Z0; use 1e12 para aberto).
    next_v/fext_v são os picos EXATOS da linha sem perdas (modos par/ímpar com
    todas as reflexões); kb/kf e next_est_v/fext_est_v são as estimativas de
    primeira ordem para terminações casadas. Tensões em V, tempos em ns, mil.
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
    }
