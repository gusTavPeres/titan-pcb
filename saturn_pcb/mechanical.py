"""Mechanical Information — bitolas AWG, tabela de brocas e parafusos."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_DATA = Path(__file__).resolve().parent / "data"
_WIRE = json.loads((_DATA / "wire_gauge.json").read_text(encoding="utf-8"))
_DRILL = json.loads((_DATA / "drill_chart.json").read_text(encoding="utf-8"))
_SCREWS_IMP = json.loads((_DATA / "screws_imperial.json").read_text(encoding="utf-8"))
_SCREWS_MET = json.loads((_DATA / "screws_metric.json").read_text(encoding="utf-8"))

WIRE_BY_AWG = {row["awg"]: row for row in _WIRE}
AWG_LIST = [row["awg"] for row in _WIRE]


def wire_gauge(awg: str, load_amps: float = 5.0, length_ft: float = 10.0) -> dict[str, Any]:
    """Dados de bitola AWG + queda de tensão (um condutor)."""
    if awg not in WIRE_BY_AWG:
        raise ValueError(f"AWG inválida: {awg!r}")
    row = WIRE_BY_AWG[awg]
    diameter_mil = row["diameter_in"] * 1000.0
    voltage_drop = load_amps * row["ohms_per_1000ft"] * length_ft / 1000.0
    return {
        **row,
        "max_amps_power_700cmil": (diameter_mil**2) / 700.0,
        "voltage_drop_v": voltage_drop,
    }


def wire_gauge_by_index(index: int) -> str:
    return AWG_LIST[index]


def drill_chart() -> list[dict[str, Any]]:
    return list(_DRILL)


def screws_imperial() -> list[dict[str, Any]]:
    return list(_SCREWS_IMP)


def screws_metric() -> list[dict[str, Any]]:
    return list(_SCREWS_MET)
