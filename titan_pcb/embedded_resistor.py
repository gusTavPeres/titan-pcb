"""Embedded Resistors (PTF) — IPC-2316 / resistência por quadrado."""

from __future__ import annotations


def embedded_resistor(
    resistance_per_square: float,
    length: float,
    width: float,
) -> dict[str, float]:
    """Resistência = R_sq * L / W; área = L * W."""
    if width == 0:
        raise ValueError("largura não pode ser zero")
    return {
        "area": length * width,
        "resistance_ohm": resistance_per_square * length / width,
    }
