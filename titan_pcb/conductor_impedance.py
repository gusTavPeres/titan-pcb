"""Conductor Impedance — os 6 tipos de "Passive Circuits".

- Microstrip: Hammerstad & Jensen
  - Zo(0) = Z01(ur) / sqrt(Ee(ur))      (H&J com correção de espessura)
  - Zo(f) = Zo(0) * sqrt(Eeff0/Eeff(f)) * (Eeff(f)-1)/(Eeff0-1)
  - Tpd   = sqrt(Eeff(f)) / 11.8 in/ns  (o Saturn usa c = 11.8 in/ns)
- Coplanar Wave: CPW com plano de terra (integrais elípticas via AGM)
- Lo = Zo*Tpd, Co = Tpd/Zo

Só a coplanar tem os números do Saturn; nas outras ele erra, e desde a 1.7 o Titan
não copia. Erros medidos contra um solucionador de campo 2D (tests/test_field_solver.py),
com trilha não mais estreita que a espessura do cobre:
- Microstrip: H&J publicado, -1 a 0 % (o Saturn fixa um termo e mostra 1 a 3 % a mais)
- Stripline: Wheeler 1978, 0,5 % (IPC-2141: até -148 %, impedância negativa)
- Stripline Asym e Dual Stripline: interpolação entre a simétrica do plano mais
  próximo e a do outro plano no infinito, dentro de 3 % (Saturn: -31 a +38 %)
- Microstrip Embed: Bahl & Stuchly, -5 a 0 % (IPC-2141: até -77 %)

Todos os tipos internos usam só o cobre base (o plating não entra); o
microstrip usa base + plating. Entradas em mils.
"""

from __future__ import annotations

from math import exp, sqrt, tanh

from .constants import PI
from .crosstalk import _hj_z_air, _stripline_wheeler
from .er_effective import calc_er_effective

_C_IN_PER_NS = 11.8
_TPD_STRIP = 1.017 / 12.0 * 1000.0  # ps/in por sqrt(Er) (IPC: 1.017 ns/ft)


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
    z0 = _hj_z_air(r.u_effective) / sqrt(r.er_static)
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


def _check(**dims: float) -> None:
    bad = [k for k, x in dims.items() if x <= 0]
    if bad:
        raise ValueError("as dimensões devem ser maiores que 0")


def microstrip_air(w: float, h: float, t: float) -> float:
    """Microstrip sem dielétrico (ohm), com a correção de espessura de H&J."""
    return _hj_z_air(calc_er_effective(w, h, 1.0, 0.0, copper_mil=t).u_effective)


def cover_er(e_bare: float, er: float, h: float, cover: float) -> float:
    """Er efetivo de uma microstrip com `cover` de dielétrico por cima (Bahl & Stuchly)."""
    k = exp(-2.0 * max(cover, 0.0) / h)
    return e_bare * k + er * (1.0 - k)


def embedded_microstrip_impedance(
    w_mil: float, h1_mil: float, h2_mil: float, er: float = 4.6, copper_mil: float = 0.7
) -> dict[str, float]:
    """Microstrip embutida. H1 = dielétrico total sobre o plano, H2 = altura do condutor.

    Retorna er_effective, zo_ohm, lo_nh_in, co_pf_in, tpd_ps_in e warning
    (H2 + cobre >= H1: o condutor não está coberto).
    """
    _check(w=w_mil, h1=h1_mil, h2=h2_mil)
    bare = calc_er_effective(w_mil, h2_mil, er, 0.0, copper_mil=copper_mil).er_static
    e = cover_er(bare, er, h2_mil, h1_mil - h2_mil)
    zo = microstrip_air(w_mil, h2_mil, copper_mil) / sqrt(e)
    return {"er_effective": e, **_line(zo, _TPD_STRIP * sqrt(e)), "warning": h2_mil + copper_mil >= h1_mil}


def far_plane_weight(near: float, far: float) -> float:
    """Quanto do caso simétrico sobra com o segundo plano mais longe (1 = simétrica, 0 = sem ele).

    O expoente foi ajustado em 40 geometrias do solucionador (W/H 0,3 a 8, H2/H1 1 a 12).
    """
    return (near / far) ** 1.3


def _strip(w: float, h1: float, h2: float, er: float, t: float) -> float:
    """Stripline entre planos a h1 e h2 do condutor: interpola 1/Z."""
    near, far = min(h1, h2), max(h1, h2)
    sym = 1.0 / _stripline_wheeler(w, 2.0 * near + t, t, er)
    alone = sqrt(er) / microstrip_air(w, near, t)
    return 1.0 / (alone + (sym - alone) * far_plane_weight(near, far))


def stripline_impedance(
    w_mil: float, h_mil: float, er: float = 4.6, copper_mil: float = 0.7
) -> dict[str, float]:
    """Stripline simétrica (Wheeler 1978); H = distância do condutor a cada plano."""
    _check(w=w_mil, h=h_mil)
    return _line(_strip(w_mil, h_mil, h_mil, er, copper_mil), _TPD_STRIP * sqrt(er))


def dual_stripline_impedance(
    w_mil: float, h_mil: float, c_mil: float, er: float = 4.6, copper_mil: float = 0.7
) -> dict[str, float]:
    """Dual stripline: H = condutor ao plano, C = entre as duas camadas de sinal.

    Cada camada é uma stripline com o outro plano a H + C + cobre (a trilha da
    outra camada não entra na conta).
    """
    _check(w=w_mil, h=h_mil, c=c_mil)
    return _line(_strip(w_mil, h_mil, h_mil + c_mil + copper_mil, er, copper_mil), _TPD_STRIP * sqrt(er))


def asymmetric_stripline_impedance(
    w_mil: float, h1_mil: float, h2_mil: float, er: float = 4.6, copper_mil: float = 0.7
) -> dict[str, float]:
    """Stripline assimétrica; H1/H2 = distância do condutor a cada plano.

    As opções "IPC-2141" e "Wadell" do Saturn saíram: usam 60 no lugar de 30 e
    dividem por √Er duas vezes, erros que só se cancelam perto de Er 4.
    """
    _check(w=w_mil, h1=h1_mil, h2=h2_mil)
    return _line(_strip(w_mil, h1_mil, h2_mil, er, copper_mil), _TPD_STRIP * sqrt(er))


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
