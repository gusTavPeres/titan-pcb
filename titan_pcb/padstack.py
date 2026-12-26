"""Padstack Calculator — todos os modos do Saturn (unidades imperiais: mils).

Fórmulas medidas no Saturn PCB Toolkit V8.48:
- Thru-Hole Pad (metalizado): pad = furo + 2*anel; plano interno (alívio
  térmico) = pad + 2*isolação; diâmetro interno do alívio = pad; spoke por
  faixa de furo (tabela _SPOKE, não furo/pi).
- Thru-Hole Pad (não metalizado): camada externa = furo; sinal interno =
  furo + 2*anel; plano interno = furo + 2*anel + isolação (uma vez só).
  Saturn mostra o anel e a isolação como "N/A", mas continua usando os
  últimos valores digitados (12/12 ao abrir).
- Conductor/Pad TH: pad máx = distância - largura - 2*espaçamento
- 2 Conductors/Pad TH: pad máx = distância - 2*largura - 3*espaçamento
- Conductor/Pad BGA: largura máx = distância - land - 2*espaçamento
- 2 Conductors/Pad BGA: largura máx = (distância - land - 3*espaçamento)/2
- Corner to Corner: diagonal = hypot(a, b); broca mín = diag + 8 mil,
  broca máx = diag + 14 mil (o Saturn: +2 e +11, sem lugar para o plating)
"""

from __future__ import annotations

import json
import math
from pathlib import Path

# Tipos de furo do combo "Hole Type" (furo em mils); os pré-definidos são
# sempre não metalizados.
HOLE_TYPES: dict[str, float | None] = {
    "Custom": None,
    "Std Tooling": 125.0,
    "NP MTG #2": 106.0,
    "NP MTG #4": 136.0,
    "NP MTG #6": 156.0,
    "NP MTG #8": 185.0,
    "NP MTG #10": 209.0,
}

# (furo máximo em mils, spoke em mils); acima de 124 mils -> 25 mils.
# Limites achados por busca binária no Saturn (furo <= limite).
_SPOKE = ((14.0, 6.0), (22.0, 8.0), (45.0, 10.0), (65.0, 15.0), (124.0, 20.0))

# IPC-7351 (tabela do Saturn): diâmetro nominal da esfera -> land nominal/máx/mín, em mm.
BGA_LANDS: list[dict[str, float]] = json.loads(
    (Path(__file__).parent / "data" / "bga_lands.json").read_text(encoding="utf-8")
)
BGA_BALLS_MM = [row["ball_mm"] for row in BGA_LANDS]


def spoke_width(hole_diameter: float) -> float:
    """Largura sugerida do raio do alívio térmico (mils)."""
    for limit, width in _SPOKE:
        if hole_diameter <= limit:
            return width
    return 25.0


def thru_hole_pad(
    hole_diameter: float,
    annular_ring: float,
    isolation_width: float = 12.0,
    *,
    plated: bool = True,
    hole_type: str = "Custom",
) -> dict[str, float | None]:
    """Pad passante. Chaves em mils; as do alívio térmico são None se não metalizado."""
    preset = HOLE_TYPES[hole_type]
    if preset is not None:
        hole_diameter, plated = preset, False
    if not 1.0 <= hole_diameter <= 250.0:
        # Saturn recusa (caixa de diálogo) furos fora de 1..250 mils.
        raise ValueError("furo deve estar entre 1 e 250 mils")
    pad = hole_diameter + 2.0 * annular_ring
    if not plated:
        plane = pad + isolation_width
        return {
            "external_layer_pad": hole_diameter,
            "internal_signal_pad": pad,
            "internal_plane_pad": plane,
            "thermal_outer_diameter": None,
            "thermal_inner_diameter": None,
            "spoke_width": None,
        }
    thermal_outer = pad + 2.0 * isolation_width
    return {
        "external_layer_pad": pad,
        "internal_signal_pad": pad,
        "internal_plane_pad": thermal_outer,
        "thermal_outer_diameter": thermal_outer,
        "thermal_inner_diameter": pad,
        "spoke_width": spoke_width(hole_diameter),
    }


def bga_land(ball_diameter_mm: float) -> dict[str, float]:
    """Land de BGA (IPC-7351) para um diâmetro de esfera da lista BGA_BALLS_MM (mm)."""
    for row in BGA_LANDS:
        if abs(row["ball_mm"] - ball_diameter_mm) < 1e-9:
            return dict(row)
    raise ValueError(f"esfera de {ball_diameter_mm} mm fora da tabela do Saturn")


def _th_result(max_pad: float, hole_diameter: float, min_annular_ring: float) -> dict[str, float | bool]:
    ring = (max_pad - hole_diameter) / 2.0
    return {"max_pad_diameter": max_pad, "annular_ring": ring, "ring_ok": ring >= min_annular_ring}


def conductor_between_th_pads(
    distance: float, conductor_width: float, spacing: float, hole_diameter: float, min_annular_ring: float
) -> dict[str, float | bool]:
    """Um condutor entre dois pads passantes (mils). ring_ok=False = aviso do Saturn."""
    return _th_result(distance - conductor_width - 2.0 * spacing, hole_diameter, min_annular_ring)


def two_conductors_between_th_pads(
    distance: float, conductor_width: float, spacing: float, hole_diameter: float, min_annular_ring: float
) -> dict[str, float | bool]:
    """Dois condutores (par diferencial) entre dois pads passantes (mils)."""
    return _th_result(distance - 2.0 * conductor_width - 3.0 * spacing, hole_diameter, min_annular_ring)


def conductor_between_bga_pads(distance: float, land_diameter: float, spacing: float) -> dict[str, float]:
    """Largura máxima de um condutor entre dois lands de BGA (mils)."""
    return {"max_conductor_width": distance - land_diameter - 2.0 * spacing}


def two_conductors_between_bga_pads(distance: float, land_diameter: float, spacing: float) -> dict[str, float]:
    """Largura máxima de cada um dos dois condutores entre lands de BGA (mils)."""
    return {"max_conductor_width": (distance - land_diameter - 3.0 * spacing) / 2.0}


def corner_to_corner(side_a: float, side_b: float) -> dict[str, float]:
    """Diagonal de um pino retangular e brocas sugeridas (mils).

    Furo acabado = diagonal + 0,15 mm (6 mil) no mínimo; a broca soma 2 mil de
    plating (1 mil por parede). O Saturn soma só 2 mil à diagonal: com o plating
    o pino não entra.
    """
    if min(side_a, side_b) <= 0:
        raise ValueError("as dimensões devem ser maiores que 0")
    diag = math.hypot(side_a, side_b)
    return {"diagonal": diag, "min_drill": float(math.ceil(diag + 8.0)), "max_drill": float(round(diag + 14.0))}
