"""Fusing Current (equação de Onderdonk adaptada a PCB)."""

from __future__ import annotations

import math

from .constants import PI, effective_width_mil, EtchFactor


def fusing_current(
    width_mil: float,
    time_s: float = 1.0,
    *,
    copper_thickness_mil: float = 2.1,
    ambient_c: float = 22.0,
    melting_temp_c: float = 1084.62,
    multiplier: float = 1.0,
    etch_factor: EtchFactor = "2:1",
) -> dict[str, float]:
    """Retorna área da seção (sq mils), área em circular mils e corrente.

    I = A[circular mils] * sqrt( log10(1 + (Tm-Ta)/(234+Ta)) / (33*s) ) * mult
    """
    w_eff = effective_width_mil(width_mil, copper_thickness_mil, etch_factor)
    if copper_thickness_mil <= 0 or w_eff <= 0:
        raise ValueError("a trilha some no etch: largura pequena demais para esse cobre")
    area_sq_mil = copper_thickness_mil * w_eff
    area_cmil = area_sq_mil * 4.0 / PI
    factor = math.log10(1.0 + (melting_temp_c - ambient_c) / (234.0 + ambient_c))
    current = area_cmil * math.sqrt(factor / (33.0 * time_s)) * multiplier
    return {
        "area_sq_mil": area_sq_mil,
        "area_cmil": area_cmil,
        "current_a": current,
    }
