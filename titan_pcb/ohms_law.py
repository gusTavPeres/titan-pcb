"""Ohm's Law — E-I-R, LED, R/C/L séries/paralelas e atenuadores PI/T."""

from __future__ import annotations

import math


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


def resistors_series_voltage(values: list[float], volts: float) -> dict:
    """R Series com tensão aplicada: corrente comum, tensão (V) e potência (W) de cada resistor."""
    total = resistors_series(values)
    amps = volts / total
    return {
        "total_ohm": total,
        "amps": amps,
        "volts_each": [amps * r for r in values],
        "watts_each": [amps * amps * r for r in values],
    }


def resistors_parallel_voltage(values: list[float], volts: float) -> dict:
    """R Parallel com tensão aplicada: corrente (A) e potência (W) de cada resistor."""
    return {
        "total_ohm": resistors_parallel(values),
        "amps": sum(volts / r for r in values),
        "amps_each": [volts / r for r in values],
        "watts_each": [volts * volts / r for r in values],
    }


def led_current(supply_v: float, led_v: float, resistance_ohm: float) -> dict[str, float]:
    """LED Bias com "Solve for LED Current": corrente (A) e potência no resistor (W)."""
    i = (supply_v - led_v) / resistance_ohm
    return {"current_a": i, "power_w": (supply_v - led_v) * i}


def _power_ratio(attenuation_db: float) -> float:
    n = 10.0 ** (attenuation_db / 10.0)
    if n <= 1.0:
        raise ValueError("atenuação deve ser > 0 dB")
    return n


def pi_attenuator(
    attenuation_db: float,
    z_in: float = 50.0,
    z_out: float = 50.0,
) -> dict[str, float]:
    """Atenuador PI resistivo: R1 em derivação na entrada, R2 na saída, R3 em série.

    Fórmulas gerais (Zin pode diferir de Zout), iguais às do Saturn. Abaixo da
    perda mínima para o casamento Zin/Zout um resistor sai negativo, e o
    Saturn mostra esse valor negativo sem aviso; aqui também.
    """
    n = _power_ratio(attenuation_db)
    r3 = (n - 1.0) / 2.0 * math.sqrt(z_in * z_out / n)
    r1 = 1.0 / ((n + 1.0) / (z_in * (n - 1.0)) - 1.0 / r3)
    r2 = 1.0 / ((n + 1.0) / (z_out * (n - 1.0)) - 1.0 / r3)
    return {"r1_ohm": r1, "r2_ohm": r2, "r3_ohm": r3, "r_shunt_ohm": r1, "r_series_ohm": r3}


def t_attenuator(
    attenuation_db: float,
    z_in: float = 50.0,
    z_out: float = 50.0,
) -> dict[str, float]:
    """Atenuador T resistivo: R1 em série na entrada, R2 em série na saída, R3 em derivação.

    Mesmas observações do PI (fórmulas gerais, valores negativos possíveis).
    """
    n = _power_ratio(attenuation_db)
    r3 = 2.0 * math.sqrt(n * z_in * z_out) / (n - 1.0)
    r1 = z_in * (n + 1.0) / (n - 1.0) - r3
    r2 = z_out * (n + 1.0) / (n - 1.0) - r3
    return {"r1_ohm": r1, "r2_ohm": r2, "r3_ohm": r3, "r_series_ohm": r1, "r_shunt_ohm": r3}
