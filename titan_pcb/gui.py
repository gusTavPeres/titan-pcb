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
            widget = ttk.Combobox(parent, textvariable=self.var, values=shown, state="readonly", width=20)
        else:
            widget = ttk.Entry(parent, textvariable=self.var, width=22)
        widget.grid(row=row, column=1, sticky="w", pady=3)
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
        super().__init__(master, padding=14)
        self.app, self.index = app, index
        title, fields, _, note = forms.TABS[index]
        if texts is None:
            texts = _defaults(fields)
            if app.metric:
                texts = forms.convert_lengths(fields, texts, True)
        form = ttk.Frame(self)
        form.grid(row=0, column=0, sticky="nw")
        self.vars = _fields(form, fields, texts, self.refresh, app.metric)
        box = ttk.LabelFrame(self, text=tr("Resultado"), padding=10)
        box.grid(row=1, column=0, sticky="ew", pady=(16, 0))
        self.out = ttk.Label(box, font="TkFixedFont", justify="left", anchor="nw")
        self.out.pack(anchor="w")
        if note:
            ttk.Label(self, text=tr(note), foreground="#666", wraplength=420, justify="left").grid(
                row=2, column=0, sticky="w", pady=(12, 0))
        side = ttk.Frame(self)
        side.grid(row=0, column=1, rowspan=3, sticky="nsew", padx=(18, 0))
        self.fig = None
        self.canvas = tk.Canvas(side, background="white", highlightthickness=0, width=420, height=300)
        self.canvas.pack(fill="x")
        self.canvas.bind("<Configure>", lambda _e: draw_figure(self.canvas, self.fig))
        _glossary(side, i18n.glossary(title))
        self.columnconfigure(1, weight=1, minsize=420)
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
            self.out.configure(text=f"⚠ {forms.error_text(e)}", foreground="#b00020")
            self.fig = None
            draw_figure(self.canvas, None)
            return
        draw_figure(self.canvas, self.fig)
        width = max(len(label) for label, _ in rows)
        self.out.configure(text="\n".join(f"{a:<{width}}   {b}" for a, b in rows), foreground="")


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
        super().__init__(master, padding=14)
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
        super().__init__(root, padding=8)
        self.root = root
        root.title(f"Titan PCB {__version__}")
        self.pack(fill="both", expand=True)
        state = state or {}
        opts = state.get("opts") or _defaults(forms.OPTION_FIELDS)
        opts["lang"] = next(name for name, code in i18n.LANGUAGES.items() if code == i18n.language())
        self.metric = opts["units"] == "mm"

        # ponytail: lista lateral em vez de ttk.Notebook (as abas não cabem na largura);
        # as Opções são a primeira página da lista, como no app Toga, para sobrar lugar à figura
        self.nav = tk.Listbox(self, exportselection=False, activestyle="none", width=30)
        self.nav.pack(side="left", fill="y", padx=(0, 8))
        body = ttk.Frame(self)
        body.pack(side="left", fill="both", expand=True)
        body.rowconfigure(0, weight=1)
        body.columnconfigure(0, weight=1)

        side = ttk.Frame(body, padding=14)
        self.opts = _fields(side, forms.OPTION_FIELDS, opts, self.refresh_all)
        self.opts["material"].var.trace_add("write", self._material_changed)
        self.opts["units"].var.trace_add("write", self._units_changed)
        self.opts["lang"].var.trace_add("write", self._language_changed)
        self.copper_info = ttk.Label(side, foreground="#666")
        self.copper_info.grid(row=len(self.opts), column=0, columnspan=2, sticky="w", pady=(10, 0))

        tab_texts = state.get("tabs") or [None] * len(forms.TABS)
        self.tabs = [CalcTab(body, self, i, tab_texts[i]) for i in range(len(forms.TABS))]
        self.pages = [side] + self.tabs + [TablesTab(body)]
        titles = (["⚙ " + tr(OPTIONS_PAGE)] + [forms.page_title(t[0]) for t in forms.TABS] + [tr(TABLES_PAGE)])
        for title, page in zip(titles, self.pages):
            self.nav.insert("end", title)
            page.grid(row=0, column=0, sticky="nsew")
        self.nav.bind("<<ListboxSelect>>", lambda _: self.select(self.nav.curselection()[0]))
        self.page = 1
        self.select(state.get("page", 1))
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
        self.nav.selection_clear(0, "end")
        self.nav.selection_set(index)
        self.pages[index].tkraise()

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
    root.minsize(1180, 640)
    ttk.Style(root).theme_use("clam")
    i18n.set_language(i18n.saved_language(SETTINGS))
    App(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
