"""XC-XL Reactance."""

from __future__ import annotations

from math import sqrt

from .constants import PI


def capacitive_reactance(freq_hz: float, capacitance_f: float) -> float:
    """Xc = 1 / (2*pi*f*C) em ohms."""
    return 1.0 / (2.0 * PI * freq_hz * capacitance_f)


def inductive_reactance(freq_hz: float, inductance_h: float) -> float:
    """Xl = 2*pi*f*L em ohms."""
    return 2.0 * PI * freq_hz * inductance_h


def resonant_frequency(capacitance_f: float, inductance_h: float) -> float:
    """f_res = 1 / (2*pi*sqrt(L*C)) em Hz."""
    return 1.0 / (2.0 * PI * sqrt(inductance_h * capacitance_f))


# Conversões de prefixos (entrada em unidades nominais)
_C_UNITS = {"uF": 1e-6, "nF": 1e-9, "pF": 1e-12}
_L_UNITS = {"mH": 1e-3, "uH": 1e-6, "nH": 1e-9}
_F_UNITS = {"GHz": 1e9, "MHz": 1e6, "KHz": 1e3, "Hz": 1.0}


def calculate(
    freq: float,
    cap: float,
    ind: float,
    *,
    freq_unit: str = "MHz",
    cap_unit: str = "uF",
    ind_unit: str = "mH",
) -> dict[str, float]:
    f = freq * _F_UNITS[freq_unit]
    c = cap * _C_UNITS[cap_unit]
    l = ind * _L_UNITS[ind_unit]
    return {
        "xc_ohm": capacitive_reactance(f, c),
        "xl_ohm": inductive_reactance(f, l),
        "fres_hz": resonant_frequency(c, l),
    }
