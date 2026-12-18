"""Padstack Calculator — modo Thru-Hole Pad (base).

Para o modo Thru-Hole:
- diâmetro externo = furo + 2 * annular ring
- diâmetro interno (signal) = mesmo diâmetro do pad externo
- alívio térmico: diâmetro externo = pad + 2 * isolation width
- diâmetro interno do alívio = diâmetro do pad
- spoke width = furo / pi (arredondado conforme exibição do Saturn)
"""

from __future__ import annotations

from .constants import PI


def thru_hole_pad(
    hole_diameter: float,
    annular_ring: float,
    isolation_width: float = 12.0,
) -> dict[str, float]:
    outer = hole_diameter + 2.0 * annular_ring
    thermal_outer = outer + 2.0 * isolation_width
    return {
        "external_layer_pad": outer,
        "internal_signal_pad": outer,
        "thermal_outer_diameter": thermal_outer,
        "thermal_inner_diameter": outer,
        "spoke_width": hole_diameter / PI,
    }
