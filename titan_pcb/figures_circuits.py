"""Figuras das páginas de circuitos: cristal, resistor embutido, lei de Ohm, associações e conversões.

Símbolos simples e iguais em todas as páginas: resistor em caixa (IEC),
capacitor de duas placas, terra de três traços, fonte em círculo com + / −.
"""

from __future__ import annotations

import math

from .constants import MIL_TO_MM
from .drawing import ACCENT, AIR, COPPER, COPPER_DARK, DIM, GOOD, GRID, INK, MUTED, SERIES, Figure
from .figures import W, Section, _headline, length_label
from .i18n import tr


def _forms():
    from . import forms  # ponytail: forms importa as figuras; import tardio evita o ciclo
    return forms

WIRE = 1.4


def _eng(x: float, unit: str = "", digits: int = 3) -> str:
    """Prefixo SI com poucos algarismos: _eng(0.00769, 'A') -> '7.69 mA'."""
    if x == 0 or not math.isfinite(x):
        return f"{x:g} {unit}".strip()
    x = float(f"{x:.{digits}g}")  # arredonda antes de escolher o prefixo (999.7 -> 1 k)
    e = max(-4, min(4, math.floor(math.log10(abs(x)) / 3)))
    return f"{x / 1000.0 ** e:.{digits}g} {'pnµm kMGT'[e + 4].strip()}{unit}"


# ------------------------------------------------------------------ símbolos
def _wire(fig, *pts, color=INK):
    fig.line(pts, color, WIRE)


def _res(fig, x1, y1, x2, y2, color=INK, dashed=False):
    """Resistor em caixa entre dois pontos (trecho horizontal ou vertical)."""
    vert = x1 == x2
    n = abs(y2 - y1) if vert else abs(x2 - x1)
    ln, th = min(30, n * 0.7), 11
    if vert:
        cy, s = (y1 + y2) / 2, 1 if y2 > y1 else -1
        _wire(fig, (x1, y1), (x1, cy - s * ln / 2))
        _wire(fig, (x1, cy + s * ln / 2), (x2, y2))
        box = (x1 - th / 2, cy - ln / 2, th, ln)
    else:
        cx, s = (x1 + x2) / 2, 1 if x2 > x1 else -1
        _wire(fig, (x1, y1), (cx - s * ln / 2, y1))
        _wire(fig, (cx + s * ln / 2, y1), (x2, y2))
        box = (cx - ln / 2, y1 - th / 2, ln, th)
    if dashed:
        bx, by, bw, bh = box
        fig.line([(bx, by), (bx + bw, by), (bx + bw, by + bh), (bx, by + bh), (bx, by)], color, WIRE, (3, 2))
    else:
        fig.rect(*box, AIR, color, WIRE)


def _cap(fig, x, y, vertical=True, color=INK, dash=None):
    """Placas centradas em (x, y); vertical = terminais em cima e embaixo."""
    g, w = 3.5, 9
    if vertical:
        for s in (-1, 1):
            fig.line([(x - w, y + s * g), (x + w, y + s * g)], color, 2, dash)
    else:
        for s in (-1, 1):
            fig.line([(x + s * g, y - w), (x + s * g, y + w)], color, 2, dash)


def _cap_v(fig, x, y1, y2, color=INK):
    cy = (y1 + y2) / 2
    _wire(fig, (x, y1), (x, cy - 3.5), color=color)
    _wire(fig, (x, cy + 3.5), (x, y2), color=color)
    _cap(fig, x, cy, True, color)


def _gnd(fig, x, y):
    _wire(fig, (x, y), (x, y + 5))
    for i, w in enumerate((8, 5, 2)):
        fig.line([(x - w, y + 5 + 3 * i), (x + w, y + 5 + 3 * i)], INK, WIRE)


def _source(fig, x, y1, y2):
    """Fonte de tensão num fio vertical (+ em cima)."""
    cy, r = (y1 + y2) / 2, 13
    _wire(fig, (x, y1), (x, cy - r))
    _wire(fig, (x, cy + r), (x, y2))
    fig.circle(x, cy, r, AIR, INK, WIRE)
    fig.text(x, cy - 2, "+", INK, 11, "middle", True)
    fig.text(x, cy + 10, "−", INK, 11, "middle", True)


def _port(fig, x, y):
    fig.circle(x, y, 3, AIR, INK, WIRE)


def _dot(fig, x, y):
    fig.circle(x, y, 2.4, INK)


# --------------------------------------------------------------- cristal / PPM
def _xtal(v, o, rows):
    """Cristal com C1, C2 e a parasita (em paralelo com ele) + faixa de frequência."""
    fig = Figure(W, 300)
    cl, cs, c1, c2 = v["cl"], v["cs"], v["c1"], v["c2"]
    seen = c1 * c2 / (c1 + c2) + cs if c1 + c2 else cs
    rule = 2 * (cl - cs)
    delta = seen - cl
    ok = abs(delta) <= 0.05 * abs(cl)
    color = GOOD if ok else ACCENT
    fig.text(8, 18, tr("Cristal e capacitores de carga"), INK, 12, "start", True)
    _headline(fig, tr("carga {c} pF", c=f"{seen:.3g}"), color)
    # esquema: nós do cristal em xa, xb; parasita em paralelo por cima
    xa, xb, xc, y = 50, 210, 130, 82
    _wire(fig, (xa, y), (xc - 13, y))
    _wire(fig, (xc + 13, y), (xb, y))
    for s in (-1, 1):
        fig.line([(xc + s * 9, y - 11), (xc + s * 9, y + 11)], INK, 2)
    fig.rect(xc - 5, y - 9, 10, 18, "#dfe6ee", INK, WIRE)
    fig.text(xc, y - 16, tr("cristal (pede {c} pF)", c=f"{cl:g}"), MUTED, 10, "middle")
    yp = 50
    fig.line([(xa, y), (xa, yp), (xc - 3.5, yp)], MUTED, 1.2, (4, 3))
    fig.line([(xc + 3.5, yp), (xb, yp), (xb, y)], MUTED, 1.2, (4, 3))
    _cap(fig, xc, yp, False, MUTED, (4, 2))
    fig.text(xc + 16, yp - 6, tr("Cs {c} pF (parasita)", c=f"{cs:g}"), MUTED, 10)
    for x, name, c, side in ((xa, "C1", c1, 1), (xb, "C2", c2, -1)):
        _dot(fig, x, y)
        _cap_v(fig, x, y, 138)
        _gnd(fig, x, 138)
        anchor = "start" if side > 0 else "end"
        fig.text(x + side * 14, 115, f"{name} {c:g} pF", INK, 11, anchor)
    # resumo à direita
    rel = f" ({delta / cl * 100:+.0f} %)" if cl else ""
    tx = 250
    fig.text(tx, 52, "C1·C2/(C1+C2) + Cs", MUTED, 10)
    fig.text(tx, 70, f"= {seen:.4g} pF", color, 12, "start", True)
    fig.text(tx, 88, tr("pedida {cl} pF · Δ {d} pF{rel}", cl=f"{cl:g}", d=f"{delta:+.3g}", rel=rel), INK, 10)
    status = (tr("carga casada (±5 %)") if ok else tr("carga maior: frequência abaixo") if delta > 0
              else tr("carga menor: frequência acima"))
    fig.text(tx, 104, status, color, 10, "start", True)
    fig.text(tx, 126, tr("C1 = C2 p/ casar: {c} pF", c=f"{rule:.4g}"), INK, 10)
    if rule <= 0:
        fig.text(tx, 140, tr("(parasita ≥ carga pedida)"), ACCENT, 10)

    # faixa de frequência: fc ± ppm, com a medida
    fc, ppm, fm = v["fc"], v["ppm"], v["fm"]
    var = abs(fc) * ppm * 1e-6
    off = fm - fc
    ppm_m = off / fc * 1e6 if fc else 0.0
    half = max(var * 1.6, abs(off) * 1.15, 1e-9)
    ax0, ax1, ya = 30, W - 30, 236
    px = lambda f: (ax0 + ax1) / 2 + f / half * (ax1 - ax0) / 2  # noqa: E731  (f = desvio em Hz)
    fig.line([(8, 166), (W - 8, 166)], GRID, 1)
    fig.text(8, 186, tr("Faixa: {fc} ± {ppm} ppm = ± {var}", fc=_eng(fc, "Hz", 6), ppm=f"{ppm:g}", var=_eng(var, "Hz")),
             INK, 11, "start", True)
    fig.line([(ax0, ya), (ax1, ya)], MUTED, 1)
    fig.rect(px(-var), ya - 12, max(px(var) - px(-var), 1.5), 24, "#dbe8f6", DIM, 1)
    fig.line([(px(0), ya - 16), (px(0), ya + 16)], INK, 1.2)
    if px(var) - px(-var) > 110:
        fig.text(px(0), ya + 30, "fc", INK, 10, "middle")
        fig.text(px(-var), ya + 30, f"−{_eng(var, 'Hz')}", DIM, 10, "middle")
        fig.text(px(var), ya + 30, f"+{_eng(var, 'Hz')}", DIM, 10, "middle")
    else:
        fig.text(px(0), ya + 30, f"fc ± {_eng(var, 'Hz')}", DIM, 10, "middle")
    inside = abs(off) <= var * (1 + 1e-9)
    mc = GOOD if inside else ACCENT
    xm = px(off)
    fig.polygon([(xm, ya - 13), (xm - 5, ya - 21), (xm + 5, ya - 21)], mc)
    fig.line([(xm, ya - 13), (xm, ya + 12)], mc, 2)
    anchor = "end" if xm > ax1 - 70 else "start" if xm < ax0 + 70 else "middle"
    fig.text(xm, ya - 26, tr("medida {off} = {ppm} ppm (dentro)" if inside else "medida {off} = {ppm} ppm (fora)",
                             off=("+" if off >= 0 else "−") + _eng(abs(off), "Hz"), ppm=f"{ppm_m:+.3g}"),
             mc, 10, anchor, True)
    fig.note(tr("carga maior que a pedida puxa a frequência para baixo"))
    return fig


# ------------------------------------------------------------ resistor embutido
def _embedded(v, o, rows):
    """Vista de cima do filme resistivo em escala, dividido em quadrados L/W."""
    rq, ln, wd = v["rq"], v["l"], v["w"]
    if ln <= 0 or wd <= 0:
        return None
    fig = Figure(W, 250)
    metric = o.units == "metric"
    L = lambda mil: length_label(mil, metric)  # noqa: E731
    n = ln / wd
    pad = 0.12 * (ln + wd)  # terminais de cobre (comprimento só ilustrativo)
    sec = Section(fig, (96, 50, 330, 130), ln + 2 * pad, wd * 1.4)
    x0, x1 = sec.x(pad), sec.x(pad + ln)
    yc = sec.y(wd * 0.7)
    hp = max(wd * sec.s, 8)  # o filme tem altura mínima visível
    y0 = yc - hp / 2
    fig.rect(sec.x(0), y0 - 2, x0 - sec.x(0), hp + 4, COPPER, COPPER_DARK)
    fig.rect(x1, y0 - 2, sec.x(ln + 2 * pad) - x1, hp + 4, COPPER, COPPER_DARK)
    fig.rect(x0, y0, x1 - x0, hp, "#4a4f57", INK)
    sq = wd * sec.s
    if sq >= 5 and n <= 80:
        for k in range(1, math.ceil(n - 1e-9)):
            x = x0 + k * sq
            fig.line([(x, y0), (x, y0 + hp)], "#c9ced6", 1, (3, 2))
        if min(sq, x1 - x0) >= 30:
            fig.text(x0 + min(sq, x1 - x0) / 2, yc + 4, "1 □", "#e6e9ee", 11, "middle")
    # cotas
    yd = y0 + hp + 16
    for x in (x0, x1):
        fig.line([(x, y0 + hp + 3), (x, yd + 4)], DIM, 1)
    fig.dim(x0, yd, x1, yd, f"L {L(ln)}", 1)
    xd = sec.x(0) - 10
    fig.line([(sec.x(0) - 3, y0), (xd - 4, y0)], DIM, 1)
    fig.line([(sec.x(0) - 3, y0 + hp), (xd - 4, y0 + hp)], DIM, 1)
    fig.dim(xd, y0, xd, y0 + hp, f"W {L(wd)}", 1)
    if x0 - sec.x(0) >= 30 and x1 - x0 >= 90:  # rótulos só onde cabem
        fig.text(sec.x(pad / 2), y0 - 8, tr("cobre"), COPPER_DARK, 10, "middle")
        fig.text((x0 + x1) / 2, y0 - 8, tr("filme resistivo"), MUTED, 10, "middle")
    fig.text(8, 18, tr("Resistor embutido (vista de cima)"), INK, 12, "start", True)
    _headline(fig, f"R = {_eng(rq * n, 'Ω')}")
    fig.text(W / 2, 222, tr("L / W = {n} quadrados × {rq} Ω/□", n=f"{n:.4g}", rq=f"{rq:g}"), INK, 12, "middle", True)
    area = f"{ln * wd * MIL_TO_MM ** 2:.4g} mm²" if metric else f"{ln * wd:.4g} mil²"
    fig.note(tr("área {area} · a corrente corre ao longo de L; só a razão L/W importa", area=area))
    return fig


# ------------------------------------------------------------------ lei de Ohm
def _ohm(v, o, rows):
    """Circuito V-I-R com o valor resolvido em destaque + polarização do LED."""
    fig = Figure(W, 250)
    s = _forms().OHM_SOLVE[v["solve"]]
    try:
        if s == "volts":
            V, I, R = v["i"] * v["r"], v["i"], v["r"]
        elif s == "amps":
            V, I, R = v["v"], v["v"] / v["r"], v["r"]
        else:
            V, I, R = v["v"], v["i"], v["v"] / v["i"]
    except ZeroDivisionError:
        return None
    pick = lambda key, anchor: (ACCENT, 12, anchor, True) if s == key else (INK, 11, anchor, False)  # noqa: E731
    fig.text(8, 18, tr("Lei de Ohm"), INK, 12, "start", True)
    xs, xr, yt, yb = 40, 150, 62, 162
    _source(fig, xs, yt, yb)
    _wire(fig, (xs, yt), (xr, yt))
    _res(fig, xr, yt, xr, yb)
    _wire(fig, (xs, yb), (xr, yb))
    fig.arrow(80, yt - 8, 112, yt - 8, DIM, 1.4)
    fig.text(96, yt - 13, _eng(I, "A"), *pick("amps", "middle"))
    fig.text(xs + 20, (yt + yb) / 2 + 4, _eng(V, "V"), *pick("volts", "start"))
    fig.text(xr + 12, (yt + yb) / 2 + 4, _eng(R, "Ω"), *pick("ohms", "start"))
    formula = {"volts": "V = I × R", "amps": "I = V / R", "ohms": "R = V / I"}[s]
    fig.text(8, 188, tr("resolvendo {formula}", formula=formula), ACCENT, 11, "start", True)
    fig.text(8, 206, tr("potência P = V × I = {p}", p=_eng(V * I, "W")), INK, 11)

    # LED: fonte -> resistor -> LED -> volta
    fig.line([(222, 30), (222, 220)], GRID, 1)
    vs, vl, il, rl = v["vs"], v["vl"], v["il"] / 1000, v["rl"]
    drop = vs - vl
    fig.text(232, 18, tr("Resistor do LED"), INK, 12, "start", True)
    xs, xl = 252, 400
    _source(fig, xs, yt, yb)
    _res(fig, xs, yt, 340, yt, ACCENT)
    _wire(fig, (340, yt), (xl, yt), (xl, 96))
    cy = 112  # LED apontando para baixo (corrente descendo)
    fig.polygon([(xl - 9, cy - 8), (xl + 9, cy - 8), (xl, cy + 6)], AIR, INK, WIRE)
    fig.line([(xl - 9, cy + 6), (xl + 9, cy + 6)], INK, WIRE)
    _wire(fig, (xl, cy - 8), (xl, 96))
    _wire(fig, (xl, cy + 6), (xl, yb), (xs, yb))
    for d in (0, 7):
        fig.arrow(xl + 10, cy - 4 + d, xl + 19, cy - 11 + d, MUTED, 1, 4)
    r_led = drop / il if il else float("nan")
    fig.text(296, yt - 12, _eng(r_led, "Ω") if math.isfinite(r_led) else "—", ACCENT, 12, "middle", True)
    fig.text(296, yt + 22, tr("{v} no R", v=_eng(drop, "V")), MUTED, 10, "middle")
    fig.text(xl - 14, cy + 4, _eng(vl, "V"), INK, 11, "end")
    fig.text(xs + 18, (yt + yb) / 2 + 4, _eng(vs, "V"), INK, 11)
    fig.arrow(352, yt - 8, 384, yt - 8, DIM, 1.4)
    fig.text(368, yt - 13, _eng(il, "A"), DIM, 10, "middle")
    if math.isfinite(r_led):
        fig.text(232, 188, tr("R p/ {i}: {r} ({p})", i=_eng(il, "A"), r=_eng(r_led, "Ω"), p=_eng(drop * il, "W")),
                 ACCENT, 11, "start", True)
    if rl:
        i2 = drop / rl
        fig.text(232, 206, tr("com {r}: {i} ({p})", r=_eng(rl, "Ω"), i=_eng(i2, "A"), p=_eng(drop * i2, "W")), INK, 11)
    if drop <= 0:
        fig.text(232, 224, tr("alimentação ≤ tensão do LED"), ACCENT, 10, "start", True)
    fig.note(tr("o resistor do LED fica com a sobra: alimentação − tensão direta"))
    return fig


# ------------------------------------------------------ associações / atenuadores
def _shown(vals, k):
    """Até k itens; com mais, k−1 e um 'resto'."""
    return (vals, 0) if len(vals) <= k else (vals[:k - 1], len(vals) - (k - 1))


def _networks(v, o, rows):
    """Série e paralelo com a tensão aplicada; atenuadores π e T com R1/R2/R3."""
    from .ohms_law import pi_attenuator, resistors_parallel_voltage, resistors_series_voltage, t_attenuator

    vals = [float(t.replace(",", ".")) for t in v["vals"].split(";") if t.strip()]
    vin = v["vin"]
    try:
        ser = resistors_series_voltage(vals, vin)
        par = resistors_parallel_voltage(vals, vin)
    except (ValueError, ZeroDivisionError):
        return None
    fig = Figure(W, 330)

    # série: divisor vertical
    fig.text(8, 18, tr("Série · {r} · {i}", r=_eng(ser["total_ohm"], "Ω"), i=_eng(ser["amps"], "A")), INK, 11, "start", True)
    xs, xr, yt, yb = 28, 100, 40, 152
    _source(fig, xs, yt, yb)
    fig.text(xs + 17, (yt + yb) / 2 + 4, _eng(vin, "V"), INK, 11)
    _wire(fig, (xs, yt), (xr, yt))
    _wire(fig, (xs, yb), (xr, yb))
    show, rest = _shown(vals, 4)
    k = len(show) + (1 if rest else 0)
    step = (yb - yt) / k
    for i in range(k):
        a, b = yt + i * step, yt + (i + 1) * step
        if i:
            _dot(fig, xr, a)
        cy = (a + b) / 2 + 4
        if i < len(show):
            _res(fig, xr, a, xr, b)
            fig.text(xr + 12, cy, _eng(show[i], "Ω"), INK, 10)
            fig.text(xr + 58, cy, _eng(ser["volts_each"][i], "V"), DIM, 10, "start", True)
        else:
            _res(fig, xr, a, xr, b, MUTED, True)
            fig.text(xr + 12, cy, f"+{rest} R", MUTED, 10)
            fig.text(xr + 58, cy, f"Σ {_eng(sum(ser['volts_each'][len(show):]), 'V')}", DIM, 10)

    # paralelo: colunas entre dois trilhos
    fig.line([(212, 8), (212, 160)], GRID, 1)
    fig.text(222, 18, tr("Paralelo · {r} · {i}", r=_eng(par["total_ohm"], "Ω"), i=_eng(par["amps"], "A")),
             INK, 11, "start", True)
    xs, yt, yb = 238, 52, 126
    _source(fig, xs, yt, yb)
    fig.text(xs + 17, (yt + yb) / 2 + 4, _eng(vin, "V"), INK, 11)
    show, rest = _shown(vals, 4)
    k = len(show) + (1 if rest else 0)
    cols = [278 + (i + 0.5) * (W - 8 - 278) / k for i in range(k)]
    _wire(fig, (xs, yt), (cols[-1], yt))
    _wire(fig, (xs, yb), (cols[-1], yb))
    for i, x in enumerate(cols):
        if i < k - 1:
            _dot(fig, x, yt)
            _dot(fig, x, yb)
        if i < len(show):
            _res(fig, x, yt, x, yb)
            fig.text(x, yt - 7, _eng(show[i], "Ω"), INK, 10, "middle")
            fig.text(x, yb + 15 + 12 * (i % 2 if k > 3 else 0), _eng(par["amps_each"][i], "A"), DIM, 10, "middle", True)
        else:
            _res(fig, x, yt, x, yb, MUTED, True)
            fig.text(x, yt - 7, f"+{rest} R", MUTED, 10, "middle")
            fig.text(x, yb + 27, f"Σ {_eng(sum(par['amps_each'][len(show):]), 'A')}", DIM, 10, "middle")
    fig.text(222, 166, tr("corrente em cada ramo"), MUTED, 9)

    # atenuadores
    fig.line([(8, 174), (W - 8, 174)], GRID, 1)
    db, zi, zo = v["db"], v["zi"], v["zo"]
    try:
        pi, t = pi_attenuator(db, zi, zo), t_attenuator(db, zi, zo)
    except (ValueError, ZeroDivisionError):
        fig.text(8, 196, tr("atenuador: informe atenuação > 0 dB"), MUTED, 11)
        return fig
    neg = False

    def rlabel(x, y, name, r, anchor, one_line=False):
        nonlocal neg
        bad = r < 0 or not math.isfinite(r)
        neg |= bad
        c = ACCENT if bad else INK
        if one_line:
            fig.text(x, y, f"{name} {_eng(r, 'Ω')}", c, 10, anchor, True)
        else:
            fig.text(x, y, name, c, 10, anchor, True)
            fig.text(x, y + 13, _eng(r, "Ω"), c, 10, anchor)

    def ports(x0, x1, yt, yb):
        for x in (x0, x1):
            _port(fig, x, yt)
            _port(fig, x, yb)
        _wire(fig, (x0 + 3, yb), (x1 - 3, yb))
        _gnd(fig, (x0 + x1) / 2, yb)
        fig.text(x0 - 3, yb + 20, f"Zin {_eng(zi, 'Ω')}", MUTED, 10)
        fig.text(x1 + 3, yb + 20, f"Zout {_eng(zo, 'Ω')}", MUTED, 10, "end")

    yt, yb = 218, 284
    # π: R1 e R2 em derivação, R3 em série
    fig.text(8, 192, tr("Atenuador π · {db} dB", db=f"{db:g}"), INK, 11, "start", True)
    x0, x1, a, b = 14, 200, 52, 162
    ports(x0, x1, yt, yb)
    _wire(fig, (x0 + 3, yt), (a, yt))
    _res(fig, a, yt, b, yt, ACCENT if pi["r3_ohm"] < 0 else INK)
    _wire(fig, (b, yt), (x1 - 3, yt))
    for x, r in ((a, pi["r1_ohm"]), (b, pi["r2_ohm"])):
        _dot(fig, x, yt)
        _dot(fig, x, yb)
        _res(fig, x, yt, x, yb, ACCENT if r < 0 else INK)
    rlabel((a + b) / 2, yt - 10, "R3", pi["r3_ohm"], "middle", True)
    rlabel(a + 10, 246, "R1", pi["r1_ohm"], "start")
    rlabel(b - 10, 246, "R2", pi["r2_ohm"], "end")
    # T: R1 e R2 em série, R3 em derivação
    fig.line([(212, 180), (212, 312)], GRID, 1)
    fig.text(222, 192, tr("Atenuador T · {db} dB", db=f"{db:g}"), INK, 11, "start", True)
    x0, x1 = 228, W - 14
    xm = (x0 + x1) / 2
    ports(x0, x1, yt, yb)
    _res(fig, x0 + 3, yt, xm, yt, ACCENT if t["r1_ohm"] < 0 else INK)
    _res(fig, xm, yt, x1 - 3, yt, ACCENT if t["r2_ohm"] < 0 else INK)
    _dot(fig, xm, yt)
    _dot(fig, xm, yb)
    _res(fig, xm, yt, xm, yb, ACCENT if t["r3_ohm"] < 0 else INK)
    rlabel((x0 + xm) / 2, yt - 10, "R1", t["r1_ohm"], "middle", True)
    rlabel((xm + x1) / 2, yt - 10, "R2", t["r2_ohm"], "middle", True)
    rlabel(xm + 10, 246, "R3", t["r3_ohm"], "start")
    if neg:
        fig.note(tr("resistor negativo: atenuação abaixo da perda mínima com Zin e Zout diferentes"), ACCENT, 10)
    return fig


# ------------------------------------------------------------------ conversões
def _conversion(v, o, rows):
    """Número complexo no plano (retangular e polar) + cadeia de dBm."""
    from .conversion import db_to_voltage_ratio, polar_to_rectangular, rectangular_to_polar

    fig = Figure(W, 300)
    re1, im1 = v["re"], v["im"]
    mag1, ang1 = rectangular_to_polar(re1, im1)
    mag2, ang2 = v["mag"], v["ang"]
    re2, im2 = polar_to_rectangular(mag2, ang2)
    fig.text(8, 18, tr("Plano complexo"), INK, 12, "start", True)
    cx, cy, r = 122, 140, 92
    scale = max(abs(re1), abs(im1), abs(re2), abs(im2), 1e-12)
    P = lambda a, b: (cx + a / scale * r, cy - b / scale * r)  # noqa: E731
    fig.rect(cx - r - 8, cy - r - 8, 2 * r + 16, 2 * r + 16, None, GRID, 1)
    fig.line([(cx - r - 6, cy), (cx + r + 6, cy)], MUTED, 1)
    fig.line([(cx, cy - r - 6), (cx, cy + r + 6)], MUTED, 1)
    fig.text(cx + r + 12, cy + 4, "Re", MUTED, 10)
    fig.text(cx, cy - r - 12, "Im", MUTED, 10, "middle")
    fig.line([(cx + r, cy - 3), (cx + r, cy + 3)], MUTED, 1)
    fig.text(cx + r, cy + 15, _eng(scale), MUTED, 9, "middle")
    true1 = math.atan2(im1, re1)  # o vetor e o arco mostram o ângulo verdadeiro
    for (a, b, mag, color, rad, th) in ((re1, im1, mag1, SERIES[0], 22, true1),
                                        (re2, im2, mag2, SERIES[1], 32, math.radians(math.fmod(ang2, 360)))):
        x, y = P(a, b)
        if mag == 0:
            fig.circle(cx, cy, 4, color)
            continue
        fig.line([(x, y), (x, cy)], color, 1, (3, 3))
        fig.line([(x, y), (cx, y)], color, 1, (3, 3))
        fig.arrow(cx, cy, x, y, color, 2, 8)
        n = max(int(abs(th) / 0.1), 2)
        fig.line([(cx + rad * math.cos(th * i / n), cy - rad * math.sin(th * i / n)) for i in range(n + 1)], color, 1.2)
    sign = lambda x: "+" if x >= 0 else "−"  # noqa: E731
    fig.text(8, 260, f"{re1:.4g} {sign(im1)} j{abs(im1):.4g}  →  {mag1:.4g} ∠ {ang1:.4g}°", SERIES[0], 11, "start", True)
    fig.text(8, 276, f"{mag2:.4g} ∠ {ang2:.4g}°  →  {re2:.4g} {sign(im2)} j{abs(im2):.4g}", SERIES[1], 11, "start", True)
    if re1 < 0:
        fig.note(tr("Re < 0: o ângulo segue o Saturn (atan sem ajuste de quadrante)"), ACCENT, 10)

    # cadeia de potência: entrada -> amplificador -> atenuador -> saída
    fig.line([(256, 30), (256, 244)], GRID, 1)
    pin, g, att = v["dbm"], v["g"], v["att"]
    mid, out = pin + g, pin + g - att
    x, tx = 300, 326
    fig.text(266, 18, tr("Cadeia de potência"), INK, 12, "start", True)
    fig.text(x, 44, f"{pin:.4g} dBm", INK, 11, "middle", True)
    fig.arrow(x, 50, x, 66, MUTED, 1.2, 5)
    fig.polygon([(x - 16, 68), (x + 16, 68), (x, 96)], AIR, INK, WIRE)
    fig.text(tx, 86, tr("ganho {g} dB", g=f"{g:+.4g}"), SERIES[0], 11)
    fig.arrow(x, 96, x, 112, MUTED, 1.2, 5)
    fig.text(x, 126, f"{mid:.4g} dBm", INK, 11, "middle")
    fig.arrow(x, 132, x, 146, MUTED, 1.2, 5)
    fig.rect(x - 16, 148, 32, 22, AIR, INK, WIRE)
    fig.text(x, 163, "ATT", INK, 9, "middle", True)
    fig.text(tx, 163, tr("atenuador {a} dB", a=f"{-att or 0.0:+.4g}"), SERIES[1], 11)
    fig.arrow(x, 170, x, 186, MUTED, 1.2, 5)
    fig.text(x, 202, f"{out:.4g} dBm", ACCENT, 13, "middle", True)
    k = db_to_voltage_ratio(g)
    fig.text(266, 226, tr("tensão: {v} × {k}", v=_eng(v["vin"], "V"), k=f"{k:.4g}"), INK, 10)
    fig.text(266, 240, tr("= {v} (só o ganho)", v=_eng(v["vin"] * k, "V")), INK, 10)
    return fig


FIGURES = {
    "Cristal / PPM": _xtal,
    "Resistor embutido": _embedded,
    "Lei de Ohm": _ohm,
    "Associações / atenuadores": _networks,
    "Conversões": _conversion,
}
