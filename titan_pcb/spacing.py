"""Minimum Conductor Spacing — tabela IPC-2221C."""

from __future__ import annotations

import json
from pathlib import Path

from .constants import MIL_TO_MM

_DATA = Path(__file__).resolve().parent / "data" / "spacing_ipc2221c.json"
_TABLE = json.loads(_DATA.read_text(encoding="utf-8"))

VOLTAGE_RANGES = list(_TABLE)
DEVICE_TYPES = list(_TABLE[VOLTAGE_RANGES[0]])
_RANGE_TOP_V = (15, 30, 50, 100, 150, 170, 250, 300, 500)  # limite superior de cada faixa

# Acima de 500 V a IPC-2221 soma um valor por volt (mm/V). A tabela guarda o
# valor em 501 V; a reta a partir dele confere com o Saturn em 1000 e 2500 V.
# Inclinações em mil/V = (mm/V) / 0.0254, arredondadas como no Saturn.
_PER_VOLT_MIL = {
    "B1 - Bare PCB": 0.098425,  # 0.0025 mm/V
    "B2 - Bare PCB": 0.19685,  # 0.005
    "B3 - Bare PCB": 0.984252,  # 0.025
    "B4 - Bare PCB": 0.12007,  # 0.00305
    "B5 - Bare PCB": 0.12007,
    "A6 - Assembly": 0.12007,
    "A7 - Assembly": 0.12007,
    "A8 - Assembly": 0.240157,  # 0.0061
}


# O que cada classe quer dizer (os nomes do Saturn, "Bare PCB" e "Assembly", não dizem)
CLASS_MEANING = {
    "B1 - Bare PCB": "B1: condutor em camada INTERNA",
    "B2 - Bare PCB": "B2: externa, sem revestimento, até 3050 m",
    "B3 - Bare PCB": "B3: externa, sem revestimento, acima de 3050 m",
    "B4 - Bare PCB": "B4: externa, com máscara de solda",
    "B5 - Bare PCB": "B5: externa, com verniz (conformal coating)",
    "A6 - Assembly": "A6: terminais de componente, com verniz",
    "A7 - Assembly": "A7: terminais de componente, sem verniz, até 3050 m",
    "A8 - Assembly": "A8: terminais de componente, sem verniz, acima de 3050 m",
}


def range_for_voltage(voltage: float) -> str:
    """Faixa da tabela que cobre a tensão (pico, DC ou AC)."""
    if voltage < 0:
        raise ValueError("tensão deve ser >= 0")
    for name, top in zip(VOLTAGE_RANGES, _RANGE_TOP_V):
        if voltage <= top:
            return name
    return VOLTAGE_RANGES[-1]


def spacing_mil(voltage_range: str, device_type: str, custom_voltage: float | None = None) -> float:
    """Espaçamento mínimo em mils.

    Na faixa '> 500V' informe a tensão em custom_voltage (sem ela vale 501 V).
    """
    if voltage_range not in _TABLE:
        raise ValueError(f"faixa de tensão inválida: {voltage_range!r}")
    # vale o código da classe ("B2"), o nome do Saturn ou o de CLASS_MEANING
    device_type = next((d for d in DEVICE_TYPES if d[:2] == device_type[:2]), device_type)
    if device_type not in _TABLE[voltage_range]:
        raise ValueError(f"tipo de dispositivo inválido: {device_type!r}")
    val = float(_TABLE[voltage_range][device_type])
    if voltage_range == "> 500V" and custom_voltage is not None:
        if custom_voltage <= 500:
            raise ValueError("na faixa '> 500V' a tensão deve ser > 500 V")
        val += (custom_voltage - 501.0) * _PER_VOLT_MIL[device_type]
    return val


def spacing_for_voltage(voltage: float, device_type: str) -> float:
    """Espaçamento mínimo em mils a partir da tensão."""
    rng = range_for_voltage(voltage)
    return spacing_mil(rng, device_type, voltage if rng == "> 500V" else None)


def spacing_mm(voltage_range: str, device_type: str, custom_voltage: float | None = None) -> float:
    return spacing_mil(voltage_range, device_type, custom_voltage) * MIL_TO_MM
