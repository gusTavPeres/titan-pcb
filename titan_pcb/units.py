"""Conversões e formatação de unidades."""

from __future__ import annotations

from .constants import MIL_TO_MM, MM_TO_MIL, MIL_TO_IN, IN_TO_MIL, IN_TO_MM


def mil_to_mm(v: float) -> float:
    return v * MIL_TO_MM


def mm_to_mil(v: float) -> float:
    return v * MM_TO_MIL


def mil_to_in(v: float) -> float:
    return v * MIL_TO_IN


def in_to_mil(v: float) -> float:
    return v * IN_TO_MIL


def in_to_mm(v: float) -> float:
    return v * IN_TO_MM


def mm_to_in(v: float) -> float:
    return v / IN_TO_MM


def mil_to_um(v: float) -> float:
    return v * 25.4


def um_to_mil(v: float) -> float:
    return v / 25.4


def c_to_f(c: float) -> float:
    return c * 9.0 / 5.0 + 32.0


def f_to_c(f: float) -> float:
    return (f - 32.0) * 5.0 / 9.0


def format_number(value: float, decimals: int = 4) -> str:
    """Formata número no estilo do Saturn (arredondamento half-even do Python
    não é crítico; a saída usa quantidade variável de casas no original)."""
    return f"{value:.{decimals}f}"
