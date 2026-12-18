"""Bandwidth & Max Conductor Length.

Fórmulas verificadas contra o Saturn PCB Toolkit:
- Bandwidth do pulso: 0.35 / tr  (tr em s -> Hz)
- Velocidade de propagação exibida: c / sqrt(Er)
- IPC-2251 (circuito passivo):
  - microstrip: v_pc = c / sqrt(0.457*Er + 0.67)
  - stripline : v_pc = c / sqrt(Er)
  - Sr = tr * v_pc ; Lmax = Sr * fator_Sr (padrão 0.25)
- Domínio da frequência:
  - f = 0.35 / tr
  - lambda_ar = c / f
  - Lmax = lambda_ar * fator_lambda (padrão 0.142857, ver LAMBDA_FACTORS)
"""

from __future__ import annotations

import math

from .constants import SPEED_OF_LIGHT

# Posições dos controles deslizantes do Saturn. O 1/7 é o decimal truncado
# 0.142857 (medido: λ/Lmax = 7.000007 em 5 frequências), não 1/7 exato.
LAMBDA_FACTORS = {"1/4": 0.25, "1/7": 0.142857, "1/10": 0.1, "1/20": 0.05}
SR_FACTORS = (0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5)


def bandwidth_hz(risetime_s: float) -> float:
    return 0.35 / risetime_s


def propagation_speed(er: float) -> float:
    """Velocidade de propagação exibida (c/sqrt(Er))."""
    return SPEED_OF_LIGHT / math.sqrt(er)


def ipc2251_max_length_m(
    risetime_s: float,
    er: float,
    *,
    sr_factor: float = 0.25,
    passive_circuit: str = "microstrip",
) -> dict[str, float]:
    pc = passive_circuit.lower()
    if pc.startswith("micro"):
        v_pc = SPEED_OF_LIGHT / math.sqrt(0.457 * er + 0.67)
    elif pc.startswith("strip"):
        v_pc = SPEED_OF_LIGHT / math.sqrt(er)
    else:
        raise ValueError("passive_circuit deve ser 'microstrip' ou 'stripline'")
    sr_m = risetime_s * v_pc
    return {
        "passive_speed_m_s": v_pc,
        "rise_distance_m": sr_m,
        "max_length_m": sr_m * sr_factor,
    }


def frequency_domain(
    risetime_s: float,
    *,
    lambda_factor: float = LAMBDA_FACTORS["1/7"],
) -> dict[str, float]:
    return frequency_domain_hz(bandwidth_hz(risetime_s), lambda_factor=lambda_factor)


def frequency_domain_hz(
    frequency_hz: float,
    *,
    lambda_factor: float = LAMBDA_FACTORS["1/7"],
) -> dict[str, float]:
    """Input Method = Frequency: só o método do domínio da frequência (IPC-2251 some)."""
    f = frequency_hz
    lam_air = SPEED_OF_LIGHT / f
    return {
        "frequency_hz": f,
        "lambda_air_m": lam_air,
        "max_length_m": lam_air * lambda_factor,
    }
