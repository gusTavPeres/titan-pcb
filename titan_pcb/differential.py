"""Differential Pairs / XTALK e Crosstalk Calculator (Unsupported).

Entradas em mils, Er, ns, volts. Até a 1.6 o par usava as fórmulas da IPC-2141,
como o Saturn; contra um solucionador de campo 2D elas erram de -39 a +34 % (o
caso comum: placa de 1,6 mm com 2 camadas, Zdiff 34 % alto). Desde a 1.7:
- Edge Ext: Kirschning & Jansen, -7 a 0 %; Int Sym: Cohn, -1 a +4 %
- Int Asym: interpola os modos entre o par simétrico do plano mais próximo e o
  par sem o segundo plano, -5 a +3 %
- Embed: os modos no ar com o Er efetivo coberto (Bahl & Stuchly), -8 a +1 %
- Broadside: no modo ímpar o meio entre as trilhas é um plano de terra, então cada
  uma é uma linha comum a S/2 dele: 4 % (a fórmula do Saturn vai de -44 a +182 %)
Cobre mais grosso que metade da altura até o plano piora tudo (até -14 %): há aviso.

- Zdiff = 2·Zodd; Zeven sai dos modos
- Kb  = (Ze - Zodd) / (Ze + Zodd + 2·Ze·Zodd/Zo)   (terminado)
- Kb' = (Ze - Zodd) / (Ze + Zodd)                  (não terminado)
- dB = 20·log10(Kb); NEXT = Kb·V·min(1, Lcoupled/Lsat)
- Lsat = (11.8 in/ns / sqrt(E)) · tr/2   (E = Er, ou Er efetivo onde houver)
"""

from __future__ import annotations

import json
from math import log10, sqrt
from pathlib import Path

from . import conductor_impedance as ci
from .crosstalk import coupled_microstrip, coupled_stripline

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
    zodd_ohm, zeven_ohm, w_h, s_h, warning (W/H ou S/H fora da faixa medida),
    er_effective, lsat_mil, kb, kb_db, next_v, kb_unterm, kb_unterm_db,
    next_unterm_v.

    Cobre: edge_ext usa base + plating; os demais (internos) só o base.
    Nos broadside só o modo ímpar é calculado: zo/zeven/kb/next saem None.
    uncovered: no edge_embed, o condutor sai para fora do dielétrico.
    """
    if kind not in KINDS:
        raise ValueError(f"tipo de par inválido: {kind!r}")
    if min(w_mil, s_mil, h_mil) <= 0 or (h2_mil is not None and h2_mil <= 0) or er < 1:
        raise ValueError("W, S, H e H2 devem ser > 0 e Er >= 1")
    if min(base_mil, plating_mil) < 0 or voltage_v < 0 or coupled_mil <= 0 or risetime_ns <= 0:
        raise ValueError("cobre e tensão devem ser >= 0; comprimento e tempo de subida > 0")
    w, s, h = w_mil, s_mil, h_mil
    t = base_mil + plating_mil if kind == "edge_ext" else base_mil
    zo = ze = None
    e = ee = er  # Er efetivo dos modos ímpar e par
    if kind == "edge_ext":
        r = coupled_microstrip(w, s, h, t, er)
        zd, ze, e, ee = r["z_odd"], r["z_even"], r["er_odd"], r["er_even"]
        zo = ci.microstrip_impedance(w, h, er, 0.0, t)["zo_ohm"]
        hr = h
    elif kind == "edge_int_sym":
        if t >= h:
            raise ValueError("o cobre não cabe entre os planos")
        r = coupled_stripline(w, s, h, t, er)
        zd, ze = r["z_odd"], r["z_even"]
        zo = ci.stripline_impedance(w, (h - t) / 2, er, t)["zo_ohm"]
        hr = h
    elif kind == "edge_int_asym":
        hr = h + h2_mil + t
        near, far = min(h, h2_mil), max(h, h2_mil)
        r, one = coupled_stripline(w, s, 2 * near + t, t, er), coupled_microstrip(w, s, near, t, 1.0)
        k = ci.far_plane_weight(near, far)
        zd, ze = (1 / (sqrt(er) / one[m] + (1 / r[m] - sqrt(er) / one[m]) * k) for m in ("z_odd", "z_even"))
        zo = ci.asymmetric_stripline_impedance(w, h, h2_mil, er, t)["zo_ohm"]
    elif kind == "edge_embed":
        if h2_mil <= h:
            raise ValueError("H2 (dielétrico total) deve ser maior que H1 (altura do condutor)")
        r, air = coupled_microstrip(w, s, h, t, er), coupled_microstrip(w, s, h, t, 1.0)
        cover = h2_mil - h
        # o campo do modo ímpar fica mais junto da trilha: a cobertura o satura antes
        e = ci.cover_er(r["er_odd"], er, min(h, sqrt(h * s)), cover)
        ee = ci.cover_er(r["er_even"], er, h, cover)
        zd, ze = air["z_odd"] / sqrt(e), air["z_even"] / sqrt(ee)
        zo = ci.embedded_microstrip_impedance(w, h2_mil, h, er, t)["zo_ohm"]
        hr = h2_mil
    elif kind in ("broadside_shld", "broadside_nshld"):
        if 2 * t + s >= h:
            raise ValueError("2·cobre + S deve ser menor que H")
        outer = (h - 2 * t - s) / 2  # de cada condutor ao plano (ou ao ar) do lado dele
        if kind == "broadside_shld":
            zd = ci.asymmetric_stripline_impedance(w, outer, s / 2, er, t)["zo_ohm"]
        else:
            zd = ci.embedded_microstrip_impedance(w, s / 2 + t + outer, s / 2, er, t)["zo_ohm"]
        hr = h
    else:
        raise ValueError(f"tipo inválido: {kind!r}")

    out = {
        "zo_ohm": zo,
        "zdiff_ohm": 2 * zd,
        "zodd_ohm": zd,
        "w_h": w / hr,
        "s_h": s / hr,
        "er_effective": e,
        "lsat_mil": 11.8 / ((sqrt(e) + sqrt(ee)) / 2) * risetime_ns / 2 * 1000,
    }
    # a altura que manda no campo é a do plano mais próximo, não a placa inteira
    ref = {"edge_ext": h, "edge_embed": h, "edge_int_sym": (h - t) / 2, "edge_int_asym": min(h, h2_mil or h)}.get(kind, s / 2)
    near = 0.1 <= w / ref <= 10 and (kind.startswith("broadside") or s / ref <= 10)
    out["warning"] = not near or s / ref < 0.1 or t > 0.5 * ref or w < t
    out["uncovered"] = kind == "edge_embed" and h + t > h2_mil
    out.update(dict.fromkeys(("zeven_ohm", "kb", "kb_db", "next_v", "kb_unterm", "kb_unterm_db", "next_unterm_v")))
    if zo is not None:
        zo = out["zo_ohm"] = min(max(zo, zd), ze)  # as trilhas afastadas: as três contas erram diferente
        frac = min(1.0, coupled_mil / out["lsat_mil"])
        # com S enorme os ajustes podem empatar os modos: acoplamento nulo, não negativo
        kb = max((ze - zd) / (ze + zd + 2 * ze * zd / zo), 1e-9)
        kbu = max((ze - zd) / (ze + zd), 1e-9)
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
