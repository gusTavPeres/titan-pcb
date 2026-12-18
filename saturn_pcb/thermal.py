"""Thermal Management."""

from __future__ import annotations


def junction_temperature(
    thermal_resistance_c_per_w: float,
    power_w: float,
    ambient_c: float = 22.0,
) -> float:
    return ambient_c + thermal_resistance_c_per_w * power_w


def device_junction_temp(thermal_resistance_c_per_w: float, power_w: float, ambient_c: float = 22.0) -> float:
    return junction_temperature(thermal_resistance_c_per_w, power_w, ambient_c)
