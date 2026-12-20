"""Figuras das páginas de integridade de sinal: Er efetivo, par diferencial, banda,
comprimento de onda, reatância e PDN. Mesmas regras de estilo de figures.py."""

from __future__ import annotations

import math

from . import reactance, wavelength
from .constants import SPEED_OF_LIGHT, oz_to_mil
from .drawing import (ACCENT, AIR, COPPER, DIELECTRIC, DIELECTRIC_EDGE, DIM, GOOD, INK, MUTED,
                      PLANE, SERIES, Figure, fmt_tick, nice_ticks, plot)
from .er_effective import calc_er_effective
from .figures import W, Section, _headline, length_label
from .i18n import tr

PLANE_T = 1.4  # espessura desenhada dos planos (mil)
OK_FILL, BAD_FILL = "#dcefe2", "#f6dde1"


def _etch_top(w, t, o):
    return max(w - (t if o.etch_factor == "2:1" else 2 * t if o.etch_factor == "1:1" else 0), w * 0.3)


def _unit(m: float, metric: bool):
    """(nome, fator por metro) da unidade que cabe no tamanho m, no sistema das opções."""
    if metric:
        return ("mm", 1e3) if m < 1 else ("m", 1.0) if m < 1e3 else ("km", 1e-3)
    inch = m / 0.0254
    return (("mil", 1e3 / 0.0254) if inch < 0.1 else ("in", 1 / 0.0254) if inch < 1000
            else ("ft", 1 / 0.3048) if inch < 63360 else ("mi", 1 / 1609.344))


def _dist(m: float, metric: bool, ref: float | None = None) -> str:
    """Distância em metros na unidade escolhida pelo tamanho de ref (padrão: o próprio m)."""
    name, k = _unit(ref or m, metric)
    x = m * k
    return f"{x:.3g} {name}" if x < 1000 else f"{x:.0f} {name}"


def _decades(lo: float, hi: float, margin: int = 1):
    """Limites em décadas inteiras com folga, para eixos log."""
    return 10.0 ** (math.floor(math.log10(lo)) - margin), 10.0 ** (math.ceil(math.log10(hi)) + margin)


def _vdim(fig, x, y1, y2, label, right=True, color=DIM):
    """Cota vertical em px; curta demais para setas por dentro, põe as setas por fora."""
    y1, y2 = sorted((y1, y2))
    if y2 - y1 >= 16:
        return fig.dim(x, y1, x, y2, label, -1 if right else 1, color)
    fig.line([(x, y1), (x, y2)], color, 1)
    fig.arrow(x, y1 - 9, x, y1, color, 1.0, 5)
    fig.arrow(x, y2 + 9, x, y2, color, 1.0, 5)
    fig.text(x + (8 if right else -8), (y1 + y2) / 2 + 4, label, color, 11, "start" if right else "end")


def _hdim(fig, x1, x2, y, label, above=True, color=DIM, size=11, away=0):
    """Cota horizontal em px com traços nas pontas; setas por fora quando curta.

    away = -1/+1: se o texto não couber entre as pontas, vai para fora, à esquerda/direita.
    """
    x1, x2 = sorted((x1, x2))
    for x in (x1, x2):
        fig.line([(x, y - 4), (x, y + 4)], color, 1)
    short = x2 - x1 < 16
    if short:
        fig.line([(x1, y), (x2, y)], color, 1)
        fig.arrow(x1 - 9, y, x1, y, color, 1.0, 5)
        fig.arrow(x2 + 9, y, x2, y, color, 1.0, 5)
    else:
        fig.arrow((x1 + x2) / 2, y, x1, y, color, 1.0, 5)
        fig.arrow((x1 + x2) / 2, y, x2, y, color, 1.0, 5)
    ty = y - 4 if above else y + size + 4
    if away and x2 - x1 < 0.6 * size * len(label) + 4:  # não cabe: texto ao lado, na mesma linha
        fig.text(x1 - 12 if away < 0 else x2 + 12, y + size / 3, label, color, size, "end" if away < 0 else "start")
    else:
        fig.text((x1 + x2) / 2, ty, label, color, size, "middle")


def _row(rows, prefix):
    return next((b for a, b in rows if a.startswith(prefix)), "")


# ------------------------------------------------------------- Er efetivo
def _er_eff(v, o, rows):
    fig = Figure(W, 270)
    metric = o.units == "metric"
    L = lambda mil: length_label(mil, metric)  # noqa: E731
    w, h, f, er, t = v["w"], v["h"], v["f"], o.substrate_er, o.total_copper_mil
    if min(w, h) <= 0:
        return None
    # corte da microstrip: trilha sobre o dielétrico, plano embaixo
    side = max(w * 0.8, h * 1.5)
    air = max(h * 0.6, t * 4)
    sec = Section(fig, (14, 52, 140, 120), 2 * side + w, air + h + PLANE_T)
    sec.band(air, h, DIELECTRIC, DIELECTRIC_EDGE)
    sec.band(air + h, PLANE_T, PLANE, None, 3)
    sec.trapezoid(side, air - t, w, _etch_top(w, t, o), t)
    _hdim(fig, sec.x(side), sec.x(side + w), sec.y(air - t) - 12, f"W {L(w)}")
    _vdim(fig, sec.x(side + w + side * 0.15) + 8, sec.y(air), sec.y(air + h), f"H {L(h)}")
    fig.text(84, sec.y(air + h + PLANE_T) + 18, tr("ar acima · Er {er} abaixo", er=f"{er:g}"), MUTED, 10, "middle")
    # Er efetivo × frequência (dispersão), com a frequência digitada
    lo, hi = _decades(min(f, 10) if f > 0 else 10, max(f * 10, 1e5), 0)
    fs = [lo * (hi / lo) ** (k / 60) for k in range(61)]
    curve = [(x / 1e3, calc_er_effective(w, h, er, x, copper_mil=t).er_effective) for x in fs]
    here = calc_er_effective(w, h, er, f, copper_mil=t).er_effective
    markers = [(f / 1e3, here, f"{here:.3f}", ACCENT)] if f > 0 else []
    plot(fig, (252, 40, 173, 186), [("", curve, SERIES[0])], xlabel=tr("frequência (GHz)"),
         ylabel=tr("Er efetivo (tracejado: Er {er})", er=f"{er:g}"), xlog=True, xlim=(lo / 1e3, hi / 1e3), markers=markers,
         hlines=[(er, "", MUTED)], legend=False)
    fig.text(8, 18, "Microstrip", INK, 12, "start", True)
    _headline(fig, tr("Er ef. = {er}", er=f"{here:.4f}"))
    fig.note(tr("cobre {t} · campo parte no ar, parte no dielétrico; sobe com f", t=L(t)))
    return fig


# ------------------------------------------------------- par diferencial
def _diff_pair(v, o, rows):
    fig = Figure(W, 290)
    metric = o.units == "metric"
    L = lambda mil: length_label(mil, metric)  # noqa: E731
    kind, w, s, h, h2 = v["tipo"], v["w"], v["s"], v["h"], v["h2"]
    ext = kind == "Edge Cpld Ext"
    t = o.total_copper_mil if ext else oz_to_mil(o.base_copper_oz)
    top = _etch_top(w, t, o)
    broad = kind.startswith("Broad")
    # pilha vertical (mil, de cima para baixo): planos, dielétrico e topo de cada trilha
    if ext:
        air = max(h * 0.6, t * 4)
        total, y_tr = air + h + PLANE_T, air - t
        bands = [(air, h, DIELECTRIC), (air + h, PLANE_T, PLANE)]
        vdims = [(air, air + h, f"H {L(h)}", True)]
    elif kind == "Edge Cpld Embed":  # H1 = altura do condutor, H2 = dielétrico total
        air = max(h2, h + t) * 0.4
        floor = air + max(h2, h + t)
        total, y_tr = floor + PLANE_T, floor - h - t
        bands = [(floor - h2, h2, DIELECTRIC), (floor, PLANE_T, PLANE)]
        vdims = [(y_tr + t, floor, f"H1 {L(h)}", False), (floor - h2, floor, f"H2 {L(h2)}", True)]
    else:  # internos: plano em cima e embaixo
        if kind == "Edge Cpld Int Asym":  # H1 abaixo, H2 acima do condutor
            d, y_tr = h + t + h2, PLANE_T + h2
            vdims = [(PLANE_T, y_tr, f"H2 {L(h2)}", True), (y_tr + t, PLANE_T + d, f"H1 {L(h)}", False)]
        else:  # Int Sym e broadside: H = plano a plano, trilhas centradas
            d = h
            y_tr = PLANE_T + (h - (2 * t + s if broad else t)) / 2
            vdims = [(PLANE_T, PLANE_T + d, f"H {L(h)}", True)]
        total = d + 2 * PLANE_T
        bands = [(PLANE_T, d, DIELECTRIC)]
        if kind != "Broad Cpld NShld":
            bands += [(0, PLANE_T, PLANE), (PLANE_T + d, PLANE_T, PLANE)]
    span = w if broad else 2 * w + s
    side = max(w, span * 0.3, total * 0.6)
    sec = Section(fig, (84, 76, 250, 104), 2 * side + span, total)
    for y, hh, fill in bands:
        sec.band(y, hh, fill, DIELECTRIC_EDGE if fill == DIELECTRIC else None, 3 if fill == PLANE else 0)
    x2 = side if broad else side + w + s  # segunda trilha
    y2 = y_tr + t + s if broad else y_tr
    sec.trapezoid(side, y_tr, w, top, t, ACCENT, "#8c2232")
    sec.trapezoid(x2, y2, w, top, t)
    # cotas horizontais acima do corte, com guias tracejadas até a trilha
    y_s, y_w = 46, 66
    for xm in (side, side + w):
        fig.line([(sec.x(xm), y_w), (sec.x(xm), sec.y(y_tr))], DIM, 0.8, (2, 2))
    _hdim(fig, sec.x(side), sec.x(side + w), y_w - 4, f"W {L(w)}", away=0 if broad else -1)
    if broad:
        _vdim(fig, sec.x(side) - 10, sec.y(y_tr + t), sec.y(y2), f"S {L(s)}", right=False)
    else:
        for xm in (side + w, x2):
            fig.line([(sec.x(xm), y_s), (sec.x(xm), sec.y(y_tr))], DIM, 0.8, (2, 2))
        _hdim(fig, sec.x(side + w), sec.x(x2), y_s - 4, f"S {L(s)}", away=1)
    for y1, y2_, label, right in vdims:
        xm = x2 + w + side * 0.2 if right else side - side * 0.2
        _vdim(fig, sec.x(xm), sec.y(y1), sec.y(y2_), label, right)
    # janela alvo: alvo ± tolerância, Zdiff verde dentro / vermelho fora
    z = float(_row(rows, "Zdiff").split()[0])
    lo_z, hi_z = (float(x) for x in _row(rows, tr("Faixa alvo")).split()[0:3:2])  # "lo a hi Ω" / "lo to hi Ω"
    ok = lo_z <= z <= hi_z
    a, b = min(lo_z, z), max(hi_z, z)
    pad = (b - a) * 0.12 or 1
    a, b = a - pad, b + pad
    X = lambda ohm: 30 + (ohm - a) / (b - a) * 380  # noqa: E731
    yb = 234
    fig.line([(30, yb), (410, yb)], MUTED, 1)
    fig.rect(X(lo_z), yb - 6, X(hi_z) - X(lo_z), 12, OK_FILL, GOOD)
    fig.line([(X((lo_z + hi_z) / 2), yb - 6), (X((lo_z + hi_z) / 2), yb + 6)], GOOD, 1.5)
    color = GOOD if ok else ACCENT
    xz = X(z)
    fig.polygon([(xz - 6, yb - 18), (xz + 6, yb - 18), (xz, yb - 8)], color)
    fig.text(min(max(xz, 60), W - 60), yb - 22, f"Zdiff {z:.2f} Ω", color, 11, "middle", True)
    fig.text(min(max(X((lo_z + hi_z) / 2), 120), W - 120), yb + 20,
             tr("alvo {target} Ω ± {tol}%  ({lo} a {hi} Ω)", target=f"{(lo_z + hi_z) / 2:g}", tol=v["tol"],
                lo=f"{lo_z:.1f}", hi=f"{hi_z:.1f}"), GOOD, 10, "middle")
    fig.text(8, 18, kind, INK, 12, "start", True)
    _headline(fig, f"Zdiff = {z:.2f} Ω {'✔' if ok else '✘'}", color)
    warn = [tr("⚠ condutor acima do dielétrico")] if kind == "Edge Cpld Embed" and h + t > h2 else []
    if "⚠" in _row(rows, "W/H"):
        warn.append(tr("⚠ W/H ou S/H fora da validade"))
    if warn:
        fig.text(8, fig.height - 22, " · ".join(warn), ACCENT, 11)
    fig.note(tr("{proto} · Er {er} · cobre {t}", proto=v["proto"], er=f"{o.substrate_er:g}", t=L(t)))
    return fig


# ------------------------------------------------------ banda / compr. máx.
def _bandwidth(v, o, rows):
    fig = Figure(W, 238)
    metric = o.units == "metric"
    from .forms import eng
    from .bandwidth import LAMBDA_FACTORS, frequency_domain_hz, ipc2251_max_length_m

    lam = LAMBDA_FACTORS[v["lam"]]
    if v["im"] == "frequência":
        f = v["f"] * 1e6
        if f <= 0:
            return None
        ref, ref_label = SPEED_OF_LIGHT / f, tr("λ no ar")
        bars = [(f"λ × {v['lam']}", frequency_domain_hz(f, lambda_factor=lam)["max_length_m"], SERIES[0])]
        title = f"f = {eng(f, 'Hz')}"
    else:
        rise = v["tr"] * 1e-9
        if rise <= 0:
            return None
        ipc = ipc2251_max_length_m(rise, o.substrate_er, sr_factor=float(v["sr"]), passive_circuit=v["pc"])
        f = 0.35 / rise
        ref, ref_label = ipc["rise_distance_m"], tr("borda: Sr = tr·v")
        bars = [(f"IPC-2251: Sr × {v['sr']}", ipc["max_length_m"], ACCENT),
                (tr("λ × {frac} (f = 0,35/tr)", frac=v["lam"]), frequency_domain_hz(f, lambda_factor=lam)["max_length_m"], SERIES[0])]
        title = tr("tr {tr} · banda {bw}", tr=eng(rise, "s"), bw=eng(f, "Hz"))
    lmax = min(b[1] for b in bars)
    full = max([ref] + [b[1] for b in bars]) * 1.08
    x0, x1 = 150, 422
    X = lambda m: x0 + m / full * (x1 - x0)  # noqa: E731
    # 1ª linha: a forma no espaço (borda de subida ao longo de Sr, ou um ciclo de λ)
    fig.text(12, 68, ref_label, INK, 11)
    if v["im"] == "frequência":
        pts = [(X(ref * k / 80), 62 - 16 * math.sin(2 * math.pi * k / 80)) for k in range(81)]
    else:
        pts = [(X(0), 78), (X(ref), 46), (X(full), 46)]
    fig.line([(x0, 82), (x1, 82)], COPPER, 3)
    fig.line(pts, INK, 1.8)
    _hdim(fig, X(0), X(ref), 94, _dist(ref, metric, full), False, size=10)
    # barras dos comprimentos máximos
    y = 122
    for label, m, color in bars:
        fig.text(12, y + 10, label, INK, 11)
        fig.rect(x0, y, X(m) - x0, 14, color)
        txt = _dist(m, metric, full)
        inside = X(m) - x0 > 70
        fig.text(X(m) - 4 if inside else X(m) + 4, y + 11, txt, AIR if inside else color, 10,
                 "end" if inside else "start", True)
        y += 26
    # régua: abaixo do máximo a trilha é "curta"; acima, linha de transmissão
    yz = y + 8
    fig.rect(x0, yz, X(lmax) - x0, 12, OK_FILL)
    fig.rect(X(lmax), yz, x1 - X(lmax), 12, BAD_FILL)
    fig.line([(X(lmax), 40), (X(lmax), yz + 12)], ACCENT, 1.2, (5, 4))
    name, unit = _unit(full, metric)
    for tv in nice_ticks(0, full * unit, 4):
        fig.line([(X(tv / unit), yz + 12), (X(tv / unit), yz + 16)], MUTED, 1)
        fig.text(X(tv / unit), yz + 27, fmt_tick(tv), MUTED, 10, "middle")
    fig.text(12, yz + 10, tr("trilha ({unit})", unit=name), INK, 11)
    if X(lmax) - x0 > 60:
        fig.text((x0 + X(lmax)) / 2, yz + 10, tr("curta"), GOOD, 10, "middle")
    if x1 - X(lmax) > 120:
        fig.text((X(lmax) + x1) / 2, yz + 10, tr("linha de transmissão"), ACCENT, 10, "middle")
    fig.text(8, 18, title, INK, 12, "start", True)
    _headline(fig, tr("máx. {length}", length=_dist(lmax, metric, full)))
    fig.height = yz + 54
    fig.note(tr("trilha mais longa que o máximo: casar impedância (linha de transmissão)"))
    return fig


# --------------------------------------------------------- comprimento de onda
def _wavelength(v, o, rows):
    fig = Figure(W, 230)
    metric = o.units == "metric"
    from .forms import eng

    period = v["u"] in ("ns", "ps")
    r = wavelength.calculate(v["x"], input_method="Period" if period else "Frequency",
                             period_unit=v["u"] if period else "ns", freq_unit=v["u"] if not period else "MHz",
                             er_eff=v["er"], divide_factor=1.0)
    lam, n = r["wavelength_m"], v["div"]
    if not (lam > 0 and n > 0):
        return None
    part = lam / n
    span = max(lam, part)
    x0, x1, yc, amp = 30, 410, 92, 34
    X = lambda m: x0 + m / span * (x1 - x0)  # noqa: E731
    if n != 1:
        fig.rect(X(0), yc - amp - 6, X(part) - X(0), 2 * amp + 12, BAD_FILL)
    cycles = span / lam
    k_max = 600
    fig.line([(x0, yc), (x1, yc)], MUTED, 1)
    fig.line([(x0 + (x1 - x0) * k / k_max, yc - amp * math.sin(2 * math.pi * cycles * k / k_max))
              for k in range(k_max + 1)], SERIES[0], 2)
    if span / part <= 40:  # marcas a cada λ/N
        for k in range(int(span / part + 1e-9) + 1):
            fig.line([(X(k * part), yc - 5), (X(k * part), yc + 5)], ACCENT, 1.5)
    for xm in (0, lam):
        fig.line([(X(xm), yc + amp + 4), (X(xm), 158)], DIM, 0.8, (2, 2))
    _hdim(fig, X(0), X(lam), 152, f"λ = {_dist(lam, metric, span)}", False, away=1)
    label = f"λ/{n:.3g} = {_dist(part, metric, span)}"
    if n != 1:
        fig.line([(X(part), yc + amp + 4), (X(part), 186)], ACCENT, 0.8, (2, 2))
        _hdim(fig, X(0), X(part), 182, label, False, ACCENT, away=1)
    f = r["freq_hz"]
    fig.text(8, 18, f"f = {eng(f, 'Hz')}", INK, 12, "start", True)
    _headline(fig, label if n != 1 else f"λ = {_dist(lam, metric, span)}")
    fig.note(tr("um ciclo na trilha: λ = c / (f·√Er) · T = {t} · Er {er}", t=eng(1 / f, "s"), er=f"{v['er']:.3g}"))
    return fig


# ------------------------------------------------------------------ reatância
def _reactance(v, o, rows):
    fig = Figure(W, 290)
    f = v["f"] * reactance._F_UNITS[v["fu"]]
    c = v["c"] * reactance._C_UNITS[v["cu"]]
    ind = v["l"] * reactance._L_UNITS[v["lu"]]
    if not (f > 0 and c > 0 and ind > 0):
        return None
    fr = reactance.resonant_frequency(c, ind)
    xc = lambda x: 1 / (2 * math.pi * x * c)  # noqa: E731
    xl = lambda x: 2 * math.pi * x * ind  # noqa: E731
    xlo, xhi = _decades(min(f, fr), max(f, fr))
    ylo, yhi = _decades(min(xc(xhi), xl(xlo)), max(xc(xlo), xl(xhi)), 0)
    bx, by, bw, bh = box = (56, 40, 364, 196)
    px = lambda x: bx + math.log10(x / xlo) / math.log10(xhi / xlo) * bw  # noqa: E731
    py = lambda y: by + bh - math.log10(y / ylo) / math.log10(yhi / ylo) * bh  # noqa: E731
    # perto da ressonância os dois pontos se encostam: sem rótulo no ponto, avisa no rótulo de fres
    close = abs(py(xc(f)) - py(xl(f))) < 16
    markers = [(f, xc(f), "", SERIES[0]), (f, xl(f), "", SERIES[1])]
    plot(fig, box, [("Xc", [(x, xc(x)) for x in (xlo, xhi)], SERIES[0]), ("Xl", [(x, xl(x)) for x in (xlo, xhi)], SERIES[1])],
         xlabel=tr("frequência (Hz)"), ylabel=tr("reatância (Ω)"), xlog=True, ylog=True, xlim=(xlo, xhi), ylim=(ylo, yhi),
         markers=markers, vlines=[(fr, "", GOOD), (f, "", MUTED)], legend=False)
    for name, y, color in (("Xc", xc(f), SERIES[0]), ("Xl", xl(f), SERIES[1])) if not close else ():
        right = px(f) < bx + bw * 0.7
        ty = py(y) - 7 if py(y) - 7 - 11 > by else py(y) + 18  # rente ao topo: rótulo embaixo
        fig.text(px(f) + (8 if right else -8), ty, name, color, 11, "start" if right else "end", True)
    right = px(fr) < bx + bw - 110
    fig.text(px(fr) + (4 if right else -4), by + 13, f"fres {_row(rows, tr('Ressonância'))}" + (" ≈ f" if close else ""), GOOD, 10,
             "start" if right else "end")
    # legenda embaixo, ao lado da ressonância (abaixo das duas retas)
    lx = px(fr) + 6 if px(fr) < bx + bw - 86 else px(fr) - 84
    for i, (name, color) in enumerate((("Xc = 1/2πfC", SERIES[0]), ("Xl = 2πfL", SERIES[1]))):
        fig.text(lx, by + bh - 22 + 13 * i, name, color, 10, "start", True)
    _headline(fig, f"Xc {_row(rows, 'Xc')} · Xl {_row(rows, 'Xl')}")
    fig.note(f"f {v['f']:.4g} {v['fu']} · C {v['c']:.4g} {v['cu']} · L {v['l']:.4g} {v['lu']}")
    return fig


# ------------------------------------------------------------------------ PDN
def _pdn(v, o, rows):
    fig = Figure(W, 270)
    metric = o.units == "metric"
    from .forms import eng
    from .pdn import plane_capacitance_pf, target_impedance

    zt = target_impedance(v["v"], v["i"], v["tr"], v["rp"])
    c = plane_capacitance_pf(v["a"], v["d"], o.substrate_er) * 1e-12
    f = v["f"] * 1e6
    if not (zt > 0 and c > 0 and v["d"] > 0):
        return None
    z = lambda x: 1 / (2 * math.pi * x * c)  # noqa: E731
    fx = 1 / (2 * math.pi * c * zt)  # acima daqui o plano sozinho atende o alvo
    lo, hi = _decades(min(fx, f) if f > 0 else fx, max(fx, f) if f > 0 else fx)
    ok = f > 0 and z(f) <= zt
    markers = [(f / 1e6, z(f), eng(z(f), "Ω"), GOOD if ok else ACCENT)] if f > 0 else []
    bx, by, bw, bh = box = (245, 40, 180, 186)
    ylo, yhi = _decades(z(hi), z(lo), 0)
    plot(fig, box, [("", [(x / 1e6, z(x)) for x in (lo, hi)], SERIES[0])],
         xlabel=tr("frequência (MHz)"), ylabel=tr("|Z| do plano (Ω)"), xlog=True, ylog=True, xlim=(lo / 1e6, hi / 1e6),
         ylim=(ylo, yhi), markers=markers, hlines=[(zt, "", ACCENT)], legend=False)
    fig.text(bx + 4, by + bh - math.log10(zt / ylo) / math.log10(yhi / ylo) * bh - 4, tr("alvo"), ACCENT, 10)
    # corte: dois planos com o dielétrico entre eles (em escala; largura arbitrária)
    t, d = oz_to_mil(o.base_copper_oz), v["d"]
    sec = Section(fig, (44, 56, 90, 80), max(d, t) * 4, d + 2 * t)
    sec.box(0, 0, sec.wm, t, PLANE, None, 4)
    sec.band(t, d, DIELECTRIC, DIELECTRIC_EDGE)
    sec.box(0, t + d, sec.wm, t, PLANE, None, 4)
    _vdim(fig, sec.x(sec.wm) + 6, sec.y(t), sec.y(t + d), f"d {length_label(d, metric)}")
    fig.text(sec.x(0) - 4, sec.y(t / 2) + 4, "VCC", INK, 10, "end", True)
    fig.text(sec.x(0) - 4, sec.y(t * 1.5 + d) + 4, "GND", INK, 10, "end", True)
    for i, s in enumerate((tr("área {a} in² · Er {er}", a=f"{v['a']:.4g}", er=f"{o.substrate_er:g}"),
                           f"C = {eng(c, 'F')}", tr("plano atende acima de {f}", f=eng(fx, "Hz")))):
        fig.text(14, 172 + 16 * i, s, (MUTED, INK, GOOD)[i], 10)
    fig.text(8, 18, f"{v['v']:.4g} V · {v['i']:.4g} A · ripple {v['rp']:.4g}%", INK, 12, "start", True)
    _headline(fig, tr("Zalvo = {z}", z=eng(zt, "Ω")))
    fig.note(tr("|Z| = 1/(2πfC); abaixo do alvo, só os planos já seguram o ripple"))
    return fig


FIGURES = {
    "Er efetivo": _er_eff,
    "Par diferencial": _diff_pair,
    "Banda / compr. máx.": _bandwidth,
    "Comprimento de onda": _wavelength,
    "Reatância": _reactance,
    "PDN": _pdn,
}
