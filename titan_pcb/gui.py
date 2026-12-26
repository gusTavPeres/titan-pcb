"""Interface leve em Tkinter (só stdlib): `titan-pcb-gui` ou `titan-pcb gui`.

Os instaladores (Windows, Linux, Android) usam a interface Toga em
`titan_pcb_app`; as duas leem as mesmas calculadoras de `forms.py`.
"""

from __future__ import annotations

import os
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from . import __version__, forms, i18n
from .i18n import tr

SETTINGS = Path(os.environ.get("APPDATA") or Path.home() / ".config") / "titan-pcb-gui" / "settings.json"
OPTIONS_PAGE = "Opções (cobre, substrato, unidades)"
TABLES_PAGE = "Tabelas mecânicas"


INK, GREY, RED, BLUE = "#1f2328", "#666666", "#b00020", "#1f5fa8"
BACK, NAV_BACK, NAV_ON, CARD, EDGE = "#fafbfc", "#f3f5f8", "#dbe7f5", "#ffffff", "#c9d0d8"


def _style(root) -> None:
    """Cores claras por cima do tema clam, que é o mesmo em todo sistema."""
    st = ttk.Style(root)
    st.theme_use("clam")
    root.configure(background=BACK)
    st.configure(".", background=BACK, foreground=INK, bordercolor=EDGE, lightcolor=BACK, darkcolor=BACK,
                 troughcolor=NAV_BACK, focuscolor=BLUE)
    for w in ("TEntry", "TCombobox"):
        st.configure(w, fieldbackground=CARD, lightcolor=CARD, darkcolor=CARD, padding=4, arrowcolor=GREY)
        st.map(w, bordercolor=[("focus", BLUE)], fieldbackground=[("readonly", CARD)])
    st.map("TCombobox", selectbackground=[("readonly", CARD)], selectforeground=[("readonly", INK)])
    st.configure("Card.TFrame", background=CARD)
    st.configure("Card.TLabel", background=CARD)
    st.configure("Vertical.TScrollbar", background=EDGE, arrowcolor=GREY)
    st.configure("Nav.Treeview", background=NAV_BACK, fieldbackground=NAV_BACK, foreground=INK, borderwidth=0, rowheight=25)
    st.map("Nav.Treeview", background=[("selected", NAV_ON)], foreground=[("selected", BLUE)])
    st.layout("Nav.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])  # sem a moldura
    st.layout("Nav.Treeview.Item", [("Treeitem.padding", {"sticky": "nswe", "children": [("Treeitem.text", {"sticky": "w"})]})])


_ANCHOR = {"start": "sw", "middle": "s", "end": "se"}


def draw_figure(canvas: tk.Canvas, fig) -> None:
    """Traça uma drawing.Figure numa tk.Canvas, escalada para caber."""
    canvas.delete("all")
    if fig is None:
        return
    cw, ch = canvas.winfo_width(), canvas.winfo_height()
    if cw < 20 or ch < 20:
        cw, ch = fig.width, fig.height
    s = min(cw / fig.width, ch / fig.height)
    ox = (cw - fig.width * s) / 2

    def pts(points):
        return [c for x, y in points for c in (ox + x * s, y * s)]

    for it in fig.items:
        kind = it[0]
        if kind == "rect":
            _, x, y, w, h, fill, stroke, width = it
            canvas.create_rectangle(ox + x * s, y * s, ox + (x + w) * s, (y + h) * s, fill=fill or "",
                                    outline=stroke or "", width=width * s if stroke else 0)
        elif kind == "poly":
            _, p, fill, stroke, width = it
            canvas.create_polygon(pts(p), fill=fill or "", outline=stroke or "", width=width * s if stroke else 0)
        elif kind == "line":
            _, p, color, width, dash = it
            canvas.create_line(pts(p), fill=color, width=max(width * s, 1),
                               dash=tuple(max(1, round(d * s)) for d in dash) if dash else None)
        elif kind == "circle":
            _, cx, cy, r, fill, stroke, width = it
            canvas.create_oval(ox + (cx - r) * s, (cy - r) * s, ox + (cx + r) * s, (cy + r) * s, fill=fill or "",
                               outline=stroke or "", width=width * s if stroke else 0)
        elif kind == "text":
            _, x, y, text, color, size, anchor, bold = it
            canvas.create_text(ox + x * s, y * s + 0.25 * size * s, text=text, fill=color, anchor=_ANCHOR[anchor],
                               font=("Sans", -max(7, round(size * s)), "bold" if bold else "normal"))


class Field:
    """Rótulo + entrada. get()/set() usam o valor interno (as escolhas ficam em português)."""

    def __init__(self, parent, label, value, choices, on_change, row, metric=False):
        self.label_text, self.choices = label, choices
        self.label = ttk.Label(parent, text=forms.unit_label(tr(label), metric))
        self.label.grid(row=row, column=0, sticky="w", pady=3, padx=(0, 10))
        self.var = tk.StringVar(value=self._shown(value))
        if choices:
            shown = [forms.choice_text(choices, c) for c in choices]
            widget = ttk.Combobox(parent, textvariable=self.var, values=shown, state="readonly", width=max(12, *map(len, shown)) if max(map(len, shown)) < 34 else 34)
        else:
            widget = ttk.Entry(parent, textvariable=self.var, width=12)
        widget.grid(row=row, column=1, sticky="e", pady=3)
        self.var.trace_add("write", lambda *_: on_change())

    def _shown(self, value: str) -> str:
        return forms.choice_text(self.choices, value) if self.choices else value

    def get(self) -> str:
        s = self.var.get()
        return forms.choice_value(self.choices, s) if self.choices else s

    def set(self, value: str) -> None:
        self.var.set(self._shown(value))

    def set_label(self, metric: bool) -> None:
        self.label.configure(text=forms.unit_label(tr(self.label_text), metric))


def _defaults(fields) -> dict[str, str]:
    return {key: forms.show_default(default) for key, _, default, *_ in fields}


def _fields(parent, fields, texts, on_change, metric=False) -> dict[str, Field]:
    return {key: Field(parent, label, texts[key], choices[0] if choices else None, on_change, i, metric)
            for i, (key, label, _, *choices) in enumerate(fields)}


class CalcTab(ttk.Frame):
    def __init__(self, master, app, index, texts=None):
        super().__init__(master, padding=(20, 14))
        self.app, self.index = app, index
        title, fields, _, note = forms.TABS[index]
        if texts is None:
            texts = _defaults(fields)
            if app.metric:
                texts = forms.convert_lengths(fields, texts, True)
        form = ttk.Frame(self)
        ttk.Label(self, text=forms.page_title(title), font=("TkDefaultFont", 16, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))
        form.grid(row=1, column=0, sticky="nw")
        self.vars = _fields(form, fields, texts, self.refresh, app.metric)
        side = ttk.Frame(self)
        side.grid(row=1, column=1, sticky="nsew", padx=(24, 0))
        self.fig = None
        self.canvas = tk.Canvas(side, background="white", highlightthickness=0, width=420, height=300)
        self.canvas.pack(fill="x")
        self.canvas.bind("<Configure>", lambda _e: draw_figure(self.canvas, self.fig))
        self.card = ttk.Frame(side, style="Card.TFrame", padding=14)
        self.card.pack(fill="x", pady=(12, 0))
        self.card.columnconfigure(0, weight=1)
        self.shown = ""  # o resultado em texto corrido
        if note:
            label = ttk.Label(side, text=tr(note), foreground=GREY, wraplength=520, justify="left")
            label.pack(anchor="w", pady=(10, 0))
            label.bind("<Configure>", lambda _e: label.configure(wraplength=max(side.winfo_width() - 10, 300)))
        help_box = ttk.Frame(self)  # a explicação ocupa o que sobra debaixo dos campos
        help_box.grid(row=2, column=0, sticky="nsew", pady=(8, 0))
        _glossary(help_box, i18n.glossary(title))
        side.grid_configure(rowspan=2)
        self.columnconfigure(1, weight=1, minsize=460)
        self.rowconfigure(2, weight=1)

    def texts(self) -> dict[str, str]:
        return {k: v.get() for k, v in self.vars.items()}

    def set_units(self, metric: bool) -> None:
        """Troca o rótulo e converte os comprimentos já digitados."""
        fields = forms.TABS[self.index][1]
        texts = forms.convert_lengths(fields, self.texts(), metric)
        for key, label, *_ in fields:
            self.vars[key].set_label(metric)
            if forms.is_length(label):
                self.vars[key].set(texts[key])

    def refresh(self) -> None:
        try:
            rows, self.fig = forms.calculate_with_figure(self.index, self.texts(), self.app.options())
        except forms.ERRORS as e:
            self._show([("", f"⚠ {forms.error_text(e)}")])
            self.fig = None
            draw_figure(self.canvas, None)
            return
        draw_figure(self.canvas, self.fig)
        self._show(rows)

    def _show(self, rows) -> None:
        """A primeira linha é a manchete; as outras, rótulo à esquerda e valor à direita."""
        self.shown = "\n".join(f"{a}   {b}".strip() for a, b in rows)
        for w in self.card.winfo_children():
            w.destroy()

        def put(text, row, column=0, span=1, color=GREY, font=None, sticky="w", pady=1):
            ttk.Label(self.card, text=text, style="Card.TLabel", foreground=color, font=font or "TkDefaultFont", justify="left",
                      wraplength=520 if span == 2 else 0).grid(row=row, column=column, columnspan=span, sticky=sticky, pady=pady)

        bold, head = ("TkDefaultFont", 10, "bold"), True
        for i, (label, value) in enumerate(rows):
            if not label:
                put(value, 2 * i, span=2, color=RED if "⚠" in value else INK, font=bold if value else ("TkDefaultFont", 4))
                continue
            put(label, 2 * i)
            if head:
                put(value, 2 * i + 1, span=2, color=BLUE, font=("TkDefaultFont", 15, "bold"), pady=(0, 6))
            else:
                put(value, 2 * i, column=1, color=INK, font=bold, sticky="e")
            head = False


def _glossary(parent, entries) -> None:
    """“Como ler os resultados”: termo em negrito e a explicação, com rolagem."""
    if not entries:
        return
    ttk.Label(parent, text=tr("Como ler os resultados"), font="TkHeadingFont").pack(anchor="w", pady=(12, 4))
    frame = ttk.Frame(parent)
    frame.pack(fill="both", expand=True)
    text = tk.Text(frame, wrap="word", width=30, height=8, relief="flat", borderwidth=0, highlightthickness=0,
                   background=ttk.Style().lookup("TFrame", "background"), font="TkDefaultFont")
    bar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
    text.configure(yscrollcommand=bar.set)
    bar.pack(side="right", fill="y")
    text.pack(side="left", fill="both", expand=True)
    text.tag_configure("term", font=("TkDefaultFont", 0, "bold"))
    for term, body in entries:
        text.insert("end", term + "\n", "term")
        text.insert("end", body + "\n\n")
    text.configure(state="disabled")


class TablesTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=(20, 14))
        ttk.Label(self, text=tr(TABLES_PAGE), font=("TkDefaultFont", 16, "bold")).pack(anchor="w", pady=(0, 10))
        self.names = {tr(name): name for name in forms.TABLES}
        self.choice = tk.StringVar(value=next(iter(self.names)))
        box = ttk.Combobox(self, textvariable=self.choice, values=list(self.names), state="readonly", width=30)
        box.pack(anchor="w")
        box.bind("<<ComboboxSelected>>", lambda _: self.show())
        self.tree = ttk.Treeview(self, show="headings", height=22)
        bar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y", pady=(10, 0))
        self.tree.pack(fill="both", expand=True, pady=(10, 0))
        self.show()

    def show(self) -> None:
        cols, rows = forms.table_rows(self.names[self.choice.get()])
        self.tree.delete(*self.tree.get_children())
        self.tree.configure(columns=cols)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=90, anchor="center")
        for r in rows:
            self.tree.insert("", "end", values=r)


class App(ttk.Frame):
    def __init__(self, root: tk.Tk, state: dict | None = None):
        """`state` (de `state()`) refaz a janela noutro idioma sem perder o que foi digitado."""
        super().__init__(root)
        self.root = root
        root.title(f"Titan PCB {__version__}")
        self.pack(fill="both", expand=True)
        state = state or {}
        opts = state.get("opts") or _defaults(forms.OPTION_FIELDS)
        opts["lang"] = next(name for name, code in i18n.LANGUAGES.items() if code == i18n.language())
        self.metric = opts["units"] == "mm"

        # lista lateral agrupada (iid = índice da página; os grupos não se selecionam)
        self.nav = ttk.Treeview(self, show="tree", selectmode="browse", style="Nav.Treeview")
        self.nav.column("#0", width=262)
        self.nav.tag_configure("group", foreground=GREY, font=("TkDefaultFont", 8, "bold"))
        self.nav.pack(side="left", fill="y")
        body = ttk.Frame(self)
        body.pack(side="left", fill="both", expand=True)
        body.rowconfigure(0, weight=1)
        body.columnconfigure(0, weight=1)

        page = ttk.Frame(body, padding=(20, 14))
        ttk.Label(page, text=tr("Opções"), font=("TkDefaultFont", 16, "bold")).pack(anchor="w", pady=(0, 10))
        side = ttk.Frame(page)
        side.pack(anchor="w")
        self.opts = _fields(side, forms.OPTION_FIELDS, opts, self.refresh_all)
        self.opts["material"].var.trace_add("write", self._material_changed)
        self.opts["units"].var.trace_add("write", self._units_changed)
        self.opts["lang"].var.trace_add("write", self._language_changed)
        self.copper_info = ttk.Label(side, foreground=GREY)
        self.copper_info.grid(row=len(self.opts), column=0, columnspan=2, sticky="w", pady=(10, 0))

        tab_texts = state.get("tabs") or [None] * len(forms.TABS)
        self.tabs = [CalcTab(body, self, i, tab_texts[i]) for i in range(len(forms.TABS))]
        self.pages = [page] + self.tabs + [TablesTab(body)]
        for p in self.pages:
            p.grid(row=0, column=0, sticky="nsew")
        ids = [OPTIONS_PAGE] + [t[0] for t in forms.TABS] + [TABLES_PAGE]
        self.nav.insert("", "end", iid="0", text="   " + tr("Opções"))
        for group, names in forms.NAV:
            self.nav.insert("", "end", text=" " + tr(group).upper(), tags="group")
            for name in names:
                self.nav.insert("", "end", iid=str(ids.index(name)), text="   " + tr(name).removeprefix("Padstack: "))
        self.nav.bind("<<TreeviewSelect>>", self._picked)
        self.nav.bind("<Up>", lambda _e: self._step(-1))
        self.nav.bind("<Down>", lambda _e: self._step(1))
        self.page = 2
        self.select(state.get("page", 2))
        self.refresh_all()

    def state(self) -> dict:
        return {"opts": {k: f.get() for k, f in self.opts.items()}, "tabs": [t.texts() for t in self.tabs],
                "page": self.page}

    def _language_changed(self, *_):
        lang = i18n.LANGUAGES[self.opts["lang"].get()]
        if lang != i18n.language():
            i18n.set_language(lang)
            i18n.save_language(SETTINGS, lang)
            self.root.after_idle(self._rebuild)

    def _rebuild(self) -> None:
        state = self.state()
        self.destroy()
        App(self.root, state)

    def select(self, index: int) -> None:
        self.page = index
        if self.nav.selection() != (str(index),):
            self.nav.selection_set(str(index))
        self.nav.see(str(index))
        self.pages[index].tkraise()

    def _picked(self, _event) -> None:
        chosen = (self.nav.selection() or ("",))[0]
        self.select(int(chosen) if chosen.isdigit() else self.page)  # cabeçalho de grupo: fica onde está

    def _step(self, step: int) -> str:
        order = [i for i in self.nav.get_children() if i.isdigit()]
        self.select(int(order[max(0, min(len(order) - 1, order.index(str(self.page)) + step))]))
        return "break"

    def _units_changed(self, *_):
        metric = self.opts["units"].get() == "mm"
        if metric != self.metric:
            self.metric = metric
            for tab in self.tabs:
                tab.set_units(metric)

    def _material_changed(self, *_):
        for key, value in forms.material_values(self.opts["material"].get()).items():
            self.opts[key].set(value)

    def options(self):
        return forms.make_options({k: v.get() for k, v in self.opts.items()})

    def refresh_all(self) -> None:
        try:
            self.copper_info.configure(text=tr("Cobre total: {copper}", copper=forms.mil(self.options().total_copper_mil)))
        except forms.ERRORS:
            pass
        for tab in self.tabs:
            tab.refresh()


def main() -> int:
    root = tk.Tk()
    root.minsize(1140, 640)
    root.geometry("1240x820")
    _style(root)
    i18n.set_language(i18n.saved_language(SETTINGS))
    App(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
