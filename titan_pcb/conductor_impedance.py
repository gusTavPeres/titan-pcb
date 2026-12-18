"""Conductor Impedance — os 6 tipos de "Passive Circuits" do Saturn.

Conferido contra o Saturn PCB Toolkit V8.48 (fórmulas lidas do executável
e confirmadas no oráculo):
- Microstrip: Hammerstad & Jensen
  - Zo(0) = Z01(ur) / sqrt(Ee(ur))      (H&J com correção de espessura)
  - Zo(f) = Zo(0) * sqrt(Eeff0/Eeff(f)) * (Eeff(f)-1)/(Eeff0-1)
  - Tpd   = sqrt(Eeff(f)) / 11.8 in/ns  (o Saturn usa c = 11.8 in/ns)
- Microstrip Embed, Stripline, Dual Stripline: IPC-2141
- Stripline Asym: três fórmulas (Default = Wadell/Cohn, IPC-2141, Wadell)
- Coplanar Wave: CPW com plano de terra (integrais elípticas via AGM)
- Lo = Zo*Tpd, Co = Tpd/Zo

Todos os tipos internos usam só o cobre base (o plating não entra); o
microstrip usa base + plating. Entradas em mils.
"""

from __future__ import annotations

from math import exp, log, sin, sqrt, tanh

from .constants import PI
from .er_effective import calc_er_effective, z01

_C_IN_PER_NS = 11.8
_TPD_STRIP = 1.017 / 12.0 * 1000.0  # ps/in por sqrt(Er) (IPC: 1.017 ns/ft)
_TPD_EMBED = 84.57  # ps/in por sqrt(Er') — constante 0.08457 ns/in do Saturn
_ETA = 376.991  # o Saturn usa 376.991 e 376.9908 em lugares diferentes


def microstrip_impedance(
    w_mil: float,
    h_mil: float,
    er: float = 4.6,
    freq_mhz: float = 500.0,
    copper_mil: float = 2.1,
) -> dict[str, float]:
    """Retorna er_eff, Zo (ohm), Lo (nH/in), Co (pF/in) e Tpd (ps/in)."""
    r = calc_er_effective(w_mil, h_mil, er, freq_mhz, copper_mil=copper_mil)
    e0, ef = r.er_static_dispersion_base, r.er_effective
    z0 = z01(r.u_effective) / sqrt(r.er_static)
    if e0 > 1.0:
        z0 *= sqrt(e0 / ef) * (ef - 1.0) / (e0 - 1.0)
    tpd_ps_in = sqrt(ef) * 1000.0 / _C_IN_PER_NS
    return {
        "er_effective": ef,
        "zo_ohm": z0,
        "lo_nh_in": z0 * tpd_ps_in * 1e-3,  # ohm*ps = 1e-12 H
        "co_pf_in": tpd_ps_in / z0,  # ps/ohm = pF
        "tpd_ps_in": tpd_ps_in,
    }


def _line(zo: float, tpd_ps_in: float) -> dict[str, float]:
    return {
        "zo_ohm": zo,
        "lo_nh_in": zo * tpd_ps_in * 1e-3,
        "co_pf_in": tpd_ps_in / zo,
        "tpd_ps_in": tpd_ps_in,
    }


def embedded_microstrip_impedance(
    w_mil: float, h1_mil: float, h2_mil: float, er: float = 4.6, copper_mil: float = 0.7
) -> dict[str, float]:
    """Microstrip embutida (IPC-2141). H1 = dielétrico total sobre o plano,
    H2 = altura do condutor. Er' = Er(1 - exp(-1.55 H1/H2)).

    Retorna er_effective, zo_ohm, lo_nh_in, co_pf_in, tpd_ps_in e warning
    (H2 + cobre >= H1: o Saturn avisa e calcula assim mesmo).
    """
    e = er * (1.0 - exp(-1.55 * h1_mil / h2_mil))
    zo = 60.0 / sqrt(e) * log(5.98 * h2_mil / (0.8 * w_mil + copper_mil))
    return {"er_effective": e, **_line(zo, _TPD_EMBED * sqrt(e)), "warning": h2_mil + copper_mil >= h1_mil}


def stripline_impedance(
    w_mil: float, h_mil: float, er: float = 4.6, copper_mil: float = 0.7
) -> dict[str, float]:
    """Stripline simétrica (IPC-2141); H = distância do condutor a cada plano."""
    zo = 60.0 / sqrt(er) * log(1.9 * (2.0 * h_mil + copper_mil) / (0.8 * w_mil + copper_mil))
    return _line(zo, _TPD_STRIP * sqrt(er))


def dual_stripline_impedance(
    w_mil: float, h_mil: float, c_mil: float, er: float = 4.6, copper_mil: float = 0.7
) -> dict[str, float]:
    """Dual stripline (IPC-2141); H = condutor ao plano, C = entre as camadas."""
    t = copper_mil
    zo = (
        80.0 / sqrt(er) * log(1.9 * (2.0 * h_mil + t) / (0.8 * w_mil + t))
        * (1.0 - h_mil / (4.0 * (h_mil + c_mil + t)))
    )
    return _line(zo, _TPD_STRIP * sqrt(er))


def _wheeler(h: float, wp: float, er: float) -> float:
    """Stripline de Wheeler na forma do Saturn (60 em vez de 30; h = (b-t)/2)."""
    x = 8.0 * h / (PI * wp)
    return _ETA / (sqrt(er) * 6.28318) * log(1.0 + x * (2.0 * x + sqrt((2.0 * x) ** 2 + 6.27)))


def _asym_default(w: float, h1: float, h2: float, er: float, t: float) -> float:
    """Stripline deslocada de Wadell/Cohn (fio fino / fita larga), como no Saturn."""
    b = h1 + h2 + t
    near = (b - abs(h1 - h2)) / 2.0  # do plano mais próximo ao centro do condutor
    x = t / w if w >= t else w / t
    if w / (h1 + h2) < 0.35:  # "Narrow calculation mode"
        d0 = w * (0.5008 + 1.0235 * x - 1.023 * x**2 + 1.1564 * x**3 - 0.4749 * x**4)
        a = PI * d0 / (2.0 * b)
        v = sin(PI * near / b) * (exp(a) + exp(-a)) / (exp(a) - exp(-a))
        return 376.9908 / (sqrt(er) * 6.28318) * log(v + sqrt(v * v - 1.0))
    # "Wide calculation mode"
    c1 = near / b - t / (2.0 * b)  # min(H1,H2)/b
    c2 = 1.0 - t / b - c1  # max(H1,H2)/b
    f = ((1.0 - x) * log(1.0 - x) - x * log(x)) * (1.0 - 2.0 * x)
    cf = (t / (2.0 * b) * f - near / b * f) / (c1 * c2) + 2.0 * log(1.0 / (c1 * c2))
    return 376.9908 / sqrt(er) / (w / (b * c1) + w / (c2 * b) + 2.0 * cf / PI)


def _asym_ipc_delta(w: float, h1: float, h2: float, er: float, t: float) -> tuple[float, float]:
    """Ramo "IPC-2141": devolve (Z(a), correção) exatamente como o Saturn.

    ponytail: reproduz os desvios do Saturn em relação a Wadell (no W' usa
    pi*t/4 onde Wadell tem t/(4pi); 60 no lugar de 30; o 0.0325*pi =
    0.102101675 é somado em vez de multiplicar; Z já com 1/sqrt(Er) e o
    resultado dividido por sqrt(Er) de novo). Bate com o Saturn, não com Wadell.
    """
    b = h1 + h2 + t
    a = (h1 + h2) / 2.0
    m = 6.0 * a / (3.0 * a + t)
    wp = w + t / PI * log(2.71828 / sqrt((PI * t / (4.0 * (1.1 * t + w))) ** m + (t / (4.0 * a + t)) ** 2))
    z1, z2 = _wheeler(h1, wp, er), _wheeler(h2, wp, er)
    zp = 2.0 * z1 * z2 / (z1 + z2)
    dz = zp**2 * abs(0.5 - (t / 2.0 + h1) / b) ** 2.2 * ((t + w) / b) ** 2.9 + 0.102101675
    return _wheeler(a, wp, er), dz


def asymmetric_stripline_impedance(
    w_mil: float,
    h1_mil: float,
    h2_mil: float,
    er: float = 4.6,
    copper_mil: float = 0.7,
    formula: str = "default",
) -> dict[str, float]:
    """Stripline assimétrica; H1/H2 = distância do condutor a cada plano.

    formula: "default" (Wadell/Cohn deslocada), "ipc2141" ou "wadell" — os
    três botões de "Formula Selection" do Saturn, com os mesmos números.
    O Saturn mostra Lo/Co calculados com o Zo da resolução ANTERIOR (e nem
    os atualiza em IPC-2141/Wadell); aqui Lo/Co usam o Zo atual.
    """
    w, er, t = w_mil, er, copper_mil
    if formula == "default":
        zo = _asym_default(w, h1_mil, h2_mil, er, t)
    elif formula in ("ipc2141", "wadell"):
        za, dz = _asym_ipc_delta(w, h1_mil, h2_mil, er, t)
        if formula == "wadell":
            # W' de Wadell, com x = t/b trocado por (t+1)/(2(b-t)) como no Saturn
            # ponytail: o Saturn reusa a correção dz da última conta "IPC-2141"
            # (valor velho, depende do histórico); aqui ela é recalculada com as
            # entradas atuais = clicar IPC-2141 e depois Wadell sem mudar nada.
            b = h1_mil + h2_mil + t
            m = 6.0 / (3.0 + 2.0 * t / (b - t))
            lw = log(((t + 1.0) / (2.0 * (b - t))) ** 2 + (0.07957753876 / (w / (t + 1.1))) ** m)
            za = _wheeler((b - t) / 2.0, w + (1.0 - 0.5 * lw) * 0.318310155 * t, er)
        zo = (za - dz) / sqrt(er)
    else:
        raise ValueError(f"fórmula inválida: {formula!r}")
    return _line(zo, _TPD_STRIP * sqrt(er))


def _ellip_k(k: float) -> float:
    """K(k) por AGM com 7 iterações, como o Saturn."""
    a, g = 1.0, sqrt(1.0 - k * k)
    for _ in range(7):
        a, g = (a + g) / 2.0, sqrt(a * g)
    return PI / (2.0 * a)


def coplanar_waveguide_impedance(
    w_mil: float, h_mil: float, g_mil: float, er: float = 4.6
) -> dict[str, float]:
    """CPW com plano de terra (Wadell). O Saturn mostra só Zo; cobre não entra."""
    k1 = w_mil / (w_mil + 2.0 * g_mil)
    k3 = tanh(PI * w_mil / (4.0 * h_mil)) / tanh(PI * (w_mil + 2.0 * g_mil) / (4.0 * h_mil))
    q1 = _ellip_k(k1) / _ellip_k(sqrt(1.0 - k1 * k1))
    q3 = _ellip_k(k3) / _ellip_k(sqrt(1.0 - k3 * k3))
    e = (1.0 + er * q3 / q1) / (1.0 + q3 / q1)
    return {"er_effective": e, "zo_ohm": 188.4954 / sqrt(e) / (q1 + q3)}
