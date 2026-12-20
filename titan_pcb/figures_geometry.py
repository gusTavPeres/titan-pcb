"""Figuras das páginas de geometria: padstack (pads, lands, condutor entre pads,
canto a canto) e indutor planar. Vistas de cima em escala real, em mil."""

from __future__ import annotations

import math

from . import padstack, planar_inductor
from .constants import MIL_TO_MM
from .drawing import ACCENT, AIR, COPPER, COPPER_DARK, DIELECTRIC, DIELECTRIC_EDGE, DIM, GOOD, INK, MUTED, PLANE, Figure
from .figures import W, Section, _headline, length_label
from .i18n import tr


def _forms():
    from . import forms  # ponytail: forms importa as figuras; import tardio evita o ciclo
    return forms

TRACE = "#e3a86b"  # trilha clara, para separar do pad
PIN = "#9aa3ad"


def _tw(s: str, size: float) -> float:
    """Largura aproximada do texto (sans-serif)."""
    return 0.56 * size * len(s)


def _ring_circle(sec: Section, cx, cy, d_mil, min_px=0.0, **kw):
    sec.fig.circle(sec.x(cx), sec.y(cy), max(d_mil * sec.s / 2, min_px), **kw)


def _label(fig: Figure, x, y, s, color=DIM, size=11, anchor="middle", bold=False):
    """Texto com fundo branco: as linhas de chamada que passam por trás não cortam o rótulo."""
    w = _tw(s, size) + 4
    x0 = x - w / 2 if anchor == "middle" else x - w if anchor == "end" else x - 2
    fig.rect(x0, y - size * 0.85, w, size * 1.1, AIR)
    fig.text(x, y, s, color, size, anchor, bold)


def _hdim_px(fig: Figure, x1, x2, y, label, ext_from=None):
    """Cota horizontal com texto acima; ext_from = y de onde descem as linhas de chamada."""
    for x in (x1, x2):
        fig.line([(x, (ext_from if ext_from is not None else y - 4)), (x, y + 4)], DIM, 0.8)
    fig.dim(x1, y, x2, y, "", -1)
    if label:
        _label(fig, (x1 + x2) / 2, y - 4, label)


# ---------------------------------------------------------------- pad passante
def _pad_through(v, o, rows):
    metric = o.units == "metric"
    L = lambda mil: length_label(mil, metric)  # noqa: E731
    plated = v["style"] == "metalizado"
    hole = padstack.HOLE_TYPES[v["type"]] or v["hole"]
    if padstack.HOLE_TYPES[v["type"]] is not None:
        plated = False
    r = padstack.thru_hole_pad(v["hole"], v["ring"], v["iso"], plated=plated, hole_type=v["type"])
    pad, plane = r["internal_signal_pad"], r["internal_plane_pad"]
    fig = Figure(W, 320)
    size = max(plane, pad, hole) * 1.18
    boxes = [(14, 50, 200, 160), (226, 50, 200, 160)]
    left, right = (Section(fig, b, size, size) for b in boxes)
    c = size / 2

    # vista da camada (externa ou sinal interno): pad e furo
    fig.text(114, 42, tr("camada externa" if plated else "sinal interno"), INK, 11, "middle", True)
    _ring_circle(left, c, c, pad, 1.5, fill=COPPER, stroke=COPPER_DARK)
    _ring_circle(left, c, c, hole, 1.5, fill=AIR, stroke=INK if plated else MUTED, width=1.0)
    # plano interno: isolação (e alívio térmico se metalizado)
    fig.text(326, 42, tr("plano interno: alívio térmico" if plated else "plano interno: isolação"), INK, 11, "middle", True)
    right.box(0, 0, size, size, PLANE)
    _ring_circle(right, c, c, plane, 1.5, fill=DIELECTRIC, stroke=DIELECTRIC_EDGE)
    if plated:
        sw, od = r["spoke_width"], r["thermal_outer_diameter"]
        right.box(c - sw / 2, c - od / 2, sw, od, PLANE)  # 4 raios (spokes)
        right.box(c - od / 2, c - sw / 2, od, sw, PLANE)
        _ring_circle(right, c, c, r["thermal_inner_diameter"], 1.5, fill=PLANE)
    _ring_circle(right, c, c, hole, 1.5, fill=AIR, stroke=INK if plated else MUTED, width=1.0)

    # cotas empilhadas embaixo de cada vista
    yb = boxes[0][1] + boxes[0][3]
    dims_l = [(hole, tr("furo Ø{d}", d=L(hole))), (pad, tr("pad Ø{d}", d=L(pad)))]
    if plated:
        dims_r = [(r["thermal_inner_diameter"], tr("Ø interno {d}", d=L(r["thermal_inner_diameter"]))),
                  (r["thermal_outer_diameter"], tr("Ø externo {d}", d=L(r["thermal_outer_diameter"])))]
    else:
        dims_r = [(plane, tr("isolação Ø{d}", d=L(plane)))]
    for sec, dims in ((left, dims_l), (right, dims_r)):
        for k, (d, label) in enumerate(dims):
            y = yb + 20 + 26 * k
            _hdim_px(fig, sec.x(c - d / 2), sec.x(c + d / 2), y, label, sec.y(c))
    if plated:  # largura do raio: cota no raio de baixo
        sw = r["spoke_width"]
        y = yb + 20 + 26 * 2
        fig.text(right.x(c), y, tr("raio (spoke) {w} × 4", w=L(sw)), DIM, 11, "middle")
        fig.line([(right.x(c - sw / 2), right.y(c + r["thermal_outer_diameter"] / 2)),
                  (right.x(c - sw / 2), y - 12)], DIM, 0.8, (2, 2))
        fig.line([(right.x(c + sw / 2), right.y(c + r["thermal_outer_diameter"] / 2)),
                  (right.x(c + sw / 2), y - 12)], DIM, 0.8, (2, 2))
    fig.text(8, 18, tr("metalizado" if plated else "não metalizado") + (f" · {v['type']}" if v["type"] != "Custom" else ""),
             INK, 12, "start", True)
    _headline(fig, tr("pad Ø{d}", d=L(r["external_layer_pad"])) if plated else tr("isolação Ø{d}", d=L(plane)))
    fig.note(tr("vista de cima em escala · anel {ring} · isolação {iso}", ring=L(v["ring"]), iso=L(v["iso"])) if plated
             else tr("vista de cima em escala · na camada externa o NP fica só com o furo"))
    return fig


# --------------------------------------------------------------------- land BGA
def _bga_land(v, o, rows):
    r = padstack.bga_land(float(v["ball"]))
    ball, nom, lo, hi = r["ball_mm"], r["land_mm"], r["land_min_mm"], r["land_max_mm"]
    fig = Figure(W, 300)
    # mm -> mil só para usar Section; as cotas ficam em mm (a página é em mm)
    mm = lambda x: x / MIL_TO_MM  # noqa: E731
    size = mm(ball) * 1.25
    side = Section(fig, (14, 50, 190, 140), size, mm(ball) * 1.45)
    top = Section(fig, (226, 50, 200, 140), size, size)
    c = size / 2

    # corte: esfera refundida molhando o land inteiro, sobre a placa
    fig.text(109, 42, tr("de lado"), INK, 11, "middle", True)
    R, land_t = mm(ball) / 2, mm(0.035)
    land_y = mm(ball) * 1.12  # topo do land
    cy = land_y - math.sqrt(max(R * R - (mm(nom) / 2) ** 2, 0))
    _ring_circle(side, c, cy, 2 * R, fill="#d9dde2", stroke=MUTED, width=1.0)
    side.box(0, land_y + land_t, size, mm(ball) * 1.45 - land_y - land_t, DIELECTRIC, DIELECTRIC_EDGE)
    side.box(c - mm(nom) / 2, land_y, mm(nom), land_t, COPPER, COPPER_DARK, 2)
    fig.text(side.x(c), side.y(cy) + 4, tr("esfera"), MUTED, 10, "middle")

    # vista de cima: projeção da esfera, faixa mín–máx do land e o nominal
    fig.text(326, 42, tr("de cima"), INK, 11, "middle", True)
    _ring_circle(top, c, c, mm(ball), fill=None, stroke=MUTED, width=1.0)
    _ring_circle(top, c, c, mm(hi), fill="#efc9a0", stroke=COPPER_DARK, width=0.8)
    _ring_circle(top, c, c, mm(nom), fill=COPPER, stroke=None)
    _ring_circle(top, c, c, mm(lo), fill=None, stroke=COPPER_DARK, width=0.8)
    fig.line([(top.x(c - mm(ball) / 2), top.y(c)), (top.x(c + mm(ball) / 2), top.y(c))], MUTED, 0.6, (3, 3))

    yb = 196
    dims = [(ball, tr("esfera Ø{d} mm", d=f"{ball:.2f}")), (hi, tr("land máx Ø{d} mm", d=f"{hi:.2f}")),
            (lo, tr("land mín Ø{d} mm", d=f"{lo:.2f}"))]
    for k, (d, label) in enumerate(dims):
        y = yb + 22 + 24 * k
        _hdim_px(fig, top.x(c - mm(d) / 2), top.x(c + mm(d) / 2), y, label, top.y(c))
    fig.text(14, yb + 22, tr("esfera Ø{d} mm", d=f"{ball:.2f}"), MUTED, 11)
    fig.text(14, yb + 42, tr("land nominal Ø{d} mm", d=f"{nom:.2f}"), COPPER_DARK, 11, "start", True)
    fig.text(14, yb + 60, tr("variação {lo} a {hi} mm", lo=f"{lo:.2f}", hi=f"{hi:.2f}"), INK, 11)
    fig.text(14, yb + 78, tr("land/esfera = {pct}", pct=f"{nom / ball:.0%}"), MUTED, 11)
    fig.text(8, 18, tr("BGA · esfera {d} mm", d=f"{ball:.2f}"), INK, 12, "start", True)
    _headline(fig, f"land Ø{nom:.2f} mm")
    fig.note(tr("em escala · a IPC-7351A usa o maior valor da faixa"))
    return fig


# ------------------------------------------------------- condutor entre pads
def _between(v, o, *, pad, hole, width, n, title, headline, ok, lines, pad_ok=None):
    """Dois pads a `d` de centro a centro com n condutores entre eles, espaçamento S em volta.

    pad/width podem ser <= 0 (não cabe): a cadeia S|W|S continua coerente com a distância.
    """
    metric = o.units == "metric"
    L = lambda mil: length_label(mil, metric)  # noqa: E731
    d, s = v["d"], v["s"]
    fig = Figure(W, 270)
    pad_ok = ok if pad_ok is None else pad_ok
    pd = max(abs(pad), hole or 0)  # pad < 0: a cadeia S|W|S passa dos centros, cabe na largura
    w_draw = max(width, 0)
    margin = max(pd * 0.25, d * 0.12)
    wm = d + pd + 2 * margin
    hm = max(pd * 1.5, d * 0.35)
    sec = Section(fig, (16, 46, W - 32, 140), wm, hm)
    c1, c2, cy = margin + pd / 2, margin + pd / 2 + d, hm / 2
    # condutores na vertical, atravessando a área
    x = c1 + pad / 2 + s
    edges = [c1 + pad / 2]
    for k in range(n):
        if w_draw > 0:
            fig.rect(sec.x(x), sec.y(0), max(w_draw * sec.s, 1.5), hm * sec.s, TRACE, COPPER_DARK, 0.8)
        edges += [x, x + width]
        x += width + s
    edges.append(x)
    for cx in (c1, c2):
        if pad > 0:
            _ring_circle(sec, cx, cy, pad, fill=COPPER if pad_ok else "#e9b6bd",
                         stroke=COPPER_DARK if pad_ok else ACCENT, width=1.0 if pad_ok else 1.6)
        if hole:
            _ring_circle(sec, cx, cy, hole, 1.5, fill=AIR, stroke=INK, width=1.0)
            _ring_circle(sec, cx, cy, hole + 2 * v["ar"], fill=None, stroke=ACCENT, width=0.8)
            fig.line([(sec.x(cx), sec.y(cy) - 2), (sec.x(cx), sec.y(cy) + 2)], INK, 0.6)
        elif pad <= 0:
            fig.line([(sec.x(cx) - 4, sec.y(cy)), (sec.x(cx) + 4, sec.y(cy))], INK, 0.8)
            fig.line([(sec.x(cx), sec.y(cy) - 4), (sec.x(cx), sec.y(cy) + 4)], INK, 0.8)
    if hole and pad > 0 and pad < hole:  # pad menor que o furo: mostra o contorno mesmo assim
        for cx in (c1, c2):
            _ring_circle(sec, cx, cy, pad, fill=None, stroke=ACCENT, width=1.6)
    # distância centro a centro em cima
    y_top = sec.y(0) - 10
    _hdim_px(fig, sec.x(c1), sec.x(c2), y_top, tr("distância {d}", d=L(d)), sec.y(cy))
    # cadeia S | W | S embaixo (só se a largura existe)
    y_ch = sec.y(hm) + 16
    if w_draw > 0:
        names = ["S", "W"] * n + ["S"]
        for k, name in enumerate(names):
            a, b = sec.x(edges[k]), sec.x(edges[k + 1])
            for xx in (a, b):
                fig.line([(xx, sec.y(hm) + 2), (xx, y_ch + 4)], DIM, 0.6)
            if b - a < 8:  # estreito demais para setas e letra (os valores estão no texto)
                continue
            fig.arrow((a + b) / 2, y_ch, a, y_ch, DIM, 1.0, 4)
            fig.arrow((a + b) / 2, y_ch, b, y_ch, DIM, 1.0, 4)
            if b - a >= 9:
                fig.text((a + b) / 2, y_ch + 13, name, DIM, 11, "middle", True)
    a, b = sec.x(c1 - pad / 2), sec.x(c1 + pad / 2)
    if b - a >= 8:  # diâmetro do pad embaixo do pad da esquerda
        fig.dim(a, y_ch, b, y_ch, "", -1)
        label = f"Ø{L(pad)}"
        if b - a > _tw(label, 11) + 6:  # senão o valor fica só no destaque
            fig.text((a + b) / 2, y_ch + 13, label, COPPER_DARK if pad_ok else ACCENT, 11, "middle", True)
    fig.text(8, 18, title, INK, 12, "start", True)
    _headline(fig, headline, ACCENT if not ok else GOOD)
    for k, (text, color) in enumerate(lines):
        fig.text(8, 234 + 15 * k, text, color, 11, "start", k == 0)
    return fig


def _between_th(v, o, rows):
    metric = o.units == "metric"
    L = lambda mil: length_label(mil, metric)  # noqa: E731
    n = int(v["n"])
    fn = padstack.conductor_between_th_pads if n == 1 else padstack.two_conductors_between_th_pads
    r = fn(v["d"], v["w"], v["s"], v["hole"], v["ar"])
    pad, ring, ok = r["max_pad_diameter"], r["annular_ring"], r["ring_ok"]
    ring_txt = tr("anel resultante {ring} ≥ mínimo {min}" if ok else "anel resultante {ring} < mínimo {min}: não serve",
                  ring=L(ring), min=L(v["ar"]))
    return _between(v, o, pad=pad, hole=v["hole"], width=v["w"], n=n,
                    title=tr("{n} condutores entre pads TH" if n > 1 else "{n} condutor entre pads TH", n=n),
                    headline=tr("pad máx Ø{d}", d=L(pad)) if pad > 0 else tr("não cabe pad"), ok=ok,
                    lines=[(ring_txt, GOOD if ok else ACCENT),
                           (tr("S {s} · W {w} · furo {hole}", s=L(v["s"]), w=L(v["w"]), hole=L(v["hole"])), MUTED),
                           (tr("círculo vermelho = furo + 2 × anel mínimo"), MUTED)])


def _between_bga(v, o, rows):
    metric = o.units == "metric"
    L = lambda mil: length_label(mil, metric)  # noqa: E731
    n = int(v["n"])
    fn = padstack.conductor_between_bga_pads if n == 1 else padstack.two_conductors_between_bga_pads
    w = fn(v["d"], v["land"], v["s"])["max_conductor_width"]
    ok = w > 0
    first = (tr("largura máxima {w} por condutor" if n > 1 else "largura máxima {w}", w=L(w)) if ok else
             tr("não cabe: distância ≤ land + {k}·S", k=n + 1))
    return _between(v, o, pad=v["land"], hole=None, width=w, n=n,
                    title=tr("{n} condutores entre lands BGA" if n > 1 else "{n} condutor entre lands BGA", n=n),
                    headline=tr("W máx {w}", w=L(w)) if ok else tr("não cabe"), ok=ok, pad_ok=True,
                    lines=[(first, GOOD if ok else ACCENT), (f"land {L(v['land'])} · S {L(v['s'])}", MUTED)])


# ----------------------------------------------------------------- canto a canto
def _corner(v, o, rows):
    metric = o.units == "metric"
    L = lambda mil: length_label(mil, metric)  # noqa: E731
    a, b = v["a"], v["b"]
    r = padstack.corner_to_corner(a, b)
    diag, dmin, dmax = r["diagonal"], r["min_drill"], r["max_drill"]
    fig = Figure(W, 290)
    size = dmax * 1.45
    sec = Section(fig, (14, 28, 270, 232), size, size)
    c = size / 2
    _ring_circle(sec, c, c, dmax, fill="#f6e3e5", stroke=ACCENT, width=1.2)
    _ring_circle(sec, c, c, dmin, fill=AIR, stroke=GOOD, width=1.4)
    fig.rect(sec.x(c - a / 2), sec.y(c - b / 2), max(a * sec.s, 1), max(b * sec.s, 1), PIN, INK, 1.0)
    x1, y1, x2, y2 = sec.x(c - a / 2), sec.y(c + b / 2), sec.x(c + a / 2), sec.y(c - b / 2)
    fig.line([(x1, y1), (x2, y2)], ACCENT, 1.6)
    for x, y in ((x1, y1), (x2, y2)):
        fig.circle(x, y, 2.5, ACCENT)
    # a embaixo e b à esquerda, fora dos círculos
    yd = sec.y(c + dmax / 2) + 18
    _hdim_px(fig, x1, x2, yd, "", y1)
    fig.text((x1 + x2) / 2, yd + 14, f"a {L(a)}", DIM, 11, "middle")
    xd = sec.x(c - dmax / 2) - 10
    for y in (y1, y2):
        fig.line([(x1, y), (xd - 4, y)], DIM, 0.8)
    fig.dim(xd, y2, xd, y1, "")
    fig.text(xd - 4, (y1 + y2) / 2 - 8, "b", DIM, 11, "end")
    fig.text(xd - 4, (y1 + y2) / 2 + 6, L(b), DIM, 10, "end")
    # legenda à direita
    x = 300
    fig.text(x, 64, "diagonal", INK, 11)
    fig.text(x, 80, L(diag), ACCENT, 13, "start", True)
    fig.circle(x + 5, 112, 5, AIR, GOOD, 1.4)
    fig.text(x + 16, 116, tr("broca mínima"), INK, 11)
    fig.text(x + 16, 131, L(dmin * 1.0), GOOD, 12, "start", True)
    fig.circle(x + 5, 160, 5, "#f6e3e5", ACCENT, 1.2)
    fig.text(x + 16, 164, tr("broca máxima"), INK, 11)
    fig.text(x + 16, 179, L(dmax), ACCENT, 12, "start", True)
    fig.text(x, 212, tr("folga no canto"), MUTED, 11)
    fig.text(x, 227, tr("{lo} a {hi}", lo=L((dmin - diag) / 2), hi=L((dmax - diag) / 2)), MUTED, 11)
    fig.text(8, 18, tr("pino {a} × {b}", a=L(a), b=L(b)), INK, 12, "start", True)
    _headline(fig, tr("broca {lo} a {hi}", lo=L(dmin), hi=L(dmax)))
    fig.note(tr("vista de cima em escala · broca = diagonal + 2 a 11 mil"))
    return fig


# ---------------------------------------------------------------- indutor planar
_SIDES = {"square": 4, "hexagonal": 6, "octagonal": 8, "circular": 64}


def _spiral(n_turns: int, sides: int, h0: float, pitch: float) -> list[tuple[float, float]]:
    """Linha de centro da espiral (centro em 0,0, y para baixo, sentido horário).

    O apótema cai `pitch` de uma vez a cada volta, num lado só (o "degrau" do
    layout real); assim os Ø externo e interno batem com a fórmula. Polígono: lado j
    na reta x·u_j = h_j e cantos nas interseções de lados vizinhos. Circular (muitos
    lados): vértices direto no raio, e o degrau vira um segmento inclinado.
    """
    def angle(j):
        return -math.pi / 2 + 2 * math.pi * j / sides

    def apothem(j):
        return h0 - pitch * (max(j, 0) // sides)  # lado antes do primeiro: volta externa

    if sides > 8:
        return [(apothem(i - 1) * math.cos(angle(i)), apothem(i - 1) * math.sin(angle(i)))
                for i in range(n_turns * sides + 1)]
    pts = []
    for j in range(-1, n_turns * sides):
        a1, b1, h1 = math.cos(angle(j)), math.sin(angle(j)), apothem(j)
        a2, b2, h2 = math.cos(angle(j + 1)), math.sin(angle(j + 1)), apothem(j + 1)
        det = a1 * b2 - a2 * b1
        pts.append(((h1 * b2 - h2 * b1) / det, (a1 * h2 - a2 * h1) / det))
    return pts


def _planar(v, o, rows):
    metric = o.units == "metric"
    L = lambda mil: length_label(mil, metric)  # noqa: E731
    n, w, s, dout, shape = int(v["n"]), v["w"], v["s"], v["d"], _forms().SHAPES[v["shape"]]
    r = planar_inductor.planar_inductor(n, w, s, dout, shape=shape)
    din = r["inner_diameter"]
    m = _SIDES[shape]
    fig = Figure(W, 320)
    reach = dout / 2 / math.cos(math.pi / m)  # do centro ao vértice
    size = 2 * reach * 1.04
    sec = Section(fig, (40, 34, 240, 262), size, size)
    c = size / 2
    pts = _spiral(n, m, dout / 2 - w / 2, w + s)
    fig.line([(sec.x(c + x), sec.y(c + y)) for x, y in pts], COPPER, max(w * sec.s, 0.6))
    for x, y in (pts[0], pts[-1]):  # terminais
        fig.circle(sec.x(c + x), sec.y(c + y), min(max(w * sec.s * 0.5, 2.5), 5), COPPER_DARK, AIR, 0.8)
    # Ø externo e interno, de chapa a chapa (topo e base são lados retos em todos os formatos)
    xd = sec.x(c - reach) - 10
    for y in (c - dout / 2, c + dout / 2):
        fig.line([(sec.x(c - 0.25 * dout), sec.y(y)), (xd - 4, sec.y(y))], DIM, 0.6)
    fig.dim(xd, sec.y(c - dout / 2), xd, sec.y(c + dout / 2), "")
    fig.text(xd - 3, sec.y(c) - 4, tr("Ø ext"), DIM, 10, "end")
    if din * sec.s >= 16:  # vão central pequeno demais: o valor fica só na legenda
        fig.dim(sec.x(c), sec.y(c - din / 2), sec.x(c), sec.y(c + din / 2), "", color=ACCENT)
    # legenda à direita
    x = 296
    for k, (label, value, color) in enumerate([
        (tr("espiras"), f"{n}", INK), (tr("largura W"), L(w), INK), (tr("espaçamento S"), L(s), INK),
        (tr("Ø externo"), L(dout), DIM), (tr("Ø interno"), L(din), ACCENT),
        (tr("preenchimento"), f"{r['fill_factor']:.3f}", MUTED),
    ]):
        fig.text(x, 58 + 38 * k, label, MUTED, 10)
        fig.text(x, 73 + 38 * k, value, color, 12, "start", True)
    fig.text(8, 18, tr("espiral {shape}", shape=tr(v["shape"])), INK, 12, "start", True)
    _headline(fig, f"L = {r['inductance_nh']:.4g} nH")
    fig.note(tr("vista de cima em escala · Mohan et al. (1999)"))
    return fig


FIGURES = {
    "Padstack: pad passante": _pad_through,
    "Padstack: land BGA": _bga_land,
    "Padstack: condutor entre pads TH": _between_th,
    "Padstack: condutor entre pads BGA": _between_bga,
    "Padstack: canto a canto": _corner,
    "Indutor planar": _planar,
}
