"""Figuras das páginas de potência e mecânica: fusão, espaçamento, térmico, fios, vias.

Mesmo contrato e estilo de figures.py: (valores em mil, opções, linhas) -> Figure.
"""

from __future__ import annotations

import math

from . import mechanical, spacing
from .constants import MIL_TO_MM, oz_to_mil
from .drawing import (ACCENT, AIR, COPPER, COPPER_DARK, DIELECTRIC, DIELECTRIC_EDGE, DIM, GRID, INK, MUTED,
                      PLANE, SERIES, Figure, nice_ticks, fmt_tick, plot)
from .figures import W, Section
from .i18n import tr


def _len(mil: float, metric: bool) -> str:
    """Como figures.length_label, mas sem notação científica acima de 1000."""
    x, u = (mil * MIL_TO_MM, "mm") if metric else (mil, "mil")
    return f"{x:.3g} {u}" if abs(x) < 1000 else f"{x:.0f} {u}"


def _row(rows, key):
    """Valor da linha cujo rótulo (já traduzido pelo forms) começa como o da chave, até o 1º marcador."""
    prefix = tr(key).split("{")[0]
    return next((b for a, b in rows if a.startswith(prefix)), "")


def _ellipse(fig, cx, cy, rx, ry, fill, stroke=None, n=40):
    fig.polygon([(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)],
                fill, stroke)


def _etch_top(w, t, etch):
    return max(w - (t if etch == "2:1" else 2 * t if etch == "1:1" else 0), w * 0.2)


# --------------------------------------------------------------------- fusão
def _fuse_copper(v, o) -> float:
    return oz_to_mil(o.base_copper_oz) if v.get("layer") == "interna" else o.total_copper_mil


def _fusing(v, o, rows):
    fig = Figure(W, 270)
    metric = o.units == "metric"
    L = lambda mil: _len(mil, metric)  # noqa: E731
    w, t, k = v["w"], _fuse_copper(v, o), v["k"]
    # corte da trilha (com etch) sobre o dielétrico
    sec = Section(fig, (14, 56, 170, 80), max(w * 1.6, t * 8), max(t * 3.5, w * 0.35))
    base_y = sec.hm * 0.7
    sec.band(base_y, sec.hm - base_y, DIELECTRIC, DIELECTRIC_EDGE)
    x0 = sec.wm / 2 - w / 2
    sec.trapezoid(x0, base_y - t, w, _etch_top(w, t, o.etch_factor), t, min_px=6)
    sec.hdim(x0, x0 + w, base_y - t, f"W {L(w)}", True, 12)
    etch = tr("nenhum") if o.etch_factor == "none" else o.etch_factor
    fig.text(14, 18, tr("cobre {t} · etch {etch}", t=L(t), etch=etch), INK, 11, "start", True)
    area = _row(rows, "Área da seção")
    if metric and area:
        area = f"{float(area.split()[0]) * MIL_TO_MM ** 2:.4g} mm²"
    fig.text(99, 160, tr("seção {area}", area=area), DIM, 11, "middle")
    here = float(_row(rows, "Corrente de fusão").split()[0])
    tm = v["t"]
    msg = tr("{i} A funde em {t} s", i=f"{here:.4g}", t=f"{tm:g}") if here > 0 else tr("etch consome a trilha")
    fig.text(99, 186, msg, ACCENT, 12, "middle", True)
    fig.note(tr("Onderdonk · ambiente {amb} °C", amb=f"{o.ambient_temp_c:g}") + (f" · ×{k:g}" if k != 1 else ""))
    if here <= 0:
        return fig
    # I ∝ 1/√t: quatro décadas de tempo em volta do escolhido
    e = math.floor(math.log10(tm))
    ts = [10 ** (e - 2 + i / 10) for i in range(51)]
    plot(fig, (232, 34, 194, 196), [("", [(x, here * math.sqrt(tm / x)) for x in ts], SERIES[0])],
         xlabel=tr("tempo até fundir (s)"), ylabel=tr("corrente de fusão (A)"), xlog=True, ylog=True,
         markers=[(tm, here, f"{here:.4g} A", ACCENT)])
    return fig


# --------------------------------------------------------------- espaçamento
def _spacing(v, o, rows):
    fig = Figure(W, 270)
    metric = o.units == "metric"
    L = lambda mil: _len(mil, metric)  # noqa: E731
    volts, dev = v["v"], v["dev"]
    s = spacing.spacing_for_voltage(volts, dev)
    # corte: duas trilhas de 10 mil (referência de tamanho) separadas por S, em escala
    cw, t = 10.0, o.total_copper_mil
    m = max(cw, s) * 0.5
    width = 2 * (m + cw) + s
    sec = Section(fig, (14, 50, 190, 100), width, width * 0.3)
    top = sec.hm * 0.35
    sec.band(top, sec.hm - top, DIELECTRIC, DIELECTRIC_EDGE)
    for x in (m, m + cw + s):
        sec.box(x, top - t, cw, t, COPPER, COPPER_DARK, 4)
    sec.hdim(m + cw, m + cw + s, top, f"S {L(s)}", False, 16)
    ylab = sec.y(top) - max(t * sec.s, 4) - 6
    fig.text(sec.x(m + cw / 2), ylab, f"{volts:g} V", ACCENT, 11, "middle", True)
    fig.text(sec.x(m + 1.5 * cw + s), ylab, "0 V", INK, 11, "middle", True)
    fig.text(14, 18, tr(dev), INK, 11, "start", True)
    fig.text(14, 34, tr("faixa {range}", range=spacing.range_for_voltage(volts)), MUTED, 11)
    fig.note(tr("IPC-2221C · trilhas de {w} para referência de tamanho", w=L(cw)))
    # tabela em degraus; acima de 500 V cresce em reta
    k = MIL_TO_MM if metric else 1
    xmax = max(volts * 2, 20)
    f = lambda x: spacing.spacing_for_voltage(x, dev) * k  # noqa: E731
    pts = [(0.0, f(0))]
    for top_v in spacing._RANGE_TOP_V:
        if top_v < xmax:
            pts += [(top_v, f(top_v)), (top_v, f(top_v + 1e-6))]
    pts.append((xmax, f(xmax)))
    plot(fig, (262, 52, 164, 170), [("", pts, SERIES[0])], xlabel=tr("tensão (V)"),
         ylabel=tr("espaçamento mín. ({unit})", unit="mm" if metric else "mil"), xlim=(0, xmax), ylim=(0, pts[-1][1] * 1.25),
         markers=[(volts, s * k, L(s), ACCENT)])
    return fig


# ------------------------------------------------------------------- térmico
def _thermal(v, o, rows):
    fig = Figure(W, 270)
    ta, p = o.ambient_temp_c, v["p"]
    chain = [(tr("junção"), v["rth"], ACCENT), (tr("cápsula"), v["rcs"], SERIES[0]), (tr("dissipador"), v["rhs"], SERIES[2])]
    if not (v["rth"] or v["rcs"]):  # sem dissipador: uma etapa só, da junção ao ambiente
        chain = [(tr("junção"), v["rhs"], ACCENT)]
    temps = [ta + p * sum(r for _, r, _ in chain[i:]) for i in range(len(chain))]
    # o calor desce da junção até o ambiente pelas três resistências em série
    fig.text(14, 22, f"P = {p:g} W", INK, 12, "start", True)
    for i, ((node, r, color), tt) in enumerate(zip(chain, temps)):
        y = 36 + i * 58
        fig.rect(14, y, 104, 30, color, None)
        fig.text(66, y + 12, node, AIR, 10, "middle", True)
        fig.text(66, y + 25, f"{tt:.4g} °C", AIR, 11, "middle", True)
        fig.arrow(66, y + 32, 66, y + 56, color, 1.5)
        fig.text(76, y + 48, f"{r:g} °C/W", INK, 10)
    y = 36 + len(chain) * 58
    fig.rect(14, y, 104, 30, GRID, MUTED)
    fig.text(66, y + 12, tr("ambiente"), INK, 10, "middle")
    fig.text(66, y + 25, f"{ta:g} °C", INK, 11, "middle", True)
    # termômetro: barras do ambiente até cada temperatura, com 125 °C de referência
    lo, hi = min(0.0, ta, *temps), max(125.0, ta, *temps)
    ticks = nice_ticks(lo, hi)
    lo, hi = min(lo, ticks[0]), max(hi, ticks[-1])
    by, bh = 48, 180
    py = lambda c: by + bh - (c - lo) / ((hi - lo) or 1) * bh  # noqa: E731
    ax = 230
    for c in ticks:
        fig.line([(ax, py(c)), (428, py(c))], GRID, 1)
        fig.text(ax - 4, py(c) + 3.5, fmt_tick(c), MUTED, 10, "end")
    fig.line([(ax, by), (ax, by + bh)], MUTED, 1)
    fig.text(ax - 30, by - 18, tr("temperatura (°C)"), INK, 11)
    for i, ((node, _, color), tt) in enumerate(zip(chain, temps)):
        x = 246 + i * 62
        fig.rect(x, min(py(ta), py(tt)), 34, max(abs(py(tt) - py(ta)), 1.5), color, None)
        fig.text(x + 17, min(py(ta), py(tt)) - 4, f"{tt:.4g}", color, 10, "middle", True)
        fig.text(x + 17, by + bh + 14, node, INK, 10, "middle")
    fig.line([(ax, py(ta)), (428, py(ta))], INK, 1.2)
    fig.line([(ax, py(125)), (428, py(125))], ACCENT, 1, (5, 4))
    fig.text(428, py(125) - 3, "125 °C", ACCENT, 9, "end")
    fig.note(tr("T = ambiente + P × (soma das Rth até ele) · tracejado: Tj máx. comum"))
    return fig


# ------------------------------------------------------------------ fios AWG
def _wire(v, o, rows):
    fig = Figure(W, 320)
    metric = o.units == "metric"
    L = lambda mil: _len(mil, metric)  # noqa: E731
    names = mechanical.AWG_LIST
    i = names.index(v["awg"])
    near = names[max(0, i - 2):i + 3]
    data = [mechanical.WIRE_BY_AWG[n] for n in near]
    # bitolas vizinhas lado a lado, na mesma escala
    big = max(r["diameter_in"] for r in data) * 1000
    s = 64 / big
    cell = (W - 16) / len(near)
    for j, (n, r) in enumerate(zip(near, data)):
        cx, d = 8 + cell * (j + 0.5), r["diameter_in"] * 1000
        sel = n == v["awg"]
        fig.circle(cx, 72, max(d * s / 2, 1), COPPER if sel else GRID, COPPER_DARK if sel else MUTED, 1.5 if sel else 1)
        fig.text(cx, 124, f"AWG {n}", ACCENT if sel else INK, 11, "middle", True)
        fig.text(cx, 138, f"Ø {L(d)}", DIM if sel else MUTED, 10, "middle")
        fig.text(cx, 151, tr("{a} A chassi", a=f"{r['max_amps_chassis']:g}"), INK if sel else MUTED, 10, "middle")
    fig.text(8, 18, tr("bitolas vizinhas em escala"), INK, 11, "start", True)
    # queda de tensão × comprimento com a carga digitada
    lmax = max(v["l"] * 2, 1e-9)
    series = []
    for j, (n, r) in enumerate(zip(near, data)):
        if n == v["awg"] or j in (0, len(near) - 1):
            ohm = r["ohms_per_1000ft"] / 1000
            color = ACCENT if n == v["awg"] else SERIES[0] if j == 0 else SERIES[2]
            series.append((f"AWG {n}", [(0, 0), (lmax, v["a"] * ohm * lmax)], color))
    here = float(_row(rows, "Queda de tensão (1 condutor)").split()[0])
    ends = [pts[1][1] for _, pts, _ in series]
    y0, y1 = min(0, *ends) * 1.08, max(0, *ends) * 1.08
    y1 = y1 if y1 > y0 else 1
    plot(fig, (62, 190, 320, 90), series, xlabel=tr("comprimento (ft) · carga {a} A", a=f"{v['a']:g}"),
         ylabel=tr("queda de tensão (V)"), xlim=(0, lmax), ylim=(y0, y1), legend=False,
         markers=[(v["l"], here, f"{here:.3g} V", ACCENT)])
    for (label, _, color), e in zip(series, ends):  # rótulo na ponta de cada reta
        fig.text(386, 280 - (e - y0) / (y1 - y0) * 90 + 3.5, label, color, 10)
    return fig


# ----------------------------------------------------------------------- via
def _via(v, o, rows):
    fig = Figure(W, 282)
    metric = o.units == "metric"
    L = lambda mil: _len(mil, metric)  # noqa: E731
    kind = v["ls"]
    d, h, t = v["d"], v["h"], max(v["t"], 0.0)
    drill = d + 2 * t  # broca: o plating fica entre ela e o furo acabado
    pad = max(v["pad"], drill * 1.05)  # desenho; as cotas mostram o digitado
    ap = max(v["ap"], pad * 1.05)
    tc, tp = o.total_copper_mil, oz_to_mil(o.base_copper_oz)
    wide = ap if kind == "multicamada" else pad
    wm = max(wide * 1.6, h * 0.7)
    sec = Section(fig, (40, 52, 170, 170), wm, h + 2 * tc)
    c = wm / 2
    sec.box(0, tc, wm, h, DIELECTRIC, DIELECTRIC_EDGE)
    for y in (0, tc + h):  # pads de cima e de baixo
        sec.box(c - pad / 2, y, pad, tc, COPPER, COPPER_DARK, 2)
    if kind == "multicamada":
        for y in (tc + h / 3, tc + 2 * h / 3):  # planos com a abertura e o pad interno
            sec.box(0, y, c - ap / 2, tp, PLANE, None, 2)
            sec.box(c + ap / 2, y, wm - c - ap / 2, tp, PLANE, None, 2)
            sec.box(c - pad / 2, y, pad, tp, COPPER, COPPER_DARK, 2)
    # barril: microvia é cônica (laser) e para no pad de captura
    bot = 0.6 if kind == "microvia" else 1.0
    yt, yb = sec.y(0), sec.y(tc + h + (0 if kind == "microvia" else tc))
    tw = max(t * sec.s, 1.5)
    for side in (-1, 1):
        xo_t, xo_b = sec.x(c + side * drill / 2), sec.x(c + side * drill * bot / 2)
        fig.polygon([(xo_t, yt), (xo_t - side * tw, yt), (xo_b - side * tw, yb), (xo_b, yb)], COPPER, COPPER_DARK, 0.6)
    fig.polygon([(sec.x(c - d / 2), yt), (sec.x(c + d / 2), yt), (sec.x(c + d * bot / 2), yb),
                 (sec.x(c - d * bot / 2), yb)], AIR, None)
    if kind == "microvia":
        sec.box(c - pad / 2, tc + h, pad, tc, COPPER, COPPER_DARK, 2)
    # cotas: pad em cima, abertura (ou furo) embaixo, altura à direita; microvia: furo no topo
    if kind == "microvia":
        sec.hdim(c - d / 2, c + d / 2, 0, tr("furo {d}", d=L(d)), True, 10)
        sec.hdim(c - pad / 2, c + pad / 2, h + 2 * tc, tr("pad {d}", d=L(v['pad'])), False, 14)
    else:
        sec.hdim(c - pad / 2, c + pad / 2, 0, tr("pad {d}", d=L(v['pad'])), True, 10)
    if kind == "multicamada":
        yp = sec.y(tc + 2 * h / 3)
        for x in (c - ap / 2, c + ap / 2):
            fig.line([(sec.x(x), yp), (sec.x(x), sec.y(h + 2 * tc) + 14)], DIM, 0.8, (2, 2))
        sec.hdim(c - ap / 2, c + ap / 2, h + 2 * tc, tr("abertura {d}", d=L(v['ap'])), False, 14)
    elif kind == "2 camadas":
        sec.hdim(c - d / 2, c + d / 2, h + 2 * tc, tr("furo {d}", d=L(d)), False, 14)
    sec.vdim(wm, tc, tc + h, f"H {L(h)}")
    fig.text(8, 18, tr("via {kind} · furo {d} · plating {t}", kind=tr(kind), d=L(d), t=L(t)), INK, 11, "start", True)
    # resultados principais em coluna
    y = 62
    for label, key in ((tr("aspecto"), "Razão de aspecto"), ("L", "Indutância"), ("C", "Capacitância"),
                       ("Z", "Impedância"), ("R", "Resistência DC"), ("I", "Corrente p/ +{rise} °C"),
                       ("Rth", "Resistência térmica")):
        val = _row(rows, key)
        if not val or val == "—":
            continue
        warn = "⚠" in val
        fig.text(318, y, label, MUTED, 11, "end")
        fig.text(324, y, val.split("  ")[0], ACCENT if warn or label == "I" else INK, 11, "start", warn or label == "I")
        y += 20
    if "⚠" in _row(rows, "Razão de aspecto"):
        fig.text(324, y, tr("acima do limite"), ACCENT, 10)
    fig.note(tr("Er {er} · corrente para +{rise} °C · em escala (cobre c/ mínimo visível)",
                er=f"{o.substrate_er:g}", rise=f"{o.temp_rise_c:g}"))
    return fig


# ------------------------------------------------------- vias diferenciais
def _diff_via(v, o, rows):
    fig = Figure(W, 300)
    metric = o.units == "metric"
    L = lambda mil: _len(mil, metric)  # noqa: E731
    d, hh, ww, s = v["d"], v["hh"], v["ww"], v["s"]
    # vista de cima: plano com uma abertura H × W em volta de cada via (S entre centros)
    m = max(hh, ww, d) * 0.25
    wm, hm = s + max(ww, d) + 2 * m, max(hh, d) + 2 * m
    sec = Section(fig, (14, 50, 160, 102), wm, hm)  # deixa lugar para a cota H antes do gráfico
    sec.band(0, hm, PLANE)
    x1, x2, yc = m + max(ww, d) / 2, m + max(ww, d) / 2 + s, hm / 2
    for x in (x1, x2):
        _ellipse(fig, sec.x(x), sec.y(yc), ww * sec.s / 2, hh * sec.s / 2, AIR)
    for x in (x1, x2):
        fig.circle(sec.x(x), sec.y(yc), max(d * sec.s / 2, 1.5), COPPER, COPPER_DARK)
    sec.hdim(x1, x2, 0, f"S {L(s)}", True, 6)
    sec.hdim(x1 - ww / 2, x1 + ww / 2, hm, f"W {L(ww)}", False, 6)
    sec.vdim(wm, yc - hh / 2, yc + hh / 2, f"H {L(hh)}", True, 6)
    fig.text(14, 18, tr("vista de cima · broca {d}", d=L(d)), INK, 11, "start", True)
    # vista lateral (fora de escala): o trecho abaixo da camada de saída é o stub
    stub = float(_row(rows, "Comprimento máx. do stub").split()[0]) / (MIL_TO_MM if metric else 1)
    by, bh, vx = 222, 52, 110
    fig.rect(14, by, 196, bh, DIELECTRIC, DIELECTRIC_EDGE)
    fig.rect(vx - 4, by, 8, bh, COPPER, COPPER_DARK)
    fig.rect(vx - 4, by + bh * 0.4, 8, bh * 0.6, ACCENT, None)
    fig.line([(20, by - 2), (vx, by - 2)], COPPER_DARK, 3)
    fig.line([(vx, by + bh * 0.4), (204, by + bh * 0.4)], COPPER_DARK, 3)
    fig.dim(vx + 14, by + bh * 0.4, vx + 14, by + bh, f"stub ≤ {L(stub)}", -1, ACCENT, 10)
    fig.text(14, by - 10, tr("vista lateral (fora de escala)"), MUTED, 10)
    zd = _row(rows, "Zdiff")
    fig.text(14, 196, tr("Zdiff {zd} · alvo {z0} Ω", zd=zd, z0=f"{v['z0']:g}"), INK, 10)
    fig.note(tr("Simonovich · Er {er} · anisotropia {an} %", er=f"{o.substrate_er:g}", an=f"{v['an']:g}"))
    b = v["baud"]
    if b <= 0:
        return fig
    k = MIL_TO_MM if metric else 1
    xs = [b * (0.4 + 2.6 * i / 40) for i in range(41)]
    plot(fig, (268, 40, 158, 196), [("", [(x, stub * k * b / x) for x in xs], SERIES[0])],
         xlabel=tr("taxa (GBaud)"), ylabel=tr("stub máximo ({unit})", unit="mm" if metric else "mil"),
         markers=[(b, stub * k, L(stub), ACCENT)], xlim=(xs[0], xs[-1]))
    return fig


FIGURES = {
    "Fusão": _fusing,
    "Espaçamento": _spacing,
    "Térmico": _thermal,
    "Fios AWG": _wire,
    "Via": _via,
    "Vias diferenciais / stub": _diff_via,
}
