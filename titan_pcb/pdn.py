"""PDN Calculator (Power Delivery Network)."""

from __future__ import annotations

from .constants import PI


def target_impedance(
    voltage_rail: float,
    max_current: float,
    transient_percent: float = 50.0,
    max_ac_ripple_percent: float = 5.0,
) -> float:
    """Z_target = (Vrail * ripple%) / (Imax * transient%)."""
    return (voltage_rail * max_ac_ripple_percent / 100.0) / (
        max_current * transient_percent / 100.0
    )


def plane_capacitance_pf(
    area_sq_in: float,
    distance_mil: float,
    er: float = 4.6,
) -> float:
    """Capacitância entre planos paralelos: C[pF] = 225 * Er * A[in²] / d[mil].

    O Saturn usa o coeficiente arredondado 225 (o valor SI exato dá ~224.90).
    """
    if distance_mil <= 0 or area_sq_in <= 0:
        raise ValueError("a área e a distância devem ser maiores que 0")
    return 225.0 * er * area_sq_in / distance_mil


def plane_reactance_ohm(capacitance_pf: float, freq_hz: float) -> float:
    if freq_hz == 0:
        return float("inf")
    return 1.0 / (2.0 * PI * freq_hz * capacitance_pf * 1e-12)
