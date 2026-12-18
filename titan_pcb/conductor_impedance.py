"""Conductor Impedance (microstrip) — Hammerstad & Jensen, como o Saturn.

Conferido contra o Saturn PCB Toolkit V8.48:
- Zo(0) = Z01(ur) / sqrt(Ee(ur))      (H&J com correção de espessura)
- Zo(f) = Zo(0) * sqrt(Eeff0/Eeff(f)) * (Eeff(f)-1)/(Eeff0-1)
- Tpd   = sqrt(Eeff(f)) / 11.8 in/ns  (o Saturn usa c = 11.8 in/ns)
- Lo = Zo*Tpd, Co = Tpd/Zo
"""

from __future__ import annotations

from math import sqrt

from .er_effective import calc_er_effective, z01

_C_IN_PER_NS = 11.8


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
