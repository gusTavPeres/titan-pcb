"""Conductor Impedance (microstrip) — Hammerstad & Jensen + modelo de espessura.

Implementação em validação contra o Saturn PCB Toolkit. As grandezas de
permissividade efetiva (estática e dispersão) reproduzem o original; os
valores de Zo/Lo/Co/Tpd estão sendo ajustados.
"""

from __future__ import annotations

from math import exp, log, sqrt

from .constants import PI, MIL_TO_MM, SPEED_OF_LIGHT, VACUUM_IMPEDANCE
from .er_effective import calc_er_effective_mm


def microstrip_impedance(
    w_mil: float,
    h_mil: float,
    er: float = 4.6,
    freq_mhz: float = 500.0,
    copper_mil: float = 2.1,
) -> dict[str, float]:
    """Retorna er_eff, Zo, Lo (nH/in), Co (pF/in) e Tpd (ps/in)."""
    w_mm = w_mil * MIL_TO_MM
    h_mm = h_mil * MIL_TO_MM
    t_mm = copper_mil * MIL_TO_MM
    res = calc_er_effective_mm(w_mm, h_mm, er, freq_mhz, t_mm)

    u = res.u
    # F1 e L(x) no estilo Hammerstad/Jensen
    # O Saturn usa F1 = 6 + 0.28318*exp(0) no caminho compartilhado.
    f1 = 6.0 + 0.28318

    def lfn(x: float) -> float:
        return 60.0 * log(f1 / x + sqrt(1.0 + (2.0 / x) ** 2))

    L = lfn(res.u_effective)
    z0 = L / sqrt(res.er_effective)
    # Aproximação: Tpd = sqrt(er_eff)/c por polegada
    tpd_ps_in = sqrt(res.er_effective) / SPEED_OF_LIGHT * 0.0254 * 1e12
    lo_nh_in = z0 * tpd_ps_in * 1e-3  # ohm*ps = 1e-12 H -> nH: *1000? ver abaixo
    # z0[ohm] * tpd[ps] -> 1e-12 H = 1e-3 nH
    lo_nh_in = z0 * tpd_ps_in * 1e-3
    co_pf_in = tpd_ps_in / z0
    return {
        "er_effective": res.er_effective,
        "zo_ohm": z0,
        "lo_nh_in": lo_nh_in,
        "co_pf_in": co_pf_in,
        "tpd_ps_in": tpd_ps_in,
    }
