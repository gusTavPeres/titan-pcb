"""Constantes físicas e opções de stackup usadas pelas calculadoras.

Os valores seguem as mesmas convenções do Saturn PCB Toolkit sempre que
verificados contra o software original. Em particular:
- pi = 3.14159 (constante usada pelo Saturn em várias fórmulas)
- 1 oz de cobre = 1.4 mil (0.03556 mm)
- velocidade da luz = 299792458 m/s
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

PI = 3.14159
SPEED_OF_LIGHT = 299_792_458.0  # m/s

# 1 onça de cobre -> espessura em mils
COPPER_OZ_TO_MIL = 1.4

# Pesos de cobre disponíveis no Saturn (em onças)
BASE_COPPER_OZ = (0.25, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0)
PLATING_OZ = (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0)

MIL_TO_MM = 0.0254
MM_TO_MIL = 1.0 / 0.0254
MIL_TO_IN = 0.001
IN_TO_MIL = 1000.0
IN_TO_MM = 25.4

EtchFactor = Literal["1:1", "2:1", "none"]


def oz_to_mil(oz: float) -> float:
    """Converte peso de cobre em onças para espessura em mils."""
    return oz * COPPER_OZ_TO_MIL


def copper_thickness_mil(
    base_oz: float = 0.5,
    plating_oz: float = 1.0,
) -> float:
    """Espessura total de cobre (base + plating) em mils."""
    return oz_to_mil(base_oz) + oz_to_mil(plating_oz)


def effective_width_mil(width_mil: float, thickness_mil: float, etch: EtchFactor = "2:1") -> float:
    """Largura média efetiva considerando o fator de etch (seção trapezoidal).

    - 1:1 -> topo = base - 2T, largura média = base - T
    - 2:1 -> topo = base - T,   largura média = base - T/2
    - none -> base
    """
    if etch == "1:1":
        return width_mil - thickness_mil
    if etch == "2:1":
        return width_mil - thickness_mil / 2.0
    if etch == "none":
        return width_mil
    raise ValueError(f"Fator de etch inválido: {etch!r}")


@dataclass
class StackupOptions:
    """Opções globais equivalentes ao painel Options do Saturn."""

    base_copper_oz: float = 0.5
    plating_oz: float = 1.0
    etch_factor: EtchFactor = "2:1"
    substrate_er: float = 4.6
    substrate_tg: float = 130.0
    ambient_temp_c: float = 22.0
    temp_rise_c: float = 20.0
    material: str = "FR-4 STD"
    # Program Options > IPC Version; o padrão do Saturn é IPC-2152 com modificadores
    ipc_version: Literal["2152_mod", "2152", "2221"] = "2152_mod"
    units: Literal["imperial", "metric"] = "imperial"

    @property
    def total_copper_mil(self) -> float:
        return copper_thickness_mil(self.base_copper_oz, self.plating_oz)

    @property
    def total_copper_mm(self) -> float:
        return self.total_copper_mil * MIL_TO_MM
