"""Differential Pairs / XTALK e Crosstalk Calculator (Unsupported) do Saturn.

Fórmulas lidas do executável do Saturn PCB Toolkit V8.48 e conferidas no
oráculo (IPC-2141 + Wadell). Entradas em mils, Er, ns, volts.

Par diferencial (6 tipos de "Differential Layer"):
- Zodd = Zdiff/2, Zeven = Zo²/Zodd
- Kb  = (Ze - Zodd) / (Ze + Zodd + 2·Ze·Zodd/Zo)   (terminado)
- Kb' = (Ze - Zodd) / (Ze + Zodd)                  (não terminado)
- dB = 20·log10(Kb); NEXT = Kb·V·min(1, Lcoupled/Lsat)
- Lsat = (11.8 in/ns / sqrt(E)) · tr/2   (E = Er, ou Er efetivo onde houver)
"""

from __future__ import annotations

import json
from math import exp, log, log10, sqrt
from pathlib import Path

from .conductor_impedance import _asym_default

KINDS = (
    "edge_ext",  # Edge Cpld Ext: microstrip acoplada pela borda (H)
    "edge_int_sym",  # Edge Cpld Int Sym: stripline, H = plano a plano
    "edge_int_asym",  # Edge Cpld Int Asym: H1 abaixo, H2 acima do condutor
    "edge_embed",  # Edge Cpld Embed: H1 = altura do condutor, H2 = dielétrico total
    "broadside_shld",  # Broad Cpld Shld: H = plano a plano, S = separação vertical
    "broadside_nshld",  # Broad Cpld NShld: idem, sem blindagem
)
TOLERANCES_PCT = tuple(2.5 * (i + 1) for i in range(10))  # barra do Saturn; padrão 12.5
PROTOCOLS = json.loads((Path(__file__).parent / "data" / "diff_protocols.json").read_text(encoding="utf-8"))


def differential_pair(
    kind: str,
    w_mil: float,
    s_mil: float,
    h_mil: float,
    h2_mil: float | None = None,
    er: float = 4.6,
    base_mil: float = 0.7,
    plating_mil: float = 1.4,
    voltage_v: float = 1.0,
    coupled_mil: float = 100.0,
    risetime_ns: float = 1.0,
) -> dict:
    """Impedância diferencial + NEXT. Retorna dict com zo_ohm, zdiff_ohm,
    zodd_ohm, zeven_ohm, w_h, s_h, warning (fora de 0.1<W/H<3 / 0.1<S/H<3),
    er_effective, lsat_mil, kb, kb_db, next_v, kb_unterm, kb_unterm_db,
    next_unterm_v.

    Cobre: edge_ext usa base + plating; os demais (internos) só o base.
    Nos broadside o Saturn não calcula Zo (mostra Zeven/Kb com o Zo do tipo
    resolvido antes); aqui zo/zeven/kb/next saem None nesses dois tipos.
    """
    if kind not in KINDS:
        raise ValueError(f"tipo de par inválido: {kind!r}")
    if min(w_mil, s_mil, h_mil) <= 0 or (h2_mil is not None and h2_mil <= 0) or er < 1:
        raise ValueError("W, S, H e H2 devem ser > 0 e Er >= 1")
    if min(base_mil, plating_mil) < 0 or voltage_v < 0 or coupled_mil <= 0 or risetime_ns <= 0:
        raise ValueError("cobre e tensão devem ser >= 0; comprimento e tempo de subida > 0")
    w, s, h = w_mil, s_mil, h_mil
    t = base_mil + plating_mil if kind == "edge_ext" else base_mil
    e = er
    zo = None
    if kind == "edge_ext":
        r = h / w  # Hammerstad só para Lsat; Zo usa Er (caixa "usar Eeff" oculta)
        e = (er + 1) / 2 + (er - 1) / 2 * (1 + 12 * r) ** -0.5
        if r > 1:
            e += 0.04 * (1 - w / h) ** 2
        zo = 87 / sqrt(er + 1.41) * log(5.98 * h / (0.8 * w + t))
        zdiff = 2 * zo * (1 - 0.48 * exp(-0.96 * s / h))
        hr = h
    elif kind == "edge_int_sym":
        zo = 60 / sqrt(er) * log(4 * h / (2.1048653 * (0.8 * w + t)))
        zdiff = 2 * zo * (1 - 0.374 * exp(-2.9 * s / h))
        hr = h
    elif kind == "edge_int_asym":
        hr = h + h2_mil + t
        zo = _asym_default(w, h, h2_mil, er, t)
        zdiff = 2 * zo * (1 - 0.374 * exp(-2.9 * s / hr))
    elif kind == "edge_embed":
        e = er * (1 - exp(-1.55 * h2_mil / h))
        # ponytail: o Saturn soma o cobre em polegadas (T/1000) a 0.8·W em mils,
        # então a espessura praticamente some; mantido para casar o original.
        zo = 60 / sqrt(e) * log(5.98 * h / (0.8 * w + t / 1000))
        zdiff = 2 * zo * (1 - 0.48 * exp(-0.96 * s / h2_mil))
        hr = h2_mil
    elif kind in ("broadside_shld", "broadside_nshld"):
        if 2 * t + s >= h:
            raise ValueError("2·cobre + S deve ser menor que H")
        zdiff = 82.2 / sqrt(er) * log(5.98 * s / (0.8 * w + t))
        if kind == "broadside_shld":
            zdiff *= 1 - exp(-0.6 * (h - 2 * t - s) / 2)
        hr = h
    else:
        raise ValueError(f"tipo inválido: {kind!r}")

    out = {
        "zo_ohm": zo,
        "zdiff_ohm": zdiff,
        "zodd_ohm": zdiff / 2,
        "w_h": w / hr,
        "s_h": s / hr,
        "er_effective": e,
        "lsat_mil": 11.8 / sqrt(e) * risetime_ns / 2 * 1000,
    }
    out["warning"] = not (0.1 < out["w_h"] < 3 and 0.1 < out["s_h"] < 3)
    out.update(dict.fromkeys(("zeven_ohm", "kb", "kb_db", "next_v", "kb_unterm", "kb_unterm_db", "next_unterm_v")))
    if zo is not None:
        zd = zdiff / 2
        ze = zo * zo / zd
        frac = min(1.0, coupled_mil / out["lsat_mil"])
        kb = (ze - zd) / (ze + zd + 2 * ze * zd / zo)
        kbu = (ze - zd) / (ze + zd)
        out.update(
            zeven_ohm=ze,
            kb=kb,
            kb_db=20 * log10(kb),
            next_v=kb * voltage_v * frac,
            kb_unterm=kbu,
            kb_unterm_db=20 * log10(kbu),
            next_unterm_v=kbu * voltage_v * frac,
        )
    return out


def target_window(zdiff_ohm: float, target_ohm: float = 100.0, tol_pct: float = 12.5) -> dict:
    """Faixa alvo do Saturn: target·(1 ± tol); ok = indicador verde."""
    plus, minus = target_ohm * (1 + tol_pct / 100), target_ohm * (1 - tol_pct / 100)
    return {"plus_ohm": plus, "minus_ohm": minus, "ok": minus <= zdiff_ohm <= plus}


def crosstalk(
    stripline: bool,
    s_mil: float,
    h_mil: float,
    h1_mil: float = 20.0,
    h2_mil: float = 10.0,
    er: float = 4.6,
    voltage_v: float = 5.0,
    coupled_mil: float = 250.0,
    risetime_ns: float = 1.0,
) -> dict:
    """NÃO USE para projeto: prefira titan_pcb.crosstalk.crosstalk (validado).

    Mantida só para comparar com o Saturn. É a Crosstalk Calculator (Unsupported) do Saturn (menu Calculators >
    Unsupported). Microstrip: K = 1/(1+(S/H)²). Stripline (H = plano a plano,
    H1/H2 = condutor a cada plano): K = 1/(1 + D²/(h1'·h2')), D² = S²+(H1-H2)²,
    hi' = (H-Hi)·Hi/H. Atraso de ida e volta td = 2·L[in]·1.017·sqrt(0.475Er+0.67)
    (fórmula de microstrip também na stripline, como no Saturn); se td < tr o
    acoplamento é escalado por td/tr.

    Retorna coefficient_db (20·log10 do acoplamento) e coupled_v.
    """
    if stripline:
        a = (h_mil - h1_mil) * h1_mil / h_mil
        b = (h_mil - h2_mil) * h2_mil / h_mil
        k = 1 / ((s_mil**2 + (h1_mil - h2_mil) ** 2) / (a * b) + 1)
    else:
        k = 1 / ((s_mil / h_mil) ** 2 + 1)
    td = 2 * coupled_mil / 1000 * 1.017 * sqrt(0.475 * er + 0.67)
    k *= min(1.0, td / risetime_ns)
    return {"coefficient_db": 20 * log10(k), "coupled_v": k * voltage_v}
