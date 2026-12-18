"""Conversion Calculator — conversões de distância, temperatura, dB/dBm,
retangular/polar e ângulos.
"""

from __future__ import annotations

import math

from .constants import PI, MIL_TO_MM


def distance_from_mils(mils: float) -> dict[str, float]:
    return {
        "mils": mils,
        "mm": mils * MIL_TO_MM,
        "in": mils / 1000.0,
        "um": mils * 25.4,
    }


def distance_convert(value: float, unit: str) -> dict[str, float]:
    """Converte distância a partir de 'mils', 'mm', 'in' ou 'um'."""
    u = unit.lower()
    if u == "mils":
        mils = value
    elif u == "mm":
        mils = value / MIL_TO_MM
    elif u == "in":
        mils = value * 1000.0
    elif u == "um":
        mils = value / 25.4
    else:
        raise ValueError("unidade de distância inválida")
    return distance_from_mils(mils)


def c_to_f(c: float) -> float:
    return c * 9.0 / 5.0 + 32.0


def f_to_c(f: float) -> float:
    return (f - 32.0) * 5.0 / 9.0


def db_to_voltage_ratio(db: float) -> float:
    return 10.0 ** (db / 20.0)


def voltage_ratio_to_db(ratio: float) -> float:
    return 20.0 * math.log10(ratio)


def dbm_chain(dbm_in: float, gain_db: float, attenuator_db: float = 0.0) -> float:
    """dBm de saída = dBm in + ganho - atenuador (atenuador positivo)."""
    return dbm_in + gain_db - attenuator_db


def volts_out(volts_in: float, gain_db: float) -> float:
    """Volts Out do Saturn = Volts In * 10^(ganho/20).

    Medido: não depende do dBm out nem do atenuador (apesar da ajuda do
    Saturn dizer "dBm out convertido em tensão"); não há impedância envolvida.
    """
    return volts_in * db_to_voltage_ratio(gain_db)


def rectangular_to_polar(real: float, imag: float, degrees: bool = True) -> tuple[float, float]:
    """Igual ao Saturn: ângulo = atan(imag/real), sem correção de quadrante
    (-1 + j1 dá -45°, não 135°); com real = 0 dá ±90° (arctan(±inf))."""
    mag = math.hypot(real, imag)
    if real:
        ang = math.atan(imag / real)
    else:
        ang = math.copysign(math.pi / 2.0, imag) if imag else 0.0
    if degrees:
        ang = ang * 180.0 / PI
    return mag, ang


def polar_to_rectangular(mag: float, angle: float, degrees: bool = True) -> tuple[float, float]:
    if degrees:
        angle = angle * PI / 180.0
    return mag * math.cos(angle), mag * math.sin(angle)


def degrees_to_radians(deg: float) -> float:
    return deg * PI / 180.0


def radians_to_degrees(rad: float) -> float:
    return rad * 180.0 / PI
