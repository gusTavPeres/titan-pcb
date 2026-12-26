"""Via Properties e Differential Vias / Via Stub Length.

Constantes fixadas contra o Saturn PCB Toolkit V8.48 (oráculo). Unidades
imperiais: dimensões em mils.

Via Properties:
- C = 1.41*Er*h*D1/(D2-D1) pF, L = 5.08*h*(ln(4h/d)+1) nH (h, d em polegadas)
- Zo = sqrt(L/(C*0.001)); T10-90 = 2.2*C*Zlinha/2, com o Z da TRILHA (Johnson). O
  Saturn usa o Zo da própria via, que é menor, e mostra uma borda mais rápida
- seção = pi*(d+t)*t (o cobre cresce para fora do furo acabado)
- R = rho(T)*h/A, T = ambiente + elevação, com a mesma rho das trilhas (o Saturn
  aplica a correção de temperatura duas vezes: +16 % a 42 °C)
- Rth = h/(10.008 W/in·K * A) (k = 394 W/m·K)
- corrente (IPC-2152 com modificadores, padrão): I = k*M(h)*dT^0.44*A^c, com
  (k, c) por faixa de elevação e M(h) tabelado por dezena de mil de altura
  (1.0 a 70 mil, 1.3 a partir de 100 mil). "IPC-2152 sem modificadores" e
  "IPC-2221A" dão a fórmula IPC-2221 interna 0.024*dT^0.44*A^0.725, sem M(h).

Differential vias (Simonovich, "Method of Modeling Differential Vias", eq. 16/17):
- Dkavg = Er*(1+anisotropia/200) (média de Dk_xy = Er*(1+a) e Dk_z = Er)
- Zodd = 60/sqrt(Dkavg)*sqrt(acosh(S/d)*ln((H+W)/(2d))), Zdiff = 2*Zodd
- Dkeff = Dkavg*acosh(S/d)/ln((H+W)/(2d))
- stub máximo = 840/(baud[GBd]*sqrt(Dkeff)) mils
- perda por descasamento no pior caso (via com 1/4 de onda): 20*log10(2/(r+1/r)),
  r = Zdiff/Zpar. O Saturn usa 40*log10(1-|Γ|), que dá até 28 vezes mais
"""

from __future__ import annotations

import math
from typing import Literal

from .conductor_properties import copper_resistivity
from .constants import PI

LayerSet = Literal["2layer", "multi", "microvia"]
IpcVersion = Literal["2152_mod", "2152", "2221"]

# Limites do Saturn. Ele troca o valor digitado calado; aqui vira erro (0,3 num
# campo em mil costuma ser alguém pensando em mm)
HOLE_RANGE = (1.0, 250.0)
PLATING_RANGE = (0.1, 3.0)
HEIGHT_MAX = 1000.0
TEMP_RISE_MAX = 200.0

K_CU_W_PER_IN_K = 10.008

# Multiplicador de altura M(h) indexado por floor(h/10); >= 100 mil -> 1.3
_HEIGHT_MOD = (0.40, 0.48, 0.58, 0.67, 0.75, 0.85, 0.95, 1.0, 1.1, 1.2)


def _in_range(x: float, lo: float, hi: float) -> float:
    if not lo <= x <= hi:
        raise ValueError("fora da faixa: furo de 1 a 250 mil (0,025 a 6,35 mm), plating de 0,1 a 3 mil "
                         "(2,5 a 76 µm), altura até 1000 mil (25,4 mm)")
    return x


def height_modifier(height_mil: float) -> float:
    i = int(height_mil // 10)
    return _HEIGHT_MOD[i] if i < len(_HEIGHT_MOD) else 1.3


def via_current_a(
    area_sq_mil: float,
    temp_rise_c: float,
    height_mil: float,
    *,
    ipc_version: IpcVersion = "2152_mod",
    via_height_enabled: bool = True,
) -> float:
    """Corrente que eleva a via em temp_rise_c (constantes ajustadas ao Saturn)."""
    if ipc_version != "2152_mod":
        return 0.024 * temp_rise_c ** 0.44 * area_sq_mil ** 0.725
    # ponytail: (k, c) ajustados ao oráculo por faixa de dT; erro relativo < 3e-6
    if temp_rise_c <= 20:
        k, c = 0.071416132, 0.58
    elif temp_rise_c < 60:
        k, c = 0.06854434, 0.596
    elif temp_rise_c < 100:
        k, c = 0.06556671, 0.611
    else:
        k, c = 0.06587951, 0.614
    m = height_modifier(height_mil) if via_height_enabled else 1.0
    return k * m * temp_rise_c ** 0.44 * area_sq_mil ** c


def via_properties(
    hole_mil: float = 10.0,
    pad_mil: float = 20.0,
    plane_opening_mil: float = 40.0,
    height_mil: float = 62.0,
    plating_mil: float = 1.0,
    *,
    layer_set: LayerSet = "multi",
    er: float = 4.6,
    temp_rise_c: float = 20.0,
    ambient_c: float = 22.0,
    via_count: int = 10,
    ipc_version: IpcVersion = "2152_mod",
    via_height_enabled: bool = True,
    th_ar_limit: float = 10.0,
    uvia_ar_limit: float = 1.0,
    line_z_ohm: float = 50.0,
) -> dict[str, float | bool | None]:
    """Propriedades de uma via. Saídas ausentes no layer set ficam None.

    Pad e abertura do plano só são usados em "multi" (capacitância).
    """
    d = _in_range(hole_mil, *HOLE_RANGE)
    t = _in_range(plating_mil, *PLATING_RANGE)
    h = _in_range(height_mil, 0.0, HEIGHT_MAX)
    rise = temp_rise_c
    if rise > TEMP_RISE_MAX:
        raise ValueError("elevação de temperatura deve estar entre 0 e 200 °C")
    if h <= 0 or rise <= 0 or via_count < 1:
        raise ValueError("altura, elevação de temperatura e nº de vias devem ser positivos")

    area = PI * (d + t) * t
    temp = ambient_c + rise
    r = copper_resistivity(temp) * h / area
    i = via_current_a(area, rise, h, ipc_version=ipc_version, via_height_enabled=via_height_enabled)
    p = i * i * r
    rth = h * 1000.0 / (K_CU_W_PER_IN_K * area)
    ar = h / d

    h_in, d_in = h / 1000.0, d / 1000.0
    l_nh = 5.08 * h_in * (math.log(4.0 * h_in / d_in) + 1.0)
    c_pf = z = f_mhz = t_ps = None
    if layer_set == "multi":
        if pad_mil <= d:
            raise ValueError("o pad deve ser maior que o furo da via")
        if plane_opening_mil <= pad_mil:
            raise ValueError("a abertura do plano deve ser maior que o pad")
        c_pf = 1.41 * er * h_in * pad_mil / (plane_opening_mil - pad_mil)
        t_ps = 2.2 * c_pf * line_z_ohm / 2.0
        if l_nh > 0:  # a fórmula de L fica negativa para h < d/(4e); sem Zo/f aí
            z = math.sqrt(l_nh / (c_pf * 0.001))
            f_mhz = 1.0 / (2.0 * PI * math.sqrt(l_nh * 1e-9 * c_pf * 1e-12)) / 1e6
    elif layer_set == "microvia":
        l_nh = None
    elif layer_set != "2layer":
        raise ValueError(f"layer set inválido: {layer_set!r}")

    limit = uvia_ar_limit if layer_set == "microvia" else th_ar_limit
    return {
        "hole_mil": d,
        "plating_mil": t,
        "height_mil": h,
        "aspect_ratio": ar,
        "aspect_ratio_exceeded": ar > limit,
        "capacitance_pf": c_pf,
        "inductance_nh": l_nh,
        "impedance_ohm": z,
        "resonant_freq_mhz": f_mhz,
        "step_response_ps": t_ps,
        "resistance_ohm": r,
        "area_sq_mil": area,
        "current_a": i,
        "current_density_a_mil2": i / area,
        "power_w": p,
        "power_dbm": 10.0 * math.log10(p * 1000.0),
        "voltage_drop_mv": i * r * 1000.0,
        "via_temp_c": temp,
        "via_temp_f": temp * 1.8 + 32.0,
        "thermal_resistance_c_w": rth,
        "thermal_resistance_per_via_c_w": rth / via_count,
    }


def differential_via(
    drill_mil: float = 10.0,
    plane_opening_h_mil: float = 40.0,
    plane_opening_w_mil: float = 62.0,
    spacing_mil: float = 60.0,
    *,
    er: float = 4.6,
    anisotropy_pct: float = 18.0,
    baud_gbd: float = 1.0,
    pair_z_ohm: float = 100.0,
) -> dict[str, float]:
    """Vias diferenciais e comprimento máximo de stub.

    A opção "Full Plane Opening" do Saturn só muda o desenho: os resultados são
    idênticos (medido), por isso não há parâmetro para ela.
    """
    d, s = drill_mil, spacing_mil
    if s <= d:
        raise ValueError("o espaçamento deve ser maior que o furo")
    ln_ap = math.log((plane_opening_h_mil + plane_opening_w_mil) / (2.0 * d))
    if ln_ap <= 0:
        raise ValueError("a abertura do plano deve ser maior que o furo")
    dk_avg = er * (1.0 + anisotropy_pct / 200.0)
    twin = math.acosh(s / d)
    zodd = 60.0 / math.sqrt(dk_avg) * math.sqrt(twin * ln_ap)
    zdiff = 2.0 * zodd
    dk_eff = dk_avg * twin / ln_ap
    if pair_z_ohm <= 0:
        raise ValueError("a impedância do par deve ser maior que 0")
    ratio = zdiff / pair_z_ohm
    return {
        "dk_avg": dk_avg,
        "er_effective": dk_eff,
        "odd_mode_impedance_ohm": zodd,
        "differential_impedance_ohm": zdiff,
        "max_stub_length_mil": 840.0 / (baud_gbd * math.sqrt(dk_eff)),
        "insertion_loss_db": 20.0 * math.log10(2.0 / (ratio + 1.0 / ratio)),
    }
