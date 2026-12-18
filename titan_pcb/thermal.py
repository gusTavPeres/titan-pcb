"""Thermal Management.

Verificado no Saturn PCB Toolkit V8.48: as duas seções usam a mesma conta,
T = ambiente + Rth * P (o ambiente vem das opções globais).
"""

from __future__ import annotations


def junction_temperature(
    thermal_resistance_c_per_w: float,
    power_w: float,
    ambient_c: float = 22.0,
) -> float:
    """Device Junction Temperature (°C)."""
    return ambient_c + thermal_resistance_c_per_w * power_w


def heat_sink_temperature(
    heatsink_resistance_c_per_w: float,
    power_w: float,
    ambient_c: float = 22.0,
) -> float:
    """Heat Sink Junction Temperature (°C): só a Rth do dissipador, sem somar a do dispositivo."""
    return junction_temperature(heatsink_resistance_c_per_w, power_w, ambient_c)
