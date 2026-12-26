"""Uma figura por calculadora: mostra, com os números digitados, o que está sendo calculado.

FIGURES[título da página](valores, opções, resultado) -> drawing.Figure. Os
valores chegam já em mil (como no cálculo); `resultado` é o que a página
calculou (linhas), para a figura não refazer conta pesada. Regras de estilo:
- cortes em escala real (só o cobre ganha espessura mínima visível);
- cotas em azul (DIM) com o valor na unidade escolhida (mil ou mm);
- o número que a página "decide" em destaque (ACCENT) dentro da figura;
- gráficos com o ponto de operação marcado.
"""

from __future__ import annotations

from . import conductor_properties
from .constants import MIL_TO_MM, oz_to_mil
from .i18n import tr
from .drawing import (ACCENT, COPPER, COPPER_DARK, DIELECTRIC, DIELECTRIC_EDGE, DIM, INK, MUTED, PLANE,
                      SERIES, Figure, plot)

W, H = 440, 260  # tamanho nominal das figuras


def length_label(mil: float, metric: bool) -> str:
    value, unit = (mil * MIL_TO_MM, "mm") if metric else (mil, "mil")
    return f"{value:.0f} {unit}" if abs(value) >= 1000 else f"{value:.3g} {unit}"


class Section:
    """Corte transversal em escala: converte mils para a caixa da figura (y para baixo)."""

    def __init__(self, fig: Figure, box, width_mil: float, height_mil: float):
        self.fig = fig
        bx, by, bw, bh = box
        self.s = min(bw / width_mil, bh / height_mil)
        self.x0 = bx + (bw - width_mil * self.s) / 2
        self.y0 = by + (bh - height_mil * self.s) / 2
        self.wm, self.hm = width_mil, height_mil

    def x(self, mil: float) -> float:
        return self.x0 + mil * self.s

    def y(self, mil: float) -> float:
        return self.y0 + mil * self.s

    def band(self, y_mil: float, h_mil: float, fill, stroke=None, min_px=0.0):
        h = max(h_mil * self.s, min_px)
        self.fig.rect(self.x(0), self.y(y_mil), self.wm * self.s, h, fill, stroke)

    def box(self, x_mil, y_mil, w_mil, h_mil, fill, stroke=None, min_px=0.0):
        h = max(h_mil * self.s, min_px)
        self.fig.rect(self.x(x_mil), self.y(y_mil) + h_mil * self.s - h, w_mil * self.s, h, fill, stroke)

    def trapezoid(self, x_mil, y_mil, base_mil, top_mil, t_mil, fill=COPPER, stroke=COPPER_DARK, min_px=3.0):
        """Trilha com etch: base embaixo (y + t), topo em cima, centrados."""
        t_px = max(t_mil * self.s, min_px)
        yb = self.y(y_mil + t_mil)
        cx = self.x(x_mil + base_mil / 2)
        b, tp = base_mil * self.s / 2, top_mil * self.s / 2
        self.fig.polygon([(cx - b, yb), (cx + b, yb), (cx + tp, yb - t_px), (cx - tp, yb - t_px)], fill, stroke)

    def hdim(self, x1, x2, y_mil, label, above=True, dy=10):
        y = self.y(y_mil) + (-dy if above else dy)
        self.fig.line([(self.x(x1), y - 4), (self.x(x1), y + 4)], DIM, 1)
        self.fig.line([(self.x(x2), y - 4), (self.x(x2), y + 4)], DIM, 1)
        self.fig.dim(self.x(x1), y, self.x(x2), y, label, -1 if above else 1)

    def vdim(self, x_mil, y1, y2, label, right=True, dx=8):
        x = self.x(x_mil) + (dx if right else -dx)
        self.fig.dim(x, self.y(y1), x, self.y(y2), label, -1 if right else 1)


def _headline(fig: Figure, text: str, color=ACCENT):
    fig.text(W - 8, 18, text, color, 14, "end", True)


# ---------------------------------------------------------------- impedância
def _impedance(v, o, rows):
    fig = Figure(W, H)
    metric = o.units == "metric"
    L = lambda mil: length_label(mil, metric)  # noqa: E731
    kind, w, h, x = v["tipo"], v["w"], v["h"], v["x"]
    t = o.total_copper_mil if kind == "Microstrip" else oz_to_mil(o.base_copper_oz)
    etch_top = max(w - (t if o.etch_factor == "2:1" else 2 * t if o.etch_factor == "1:1" else 0), w * 0.3)
    plane_t = 1.4
    if kind in ("Microstrip", "Microstrip Embed", "Coplanar Wave"):
        h1 = h  # dielétrico (no Embed, H1 = dielétrico total e H2 = altura do condutor)
        # base da trilha medida do topo do dielétrico: em cima dele, ou H2 acima do plano no Embed
        trace_y = h1 - x if kind == "Microstrip Embed" else 0.0
        side = max(w * 2.2, h * 3) if kind != "Coplanar Wave" else x + w * 1.5
        width = 2 * side + w
        air = max(h * 0.5, t * 6)
        sec = Section(fig, (40, 28, W - 80, H - 60), width, air + h1 + plane_t)
        sec.band(air, h1, DIELECTRIC, DIELECTRIC_EDGE)
        sec.band(air + h1, plane_t, PLANE, None, 3)
        ty = air + trace_y - t
        if kind == "Coplanar Wave":  # terras coplanares a G das bordas
            sec.box(0, air - t, side - x, t, COPPER, COPPER_DARK, 3)
            sec.box(side + w + x, air - t, side - x, t, COPPER, COPPER_DARK, 3)
            sec.hdim(side - x, side, air - t, f"G {L(x)}", True, 14)
        sec.trapezoid(side, ty, w, etch_top, t)
        sec.hdim(side, side + w, ty, f"W {L(w)}", True, 12)
        sec.vdim(side + w + max(w, h) * 0.6, air, air + h1, f"H {L(h1)}")
        if kind == "Microstrip Embed":
            sec.vdim(side - max(w, h) * 0.6, ty + t, air + h1, f"H2 {L(x)}", right=False)
    else:  # striplines
        if kind == "Stripline":
            below, above, c = h, h, 0.0
        elif kind == "Stripline Asym":
            below, above, c = h, x, 0.0
        else:  # Dual: duas camadas de sinal, H até cada plano e C entre elas
            below, above, c = h, h, x
        total = below + above + t + (c + t if c else 0)
        side = max(w * 2.2, total * 0.9)
        width = 2 * side + w
        sec = Section(fig, (40, 28, W - 80, H - 60), width, total + 2 * plane_t)
        sec.band(0, plane_t, PLANE, None, 3)
        sec.band(plane_t, total, DIELECTRIC, DIELECTRIC_EDGE)
        sec.band(plane_t + total, plane_t, PLANE, None, 3)
        ty = plane_t + above
        sec.trapezoid(side, ty, w, etch_top, t)
        if c:
            sec.trapezoid(side, ty + t + c, w, etch_top, t, "#e3a86b")
            sec.vdim(side - max(w, 3), ty + t, ty + t + c, f"C {L(c)}", right=False)
        sec.hdim(side, side + w, ty, f"W {L(w)}", True, 10)
        sec.vdim(side + w + w * 0.4, plane_t, ty, f"{'H2' if kind == 'Stripline Asym' else 'H'} {L(above)}")
        bottom = ty + t + (c + t if c else 0)
        sec.vdim(side + w + w * 0.4, bottom, plane_t + total, f"{'H1' if kind == 'Stripline Asym' else 'H'} {L(below)}")
    fig.text(8, 18, kind, INK, 12, "start", True)
    zo = next((b for a, b in rows if a == "Zo"), "")
    _headline(fig, f"Zo = {zo}")
    fig.note(tr("Er {er} · cobre {t} (em escala; o cobre tem espessura mínima visível)", er=f"{o.substrate_er:g}", t=L(t)))
    return fig


# ----------------------------------------------------------------- crosstalk
def _crosstalk(v, o, rows):
    """Corte do par + NEXT/FEXT no tempo (usa o resultado guardado pela página)."""
    from .forms import last_crosstalk

    r = last_crosstalk()
    if r is None:
        return None
    fig = Figure(W, 330)
    metric = o.units == "metric"
    L = lambda mil: length_label(mil, metric)  # noqa: E731
    w, s, h, t = v["w"], v["s"], v["h"], r["_t"]
    strip = v["tipo"] == "stripline"
    side = w * 1.5
    width = 2 * side + 2 * w + s
    if strip:
        sec = Section(fig, (12, 30, 150, 110), width, h + 2.8)
        sec.band(0, 1.4, PLANE, None, 3)
        sec.band(1.4, h, DIELECTRIC, DIELECTRIC_EDGE)
        sec.band(1.4 + h, 1.4, PLANE, None, 3)
        ty = 1.4 + (h - t) / 2
    else:
        air = h * 0.8
        sec = Section(fig, (12, 30, 150, 110), width, air + h + 1.4)
        sec.band(air, h, DIELECTRIC, DIELECTRIC_EDGE)
        sec.band(air + h, 1.4, PLANE, None, 3)
        ty = air - t
    sec.trapezoid(side, ty, w, w * 0.85, t, ACCENT, "#8c2232")
    sec.trapezoid(side + w + s, ty, w, w * 0.85, t)
    sec.hdim(side + w, side + w + s, ty + t, f"S {L(s)}", False, 10)
    label_y = sec.y(0) - 6  # acima do corte, fora do plano
    fig.text(sec.x(side + w / 2), label_y, tr("agressora"), ACCENT, 10, "middle")
    fig.text(sec.x(side + 1.5 * w + s), label_y, tr("vítima"), COPPER_DARK, 10, "middle")
    fig.text(12, 18, f"{v['tipo']} · W {L(w)} · H {L(h)}", INK, 11, "start", True)
    fig.text(12, 168, tr("Zpar {even} Ω · Zímpar {odd} Ω", even=f"{r['z_even']:.1f}", odd=f"{r['z_odd']:.1f}"), MUTED, 10)
    fig.text(12, 182, f"Kb {r['kb']:.3f} · Kf {r['kf']:+.3f}", MUTED, 10)
    if "lossy_next_v" in r:
        fig.text(12, 196, tr("com perdas e dispersão"), MUTED, 10)
    tn, near, far = r["t_ns"], r["near_v"], r["far_v"]
    pn = max(range(len(near)), key=lambda i: abs(near[i]))
    pf = max(range(len(far)), key=lambda i: abs(far[i]))
    peak = max(abs(near[pn]), abs(far[pf]), 1e-12)
    busy = [tn[i] for i in range(len(tn)) if abs(near[i]) > 0.02 * peak or abs(far[i]) > 0.02 * peak]
    t_end = min(tn[-1], (max(busy) if busy else tn[-1]) * 1.4 + 0.05)  # corta a cauda já acomodada
    keep = [i for i in range(len(tn)) if tn[i] <= t_end]
    series = [(tr("NEXT (perto)"), [(tn[i], near[i]) for i in keep], SERIES[1]),
              (tr("FEXT (longe)"), [(tn[i], far[i]) for i in keep], SERIES[0])]
    markers = [(tn[pn], near[pn], f"{near[pn]:+.3f} V", SERIES[1])]
    if abs(far[pf]) > 1e-4 * max(abs(v["v"]), 1e-9):  # stripline: FEXT ~ 0, sem marcador
        markers.append((tn[pf], far[pf], f"{far[pf]:+.3f} V", SERIES[0]))
    plot(fig, (215, 42, 210, 228), series, xlabel=tr("tempo (ns)"), ylabel=tr("tensão na vítima (V)"),
         markers=markers, hlines=[(0, "", MUTED)], xlim=(0, t_end))
    return fig


# ------------------------------------------------------- propriedades do condutor
def _conductor(v, o, rows):
    fig = Figure(W, 270)
    metric = o.units == "metric"
    L = lambda mil: length_label(mil, metric)  # noqa: E731
    internal = v["layer"] == "interna"
    t = oz_to_mil(o.base_copper_oz) + (0 if internal else oz_to_mil(o.plating_oz))
    method = {"2152_mod": "ipc2152_mod", "2152": "ipc2152", "2221": "ipc2221"}[o.ipc_version]
    common = dict(method=method, internal=internal, base_copper_oz=o.base_copper_oz, plating_oz=o.plating_oz,
                  etch_factor=o.etch_factor, temp_rise_c=o.temp_rise_c, ambient_c=o.ambient_temp_c,
                  material_tg_c=o.substrate_tg, freq_mhz=v["f"], pcb_thickness_mil=v["pcb"],
                  plane={"não": None, "0.5oz / 1oz": "1oz", "2oz": "2oz"}[v["plane"]],
                  plane_distance_mil=v["dist"], parallel_count=v["n"], material=o.material)
    if v["solve"] == "largura":
        value = next((b for a, b in rows if a == tr("Largura da base (layout)")), "")
        width = float(value.split()[0]) / (MIL_TO_MM if metric else 1) if value else v["w"]
    else:
        width = v["w"]
    # corte: trapézio do etch sobre o dielétrico
    top = width - (t if o.etch_factor == "2:1" else 2 * t if o.etch_factor == "1:1" else 0)
    sec = Section(fig, (14, 40, 150, 90), max(width * 1.6, t * 8), max(t * 3.5, width * 0.35))
    base_y = sec.hm * 0.7
    sec.band(base_y, sec.hm - base_y, DIELECTRIC, DIELECTRIC_EDGE)
    sec.trapezoid(sec.wm / 2 - width / 2, base_y - t, width, max(top, width * 0.2), t, min_px=6)
    fig.text(14, 18, tr("{layer} · cobre {t} · etch {etch}", layer=tr("interna" if internal else "externa"), t=L(t), etch=tr("nenhum") if o.etch_factor == "none" else o.etch_factor), INK, 11, "start", True)
    fig.text(89, 150, tr("largura {w}", w=L(width)), DIM, 11, "middle")
    # curva corrente × largura com o ponto calculado
    widths = [max(t * 1.05, width * k / 20) for k in range(1, 41)]
    pts = []
    for wd in widths:
        try:
            pts.append((wd * (MIL_TO_MM if metric else 1), conductor_properties.conductor_properties(wd, v["l"], **common)["current_a"]))
        except ValueError:
            pass
    try:
        here = conductor_properties.conductor_properties(width, v["l"], **common)["current_a"]
    except ValueError:
        return fig
    xw = width * (MIL_TO_MM if metric else 1)
    plot(fig, (215, 34, 210, 196), [(f"+{o.temp_rise_c:g} °C", pts, SERIES[0])],
         xlabel=tr("largura ({unit})", unit="mm" if metric else "mil"), ylabel=tr("corrente (A)"),
         markers=[(xw, here, f"{here:.2f} A", ACCENT)])
    norm = {"2152_mod": tr("IPC-2152 c/ modificadores"), "2152": "IPC-2152", "2221": "IPC-2221"}[o.ipc_version]
    fig.note(tr("{norm} · ambiente {amb} °C", norm=norm, amb=f"{o.ambient_temp_c:g}"))
    return fig


FIGURES = {
    "Impedância": _impedance,
    "Crosstalk (NEXT / FEXT)": _crosstalk,
    "Propriedades do condutor": _conductor,
}


# as figuras das outras páginas ficam em módulos por grupo (importados no fim: eles usam os ajudantes daqui)
from . import figures_circuits, figures_geometry, figures_power, figures_si  # noqa: E402

for _group in (figures_si, figures_power, figures_geometry, figures_circuits):
    FIGURES.update(_group.FIGURES)
