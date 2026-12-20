"""Figuras vetoriais simples, sem depender de toolkit, para ilustrar cada calculadora.

Uma figura é uma lista de primitivas em coordenadas próprias (y para baixo,
unidade ~ pixel no tamanho nominal). Os desenhistas (SVG aqui; Tkinter em
gui.py; Toga em titan_pcb_app) só escalam e traçam. Assim o mesmo desenho sai
igual no PC, no celular e no README.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from html import escape

# Paleta comum (cores de PCB reconhecíveis + tinta para cotas e gráficos)
COPPER = "#c8792e"
COPPER_DARK = "#8f5016"
DIELECTRIC = "#cfe3c3"
DIELECTRIC_EDGE = "#7fa36b"
PLANE = "#b0662a"
SOLDERMASK = "#2f7d4a"
AIR = "#ffffff"
INK = "#1f2328"
MUTED = "#6e7781"
GRID = "#e4e7eb"
DIM = "#1f5fa8"
ACCENT = "#d1495b"
GOOD = "#2e8b57"
SERIES = ("#1f5fa8", "#d1495b", "#e09f3e", "#2e8b57", "#7b4fa0")


@dataclass
class Figure:
    width: float = 440
    height: float = 260
    items: list[tuple] = field(default_factory=list)

    # ------------------------------------------------------------ primitivas
    def rect(self, x, y, w, h, fill=None, stroke=None, width=1.0):
        self.items.append(("rect", x, y, w, h, fill, stroke, width))

    def polygon(self, points, fill=None, stroke=None, width=1.0):
        self.items.append(("poly", tuple(points), fill, stroke, width))

    def line(self, points, color=INK, width=1.0, dash=None):
        self.items.append(("line", tuple(points), color, width, dash))

    def circle(self, cx, cy, r, fill=None, stroke=None, width=1.0):
        self.items.append(("circle", cx, cy, r, fill, stroke, width))

    def text(self, x, y, s, color=INK, size=12, anchor="start", bold=False):
        """anchor: start | middle | end; y é a linha de base. Texto vazio é ignorado
        (o measure_text da Toga quebra com string vazia)."""
        if str(s).strip():
            self.items.append(("text", x, y, str(s), color, size, anchor, bold))

    # ------------------------------------------------------------- compostas
    def arrow(self, x1, y1, x2, y2, color=DIM, width=1.2, head=6):
        self.line([(x1, y1), (x2, y2)], color, width)
        a = math.atan2(y2 - y1, x2 - x1)
        for s in (-1, 1):
            self.line([(x2, y2), (x2 - head * math.cos(a + s * 0.45), y2 - head * math.sin(a + s * 0.45))], color, width)

    def dim(self, x1, y1, x2, y2, label, side=-1, color=DIM, size=11, gap=4):
        """Cota com setas nas duas pontas e o texto no meio (side: lado do texto)."""
        if (x1, y1) == (x2, y2):
            return
        self.arrow((x1 + x2) / 2, (y1 + y2) / 2, x1, y1, color, 1.0, 5)
        self.arrow((x1 + x2) / 2, (y1 + y2) / 2, x2, y2, color, 1.0, 5)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if abs(y2 - y1) > abs(x2 - x1):  # vertical: texto ao lado
            self.text(mx + side * -gap * 1.5, my + size / 3, label, color, size, "start" if side < 0 else "end")
        else:
            self.text(mx, my + (-gap if side < 0 else size + gap), label, color, size, "middle")

    def note(self, s, color=MUTED, size=11):
        """Legenda no rodapé."""
        self.text(8, self.height - 6, s, color, size)

    # ----------------------------------------------------------------- saída
    def to_svg(self) -> str:
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width:g}" height="{self.height:g}" '
               f'viewBox="0 0 {self.width:g} {self.height:g}" font-family="sans-serif">',
               f'<rect width="100%" height="100%" fill="{AIR}"/>']
        for it in self.items:
            kind = it[0]
            if kind == "rect":
                _, x, y, w, h, fill, stroke, width = it
                out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
                           f'fill="{fill or "none"}" stroke="{stroke or "none"}" stroke-width="{width:g}"/>')
            elif kind == "poly":
                _, pts, fill, stroke, width = it
                p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
                out.append(f'<polygon points="{p}" fill="{fill or "none"}" stroke="{stroke or "none"}" stroke-width="{width:g}"/>')
            elif kind == "line":
                _, pts, color, width, dash = it
                p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
                d = f' stroke-dasharray="{",".join(f"{v:g}" for v in dash)}"' if dash else ""
                out.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{width:g}"{d}/>')
            elif kind == "circle":
                _, cx, cy, r, fill, stroke, width = it
                out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill or "none"}" '
                           f'stroke="{stroke or "none"}" stroke-width="{width:g}"/>')
            elif kind == "text":
                _, x, y, s, color, size, anchor, bold = it
                w = ' font-weight="bold"' if bold else ""
                out.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-size="{size:g}" '
                           f'text-anchor="{anchor}"{w}>{escape(s)}</text>')
        out.append("</svg>")
        return "\n".join(out)


# ----------------------------------------------------------------- gráficos
def nice_ticks(lo: float, hi: float, n: int = 5) -> list[float]:
    """Marcas 'redondas' (1, 2, 5 × 10^k) cobrindo [lo, hi]."""
    if not (math.isfinite(lo) and math.isfinite(hi)) or hi <= lo:
        return [lo]
    raw = (hi - lo) / max(n, 1)
    mag = 10 ** math.floor(math.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    start = math.ceil(lo / step - 1e-9) * step
    out, v = [], start
    while v <= hi + 1e-9 * step:
        out.append(round(v, 12))
        v += step
    return out


def fmt_tick(v: float) -> str:
    """Rótulo curto e sem ambiguidade: 12500 → 12.5k, 2e6 → 2M, 0.0005 → 500µ, 3e-12 → 3p."""
    if v == 0:
        return "0"
    a = abs(v)
    if 1e-3 <= a < 1e4:
        return f"{v:.4g}"
    for factor, suffix in ((1e12, "T"), (1e9, "G"), (1e6, "M"), (1e3, "k"),
                           (1e-3, "m"), (1e-6, "µ"), (1e-9, "n"), (1e-12, "p"), (1e-15, "f")):
        if a >= factor:
            return f"{v / factor:.4g}{suffix}"
    return f"{v:.1e}"


def plot(fig: Figure, box, series, *, xlabel="", ylabel="", xlog=False, ylog=False,
         xlim=None, ylim=None, markers=(), hlines=(), vlines=(), legend=True):
    """Gráfico de linhas dentro de box=(x, y, w, h).

    series: [(rótulo, [(x, y), ...], cor)]; markers: [(x, y, rótulo, cor)];
    hlines/vlines: [(valor, rótulo, cor)].
    """
    bx, by, bw, bh = box
    pts = [p for _, s, _ in series for p in s if all(math.isfinite(c) for c in p)]
    xs = [p[0] for p in pts] + [m[0] for m in markers] + [v[0] for v in vlines]
    ys = [p[1] for p in pts] + [m[1] for m in markers] + [h[0] for h in hlines]
    if xlog:
        xs = [x for x in xs if x > 0]
    if ylog:
        ys = [y for y in ys if y > 0]
    if not xs or not ys:
        return
    x0, x1 = xlim or (min(xs), max(xs))
    y0, y1 = ylim or (min(ys), max(ys))
    if x1 <= x0:
        x1 = x0 + (abs(x0) or 1)
    if y1 <= y0:
        y0, y1 = y0 - (abs(y0) or 1) * 0.1, y1 + (abs(y1) or 1) * 0.1
    if not ylim and not ylog:  # margem de 8 %
        pad = (y1 - y0) * 0.08
        y0, y1 = y0 - pad, y1 + pad
    tx = (lambda v: math.log10(v)) if xlog else (lambda v: v)
    ty = (lambda v: math.log10(v)) if ylog else (lambda v: v)
    X0, X1, Y0, Y1 = tx(x0), tx(x1), ty(y0), ty(y1)

    def px(x):
        return bx + (tx(x) - X0) / (X1 - X0) * bw

    def py(y):
        return by + bh - (ty(y) - Y0) / (Y1 - Y0) * bh

    def ok(x, y):
        return (not xlog or x > 0) and (not ylog or y > 0) and math.isfinite(x) and math.isfinite(y)

    # grade e marcas
    def decades(lo, hi):  # no máximo ~6 marcas: pula décadas quando há muitas
        ks = list(range(math.ceil(lo), math.floor(hi) + 1))
        step = max(1, math.ceil(len(ks) / 6))
        return [10.0**k for k in ks if k % step == 0]

    xt = decades(X0, X1) if xlog else nice_ticks(x0, x1)
    yt = decades(Y0, Y1) if ylog else nice_ticks(y0, y1)
    for v in xt:
        fig.line([(px(v), by), (px(v), by + bh)], GRID, 1)
        fig.text(px(v), by + bh + 13, fmt_tick(v), MUTED, 10, "middle")
    for v in yt:
        fig.line([(bx, py(v)), (bx + bw, py(v))], GRID, 1)
        fig.text(bx - 4, py(v) + 3.5, fmt_tick(v), MUTED, 10, "end")
    fig.rect(bx, by, bw, bh, None, MUTED, 1)
    if xlabel:
        fig.text(bx + bw / 2, by + bh + 27, xlabel, INK, 11, "middle")
    if ylabel:
        fig.text(bx, by - 6, ylabel, INK, 11, "start")
    for v, label, color in hlines:
        if ok(x0, v) and y0 <= v <= y1:
            fig.line([(bx, py(v)), (bx + bw, py(v))], color, 1.2, (5, 4))
            if label:
                fig.text(bx + bw - 3, py(v) - 3, label, color, 10, "end")
    for v, label, color in vlines:
        if ok(v, y0) and x0 <= v <= x1:
            fig.line([(px(v), by), (px(v), by + bh)], color, 1.2, (5, 4))
            if label:
                fig.text(px(v) + 3, by + 12, label, color, 10)
    ly = by + 12
    for label, s, color in series:
        seg = [(px(x), py(y)) for x, y in s if ok(x, y) and x0 <= x <= x1]
        seg = [(x, min(max(y, by), by + bh)) for x, y in seg]
        if len(seg) > 1:
            fig.line(seg, color, 2)
        if legend and label:
            fig.line([(bx + bw - 92, ly - 4), (bx + bw - 76, ly - 4)], color, 2)
            fig.text(bx + bw - 72, ly, label, INK, 10)
            ly += 14
    for x, y, label, color in markers:
        if ok(x, y) and x0 <= x <= x1 and y0 <= y <= y1:
            fig.circle(px(x), py(y), 4.5, color, AIR, 1.5)
            if label:
                right = px(x) < bx + bw * 0.7
                fig.text(px(x) + (8 if right else -8), py(y) - 7, label, color, 11, "start" if right else "end", True)
