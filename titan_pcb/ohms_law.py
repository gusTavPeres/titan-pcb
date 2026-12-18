"""Ohm's Law — E-I-R, LED, R/C/L séries/paralelas e atenuadores PI/T."""

from __future__ import annotations

from .constants import PI


def ohm_law(*, solve_for: str = "volts", volts: float | None = None, amps: float | None = None, ohms: float | None = None) -> dict[str, float]:
    """Resolve V, I, R e potência. Informe dois dos três valores."""
    s = solve_for.lower()
    if s == "volts":
        if amps is None or ohms is None:
            raise ValueError("informe amps e ohms")
        v = amps * ohms
    elif s == "amps":
        if volts is None or ohms is None:
            raise ValueError("informe volts e ohms")
        v = volts
        amps = volts / ohms
    elif s == "ohms":
        if volts is None or amps is None:
            raise ValueError("informe volts e amps")
        v = volts
        ohms = volts / amps
    else:
        raise ValueError("solve_for deve ser volts, amps ou ohms")
    assert amps is not None and ohms is not None
    return {"volts": v, "amps": amps, "ohms": ohms, "watts": v * amps}


def led_resistor(supply_v: float, led_v: float, led_current_a: float) -> dict[str, float]:
    if led_current_a == 0:
        raise ValueError("corrente do LED não pode ser zero")
    r = (supply_v - led_v) / led_current_a
    return {"resistance_ohm": r, "power_w": (supply_v - led_v) * led_current_a}


def resistors_series(values: list[float]) -> float:
    return sum(values)


def resistors_parallel(values: list[float]) -> float:
    return 1.0 / sum(1.0 / v for v in values)


def capacitors_series(values: list[float]) -> float:
    return 1.0 / sum(1.0 / v for v in values)


def capacitors_parallel(values: list[float]) -> float:
    return sum(values)


def inductors_series(values: list[float]) -> float:
    return sum(values)


def inductors_parallel(values: list[float]) -> float:
    return 1.0 / sum(1.0 / v for v in values)


def pi_attenuator(
    attenuation_db: float,
    z_in: float = 50.0,
    z_out: float = 50.0,
) -> dict[str, float]:
    """Atenuador PI resistivo (fórmulas para Zin=Zout)."""
    if abs(z_in - z_out) > 1e-9:
        raise NotImplementedError("atenuador PI com Zin != Zout ainda não implementado")
    k = 10.0 ** (attenuation_db / 20.0)
    if k <= 1.0:
        raise ValueError("atenuação deve ser > 0 dB")
    r_shunt = z_in * (k + 1.0) / (k - 1.0)
    r_series = z_in * (k * k - 1.0) / (2.0 * k)
    return {"r_shunt_ohm": r_shunt, "r_series_ohm": r_series}


def t_attenuator(
    attenuation_db: float,
    z_in: float = 50.0,
    z_out: float = 50.0,
) -> dict[str, float]:
    """Atenuador T resistivo (fórmulas para Zin=Zout)."""
    if abs(z_in - z_out) > 1e-9:
        raise NotImplementedError("atenuador T com Zin != Zout ainda não implementado")
    k = 10.0 ** (attenuation_db / 20.0)
    if k <= 1.0:
        raise ValueError("atenuação deve ser > 0 dB")
    r_series = z_in * (k - 1.0) / (k + 1.0)
    r_shunt = 2.0 * z_in * k / (k * k - 1.0)
    return {"r_series_ohm": r_series, "r_shunt_ohm": r_shunt}
