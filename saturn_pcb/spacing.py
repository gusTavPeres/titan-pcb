"""Minimum Conductor Spacing — tabela IPC-2221C."""

from __future__ import annotations

import json
from pathlib import Path

_DATA = Path(__file__).resolve().parent / "data" / "spacing_ipc2221c.json"
_TABLE = json.loads(_DATA.read_text(encoding="utf-8"))

VOLTAGE_RANGES = [
    "0 -15V",
    "16 - 30V",
    "31 - 50V",
    "51 - 100V",
    "101 - 150V",
    "151 - 170V",
    "171 - 250V",
    "251 - 300V",
    "301 - 500V",
    "> 500V",
]

DEVICE_TYPES = [
    "B1 - Bare PCB",
    "B2 - Bare PCB",
    "B3 - Bare PCB",
    "B4 - Bare PCB",
    "B5 - Bare PCB",
    "A6 - Assembly",
    "A7 - Assembly",
    "A8 - Assembly",
]


def spacing_mil(voltage_range: str, device_type: str, custom_voltage: float | None = None) -> float:
    """Espaçamento mínimo em mils.

    Para a faixa '> 500V' o Saturn calcula a partir da tensão informada;
    usamos a proporcionalidade em relação ao valor de 501 V extraído do
    original (valores idênticos para V=501).
    """
    if voltage_range not in _TABLE:
        raise ValueError(f"faixa de tensão inválida: {voltage_range!r}")
    if device_type not in _TABLE[voltage_range]:
        raise ValueError(f"tipo de dispositivo inválido: {device_type!r}")
    val = _TABLE[voltage_range][device_type]
    if voltage_range == "> 500V" and custom_voltage is not None:
        val = val * (custom_voltage / 501.0)
    return float(val)


def spacing_mm(voltage_range: str, device_type: str, custom_voltage: float | None = None) -> float:
    return spacing_mil(voltage_range, device_type, custom_voltage) * 0.0254
