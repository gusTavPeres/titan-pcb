"""Er Effective (permissividade efetiva) — modelo Hammerstad & Jensen.

Reproduz fielmente a calculadora "Er Effective" do Saturn PCB Toolkit,
incluindo:
- correção de espessura finita do condutor (Hammerstad & Jensen / modelo
  com espessura de metal), dependente da espessura total de cobre;
- correção de fator de preenchimento dependente de Er;
- dispersão em frequência no modelo de Kirschning & Jansen (constantes
  idênticas às usadas pelo Saturn, inclusive fn = f[GHz] * H[mm]).

Valores padrão conferem com o original: W=17 mil, H=10 mil, Er=4.6,
f=500 MHz, cobre base 0.5 oz + plating 1 oz (2.1 mil) -> 3.2802.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import cosh, exp, log, sqrt, tanh

from .constants import PI, MIL_TO_MM

# Constantes exatas usadas pelo Saturn
_C_TANH = 6.517
_FOUR_E = 10.8731272
_TWO_PI_F1 = 0.28318  # 2*pi - 6 aproximado (parcela que multiplica exp(0)=1)
_VAC_OVER_2PI = 60.0  # 376.9908 / 6.28318

# Kirschning & Jansen
_P1_A = 0.27488
_P1_B = 0.6315
_P1_C = 0.525
_P1_D = 0.0157
_P1_E = 0.065683
_P1_F = 8.7513
_P2_A = 0.33622
_P2_B = 0.03442
_P3_A = 0.0363
_P3_B = 4.6
_P3_C = 38.7
_P3_D = 4.97
_P4_A = 2.751
_P4_B = 15.916
_P4_C = 8.0
_DISP_C = 0.1844
_DISP_POW = 1.5763


def z01(u: float) -> float:
    """Impedância da microstrip no ar (H&J) na forma usada pelo Saturn.

    ponytail: H&J publicado usa f(u) = 6 + (2pi-6)*exp(-(30.666/u)**0.7528);
    o Saturn fixa f = 6.28318 (exp = 1). Mantido para casar o original
    (diferença de ~2% em Zo para W/H ~ 1.7). Trocar aqui se quiser H&J puro.
    """
    return _VAC_OVER_2PI * log((6.0 + _TWO_PI_F1) / u + sqrt(1.0 + (2.0 / u) ** 2))


@dataclass
class ErEffectiveResult:
    er_effective: float
    er_static: float
    er_static_dispersion_base: float
    u: float
    t: float
    u_thickness: float
    u_effective: float
    p1: float
    p2: float
    p3: float
    p4: float
    dispersion_y: float


def calc_er_effective_mm(
    w_mm: float,
    h_mm: float,
    er: float,
    freq_mhz: float,
    copper_mm: float,
) -> ErEffectiveResult:
    """Calcula a permissividade efetiva com entradas em mm / MHz."""
    if w_mm <= 0 or h_mm <= 0:
        raise ValueError("largura e altura devem ser > 0")
    if er < 1:
        raise ValueError("Er deve ser >= 1")
    if freq_mhz < 0 or copper_mm < 0:
        raise ValueError("frequência e espessura do cobre devem ser >= 0")
    u = w_mm / h_mm
    t = copper_mm / h_mm

    if t <= 0.0:
        u_thickness = u
    else:
        r = tanh(sqrt(_C_TANH * u))
        u_thickness = u + (t / PI) * log(1.0 + (_FOUR_E / t) * r * r)

    fac = 0.5 * (1.0 + 1.0 / cosh(sqrt(er - 1.0)))
    u_eff = u + (u_thickness - u) * fac

    # Parâmetros A e b de Hammerstad & Jensen
    a = (
        1.0
        + log((u_eff**4 + (u_eff / 52.0) ** 2) / (u_eff**4 + 0.432)) / 49.0
        + log(1.0 + (u_eff / 18.1) ** 3) / 18.7
    )
    b = 0.564 * ((er - 0.9) / (er + 3.0)) ** 0.053

    er_static = (er + 1.0) / 2.0 + (er - 1.0) / 2.0 * (1.0 + 10.0 / u_eff) ** (
        -a * b
    )

    x_base = er_static * (z01(u_thickness) / z01(u_eff)) ** 2

    # Dispersão em frequência (atenção: o Saturn usa fn = f[GHz] * H[mm])
    f_ghz = freq_mhz / 1000.0
    fn = f_ghz * h_mm

    p1 = (
        _P1_A
        + (_P1_B + _P1_C / (1.0 + _P1_D * fn) ** 20) * u
        - _P1_E * exp(-_P1_F * u)
    )
    p2 = _P2_A * (1.0 - exp(-_P2_B * er))
    p3 = _P3_A * exp(-_P3_B * u) * (1.0 - exp(-((fn / _P3_C) ** _P3_D)))
    p4 = 1.0 + _P4_A * (1.0 - exp(-((er / _P4_B) ** _P4_C)))
    y = p1 * p2 * ((_DISP_C + p3 * p4) * fn) ** _DISP_POW

    er_eff = er - (er - x_base) / (1.0 + y)
    return ErEffectiveResult(
        er_effective=er_eff,
        er_static=er_static,
        er_static_dispersion_base=x_base,
        u=u,
        t=t,
        u_thickness=u_thickness,
        u_effective=u_eff,
        p1=p1,
        p2=p2,
        p3=p3,
        p4=p4,
        dispersion_y=y,
    )


def calc_er_effective(
    w_mil: float,
    h_mil: float,
    er: float = 4.6,
    freq_mhz: float = 500.0,
    *,
    copper_mil: float = 2.1,
) -> ErEffectiveResult:
    """Interface em mils (unidades imperiais, padrão do Saturn)."""
    return calc_er_effective_mm(
        w_mil * MIL_TO_MM,
        h_mil * MIL_TO_MM,
        er,
        freq_mhz,
        copper_mil * MIL_TO_MM,
    )
