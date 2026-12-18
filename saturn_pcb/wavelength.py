"""Wavelength Calculator."""

from __future__ import annotations

import math

from .constants import SPEED_OF_LIGHT


def wavelength(freq_hz: float, er_eff: float = 1.0, divide_factor: float = 1.0) -> float:
    """Comprimento de onda em metros: c / (f * sqrt(Er_eff)) / divide."""
    return SPEED_OF_LIGHT / (freq_hz * math.sqrt(er_eff)) / divide_factor


def wavelength_from_period(period_s: float, er_eff: float = 1.0, divide_factor: float = 1.0) -> float:
    return wavelength(1.0 / period_s, er_eff, divide_factor)


_PERIOD_UNITS = {"ns": 1e-9, "ps": 1e-12}
_FREQ_UNITS = {"GHz": 1e9, "MHz": 1e6, "KHz": 1e3, "Hz": 1.0}


def calculate(
    value: float,
    *,
    input_method: str = "Period",
    period_unit: str = "ns",
    freq_unit: str = "MHz",
    er_eff: float = 4.0,
    divide_factor: float = 1.0,
) -> dict[str, float]:
    if input_method.lower().startswith("period"):
        f_hz = 1.0 / (value * _PERIOD_UNITS[period_unit])
    else:
        f_hz = value * _FREQ_UNITS[freq_unit]
    lam_m = wavelength(f_hz, er_eff, divide_factor)
    return {
        "freq_hz": f_hz,
        "wavelength_m": lam_m,
        "wavelength_in": lam_m / 0.0254,
        "wavelength_mil": lam_m / 0.0254 * 1000.0,
    }
