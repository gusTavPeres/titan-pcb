"""Conductor Properties — corrente x elevação de temperatura de uma trilha.

Reproduz o Saturn PCB Toolkit V8.48 nos três métodos de Program Options >
IPC Version (verificado contra o Saturn; tabelas e constantes lidas do
próprio executável):

- Base de todos: I = k * dT^0.44 * A^0.725 (A em sq mils, dT em °C).
  'ipc2221': k = 0.048 externa / 0.024 interna.
  'ipc2152' (sem modificadores): k = 0.024 sempre (gráfico interno da 2152).
  'ipc2152_mod': k = 0.024 vezes os modificadores de área, espessura da
  placa, plano e material; com N paralelos usa a seção total N*A e divide
  a corrente por N.
- Camada interna não recebe plating (espessura = só o cobre base).
- Resistência: rho = 1.724e-8 ohm*m a 20 °C vezes (1 + 0.00393*(T-20)), com
  T = ambiente + elevação. O Saturn corrige a temperatura duas vezes (uma
  tabela em degraus e a reta) e mostra 16 % a mais a 42 °C, 24 % a 85 °C e 16 %
  a menos a -20 °C; até a 1.6 o Titan repetia isso.
- Condutores em paralelo: corrente, carga e queda são SEMPRE as de cada um; a
  elevação sai da soma. O Saturn mistura (queda com a carga em cada trilha,
  temperatura com a mesma carga no total) e divide pelo modificador do plano.
- Skin depth com rho = 1.72e-8 ohm*m fixo; percentual = 2*delta/T, máx. 100.
"""

from __future__ import annotations

import math

from .constants import PI, EtchFactor, effective_width_mil, oz_to_mil

METHODS = ("ipc2152", "ipc2152_mod", "ipc2221")
MAX_LENGTH_MIL = 1_200_000.0  # limites do Saturn
MAX_TEMP_RISE_C = 200.0

RHO_CU_20 = 0.6787e-3  # ohm*mil a 20 °C (cobre recozido, 1.724e-8 ohm*m)
_ALPHA = 0.00393

# Degraus de 10 mils: (limite inferior, fator); abaixo de 10 mils vale o default
_PCB_TH = ((100, 1.3), (90, 1.2), (80, 1.1), (70, 1.0), (60, 0.95), (50, 0.85), (40, 0.75), (30, 0.67), (20, 0.58), (10, 0.48))
_PLANE_1OZ = ((100, 1.2), (90, 1.3), (80, 1.33), (70, 1.37), (60, 1.39), (50, 1.42), (40, 1.45), (30, 1.48), (20, 1.52), (10, 1.55))
_PLANE_2OZ = ((100, 1.24), (90, 1.34), (80, 1.37), (70, 1.41), (60, 1.43), (50, 1.46), (40, 1.49), (30, 1.52), (20, 1.56), (10, 1.59))

# Materiais (nomes de data/materials.json) com modificador 0.98; os demais 1.0
_MATERIAL_098 = {
    "FR-4 STD", "FR-5", "FR406", "FR408", "Getek ML200C", "Getek ML200D", "Getek ML200M",
    "Getek RG200D", "PCL-FR-226", "PCL-FR-240", "PCL-FR-370", "PCL-FR-370HR", "N4000-7 EF",
    "N4000-13", "N4000-13SI", "N4000-13 EP", "N4000-13 EPSI", "N4000-29", "Ventec VT-47",
}

_MU0 = 4e-7 * PI
_RHO_SKIN = 1.72e-8  # ohm*m
_MIL_M = 2.54e-5


def _step(x: float, table, below: float) -> float:
    return next((val for lo, val in table if x >= lo), below)


def copper_resistivity(temp_c: float) -> float:
    """rho do cobre (ohm*mil) na temperatura do condutor."""
    return RHO_CU_20 * (1.0 + _ALPHA * (temp_c - 20.0))


def area_modifier(area_sq_mil: float, temp_rise_c: float) -> float:
    """Modificador de área c * A^e, coeficientes escolhidos pela elevação dT."""
    if temp_rise_c <= 20:
        c, e = 3.0364, -0.145
    elif temp_rise_c < 60:
        c, e = 2.9143, -0.129
    elif temp_rise_c < 100:
        c, e = 2.7877, -0.114
    else:
        c, e = 2.801, -0.111
    return c * area_sq_mil**e


def modifiers(
    area_sq_mil: float,
    temp_rise_c: float,
    pcb_thickness_mil: float,
    plane: str | None,
    plane_distance_mil: float,
    material: str,
) -> tuple[float, float]:
    """Modificadores IPC-2152 do Saturn: (área * placa, plano * material).

    plane: None, '1oz' (preset "0.5oz / 1oz") ou '2oz'. Os dois grupos ficam
    separados porque o Saturn os trata diferente na temperatura com carga.
    """
    geom = area_modifier(area_sq_mil, temp_rise_c) * _step(pcb_thickness_mil, _PCB_TH, 0.4)
    env = 0.98 if material in _MATERIAL_098 else 1.0
    if plane == "1oz":
        env *= _step(plane_distance_mil, _PLANE_1OZ, 1.59)
    elif plane == "2oz":
        env *= _step(plane_distance_mil, _PLANE_2OZ, 1.63)
    elif plane is not None:
        raise ValueError(f"plano inválido: {plane!r}")
    return geom, env


def skin_depth_mil(freq_mhz: float) -> float:
    return math.sqrt(_RHO_SKIN / (PI * freq_mhz * 1e6 * _MU0)) / _MIL_M


def _k(method: str, internal: bool) -> float:
    if method not in METHODS:
        raise ValueError(f"método inválido: {method!r}")
    return 0.048 if method == "ipc2221" and not internal else 0.024


def _thickness(base_oz: float, plating_oz: float, internal: bool) -> float:
    """Espessura (mils); camada interna sem plating. Arredondada como as constantes do Saturn."""
    return round(oz_to_mil(base_oz) + (0.0 if internal else oz_to_mil(plating_oz)), 6)


def _check(length_mil: float, temp_rise_c: float) -> None:
    if not 0 < length_mil <= MAX_LENGTH_MIL:
        raise ValueError("comprimento deve estar entre 0 e 1200000 mils")
    if not 0 < temp_rise_c <= MAX_TEMP_RISE_C:
        raise ValueError("elevação de temperatura deve estar entre 0 e 200 °C")


def _electrical(current, a1, t, length_mil, temp_c, tg_c, freq_mhz) -> dict:
    """Saídas comuns: resistência de um condutor, potência, queda e skin depth."""
    r = copper_resistivity(temp_c) * length_mil / a1
    power = current * current * r
    skin = skin_depth_mil(freq_mhz) if freq_mhz > 0 else math.nan  # freq <= 0 = DC
    return {
        "copper_thickness_mil": t,
        "resistance_ohm": r,
        "power_w": power,
        "power_dbm": 10 * math.log10(power * 1000),
        "voltage_drop_v": current * r,
        "conductor_temp_c": temp_c,
        "tg_exceeded": temp_c > tg_c,
        "skin_depth_mil": skin,
        "skin_depth_pct": min(100.0, 200.0 * skin / t) if freq_mhz > 0 else math.nan,
    }


def conductor_properties(
    width_mil: float = 50.0,
    length_mil: float = 1000.0,
    *,
    method: str = "ipc2152",
    internal: bool = False,
    base_copper_oz: float = 0.5,
    plating_oz: float = 1.0,
    etch_factor: EtchFactor = "2:1",
    temp_rise_c: float = 20.0,
    ambient_c: float = 22.0,
    material_tg_c: float = 130.0,
    freq_mhz: float = 1.0,
    load_current_a: float = 5.0,
    pcb_thickness_mil: float = 62.0,
    plane: str | None = None,
    plane_distance_mil: float = 10.0,
    parallel_count: int = 1,
    material: str = "FR-4 STD",
) -> dict[str, float | bool]:
    """Resolve a corrente (Solve For = Amperage).

    pcb_thickness_mil, plane, plane_distance_mil, parallel_count e material só
    contam em method='ipc2152_mod' (no Saturn ficam desabilitados nos outros).
    Com paralelos, corrente (a de carga também), potência, queda e resistência
    são de cada condutor e a seção é a total. Unidades: mils, sq mils, A, ohm, W, V, °C.
    """
    _check(length_mil, temp_rise_c)
    if load_current_a < 0:
        raise ValueError("a corrente de carga não pode ser negativa")
    mod = method == "ipc2152_mod"
    n = max(1, int(parallel_count)) if mod else 1
    t = _thickness(base_copper_oz, plating_oz, internal)
    if width_mil <= t:  # o Saturn avisa e troca a largura por 1.5*T
        raise ValueError("largura do condutor deve ser maior que a espessura do cobre")
    a1 = t * effective_width_mil(width_mil, t, etch_factor)
    area = a1 * n
    geom, env = modifiers(area, temp_rise_c, pcb_thickness_mil, plane, plane_distance_mil, material) if mod else (1.0, 1.0)
    ka = _k(method, internal) * area**0.725 * geom
    current = ka * env * temp_rise_c**0.44 / n
    out = _electrical(current, a1, t, length_mil, ambient_c + temp_rise_c, material_tg_c, freq_mhz)
    load_rise = (n * load_current_a / (ka * env)) ** (1 / 0.44)  # a mesma equação, invertida
    out.update(
        area_sq_mil=area,
        current_a=current,
        current_density_a_per_sq_mil=current / a1,
        loaded_voltage_drop_v=load_current_a * out["resistance_ohm"],
        loaded_temp_c=ambient_c + load_rise,
        tg_exceeded=ambient_c + max(temp_rise_c, load_rise) > material_tg_c,
    )
    return out


def conductor_width(
    current_a: float = 10.0,
    length_mil: float = 1000.0,
    *,
    method: str = "ipc2152",
    internal: bool = False,
    base_copper_oz: float = 0.5,
    plating_oz: float = 1.0,
    temp_rise_c: float = 20.0,
    ambient_c: float = 22.0,
    material_tg_c: float = 130.0,
    freq_mhz: float = 1.0,
    etch_factor: EtchFactor = "2:1",
) -> dict[str, float | bool]:
    """Resolve a largura (Solve For = Conductor Width); só 'ipc2152' e 'ipc2221'.

    width_mil = seção / espessura: a largura média, como no Saturn.
    base_width_mil: a da base, que é a que se desenha no layout (o etch come o topo).
    """
    if method == "ipc2152_mod":
        raise ValueError("o Saturn não resolve largura com modificadores")
    if current_a <= 0:
        raise ValueError("corrente deve ser > 0")
    _check(length_mil, temp_rise_c)
    t = _thickness(base_copper_oz, plating_oz, internal)
    area = (current_a / (_k(method, internal) * temp_rise_c**0.44)) ** (1 / 0.725)
    out = _electrical(current_a, area, t, length_mil, ambient_c + temp_rise_c, material_tg_c, freq_mhz)
    mean = area / t
    out.update(width_mil=mean, base_width_mil=mean + (t - effective_width_mil(t, t, etch_factor)),
               area_sq_mil=area, current_a=current_a)
    return out


def conductor_width_mod(
    current_a: float = 10.0,
    length_mil: float = 1000.0,
    *,
    internal: bool = False,
    base_copper_oz: float = 0.5,
    plating_oz: float = 1.0,
    etch_factor: EtchFactor = "2:1",
    temp_rise_c: float = 20.0,
    ambient_c: float = 22.0,
    material_tg_c: float = 130.0,
    freq_mhz: float = 1.0,
    pcb_thickness_mil: float = 62.0,
    plane: str | None = None,
    plane_distance_mil: float = 10.0,
    parallel_count: int = 1,
    material: str = "FR-4 STD",
) -> dict[str, float | bool]:
    """Largura pela corrente com IPC-2152 COM modificadores (o Saturn não tem).

    Mesmas chaves do conductor_width. Diferenças, de propósito:
    - width_mil é a largura da BASE (a que se desenha no layout), já
      descontado o etch; o conductor_width devolve a média da seção, como o Saturn.
    - current_a é a corrente de CADA condutor quando parallel_count > 1.
    - limited=True quando até a trilha mínima (base = espessura) já leva mais
      que current_a: devolve essa trilha (current_a = o que ela leva); use o
      mínimo de fabricação.
    Resolve invertendo conductor_properties por bisseção (a corrente cresce com a
    largura; plano, placa e material não dependem dela).
    """
    if current_a <= 0:
        raise ValueError("corrente deve ser > 0")
    kw = dict(
        method="ipc2152_mod", internal=internal, base_copper_oz=base_copper_oz, plating_oz=plating_oz,
        etch_factor=etch_factor, temp_rise_c=temp_rise_c, ambient_c=ambient_c, material_tg_c=material_tg_c,
        freq_mhz=freq_mhz, pcb_thickness_mil=pcb_thickness_mil, plane=plane,
        plane_distance_mil=plane_distance_mil, parallel_count=parallel_count, material=material,
        load_current_a=0.0,  # aqui não há carga: o aviso de Tg só olha a elevação pedida
    )

    def amps(w: float) -> float:
        return conductor_properties(w, length_mil, **kw)["current_a"]

    t = _thickness(base_copper_oz, plating_oz, internal)
    lo = t * (1.0 + 1e-9)  # conductor_properties exige base > espessura
    limited = amps(lo) >= current_a
    hi = lo if limited else _bisect_width(amps, current_a, lo)
    out = conductor_properties(hi, length_mil, **kw)
    for key in ("loaded_voltage_drop_v", "loaded_temp_c", "current_density_a_per_sq_mil"):
        out.pop(key)
    out.update(width_mil=hi, limited=limited)
    return out


def _bisect_width(amps, current_a: float, lo: float) -> float:
    hi = max(2.0 * lo, 10.0)
    while amps(hi) < current_a:
        hi *= 2.0
        if hi > 1e7:
            raise ValueError("corrente grande demais para uma trilha")
    for _ in range(200):  # ponytail: bisseção simples; ~60 passos já chegam ao limite do float
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if amps(mid) < current_a else (lo, mid)
        if hi - lo <= 1e-12 * hi:
            break
    return hi
