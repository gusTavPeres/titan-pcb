"""Planar Inductors (fórmula de Mohan et al. 1999)."""

from __future__ import annotations

from .constants import MIL_TO_MM

# Coeficientes de Mohan et al. para indutores espirais planares
_SHAPE_K = {
    "square": (2.34, 2.75),
    "hexagonal": (2.33, 3.82),
    "octagonal": (2.25, 3.55),
    "circular": (2.23, 3.6),
}

# Saturn usa mu0 = 1.256e-6 (4*pi*1e-7 arredondado)
_MU0 = 1.256e-6


def planar_inductor(
    turns: int,
    width: float,
    spacing: float,
    outer_diameter: float,
    *,
    shape: str = "square",
) -> dict[str, float]:
    """Entradas e saídas na mesma unidade (mils por padrão do Saturn).

    Retorna inner_diameter, fill_factor e inductance_nh.
    """
    if shape not in _SHAPE_K:
        raise ValueError(f"forma inválida: {shape!r}")
    n = float(turns)
    if n < 1:
        raise ValueError("número de espiras deve ser >= 1")
    # n larguras e n-1 espaçamentos de cada lado
    inner = outer_diameter - 2.0 * n * width - 2.0 * (n - 1.0) * spacing
    if inner <= 0:
        raise ValueError("as espiras não cabem no diâmetro externo")
    fill = (outer_diameter - inner) / (outer_diameter + inner)
    d_avg_mil = (outer_diameter + inner) / 2.0
    d_avg_m = d_avg_mil * MIL_TO_MM * 1e-3
    k1, k2 = _SHAPE_K[shape]
    inductance = k1 * _MU0 * n * n * d_avg_m / (1.0 + k2 * fill)
    return {
        "inner_diameter": inner,
        "fill_factor": fill,
        "inductance_h": inductance,
        "inductance_nh": inductance * 1e9,
    }
