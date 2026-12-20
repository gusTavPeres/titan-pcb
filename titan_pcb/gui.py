"""Interface leve em Tkinter (só stdlib): `titan-pcb-gui` ou `titan-pcb gui`.

Os instaladores (Windows, Linux, Android) usam a interface Toga em
`titan_pcb_app`; as duas leem as mesmas calculadoras de `forms.py`.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from . import __version__, forms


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


def _field(parent, label, default, choices, on_change, row):
    text = ttk.Label(parent, text=label)
    text.grid(row=row, column=0, sticky="w", pady=3, padx=(0, 10))
    var = tk.StringVar(value=forms.show_default(default))
    var.label_widget = text  # para trocar mil ↔ mm no rótulo
    if choices:
        widget = ttk.Combobox(parent, textvariable=var, values=choices, state="readonly", width=20)
    else:
        widget = ttk.Entry(parent, textvariable=var, width=22)
    widget.grid(row=row, column=1, sticky="w", pady=3)
    var.trace_add("write", lambda *_: on_change())
    return var


class CalcTab(ttk.Frame):
    def __init__(self, master, app, index):
        super().__init__(master, padding=14)
        self.app, self.index = app, index
        _, fields, _, note = forms.TABS[index]
        form = ttk.Frame(self)
        form.grid(row=0, column=0, sticky="nw")
        self.vars = {
            key: _field(form, label, default, choices[0] if choices else None, self.refresh, i)
            for i, (key, label, default, *choices) in enumerate(fields)
        }
        box = ttk.LabelFrame(self, text="Resultado", padding=10)
        box.grid(row=1, column=0, sticky="ew", pady=(16, 0))
        self.out = ttk.Label(box, font="TkFixedFont", justify="left", anchor="nw")
        self.out.pack(anchor="w")
        if note:
            ttk.Label(self, text=note, foreground="#666", wraplength=420, justify="left").grid(
                row=2, column=0, sticky="w", pady=(12, 0))
        self.fig = None
        self.canvas = tk.Canvas(self, background="white", highlightthickness=0, width=460, height=300)
        self.canvas.grid(row=0, column=1, rowspan=3, sticky="nsew", padx=(18, 0))
        self.canvas.bind("<Configure>", lambda _e: draw_figure(self.canvas, self.fig))
        self.columnconfigure(1, weight=1, minsize=440)
        self.rowconfigure(2, weight=1)

    def set_units(self, metric: bool) -> None:
        """Troca o rótulo e converte os comprimentos já digitados."""
        fields = forms.TABS[self.index][1]
        texts = forms.convert_lengths(fields, {k: v.get() for k, v in self.vars.items()}, metric)
        for key, label, *_ in fields:
            self.vars[key].label_widget.configure(text=forms.unit_label(label, metric))
            if forms.is_length(label):
                self.vars[key].set(texts[key])

    def refresh(self) -> None:
        try:
            texts = {k: v.get() for k, v in self.vars.items()}
            rows, self.fig = forms.calculate_with_figure(self.index, texts, self.app.options())
        except forms.ERRORS as e:
            self.out.configure(text=f"⚠ {e}", foreground="#b00020")
            self.fig = None
            draw_figure(self.canvas, None)
            return
        draw_figure(self.canvas, self.fig)
        width = max(len(label) for label, _ in rows)
        self.out.configure(text="\n".join(f"{a:<{width}}   {b}" for a, b in rows), foreground="")


class TablesTab(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=14)
        self.choice = tk.StringVar(value=next(iter(forms.TABLES)))
        box = ttk.Combobox(self, textvariable=self.choice, values=list(forms.TABLES), state="readonly")
        box.pack(anchor="w")
        box.bind("<<ComboboxSelected>>", lambda _: self.show())
        self.tree = ttk.Treeview(self, show="headings", height=22)
        bar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y", pady=(10, 0))
        self.tree.pack(fill="both", expand=True, pady=(10, 0))
        self.show()

    def show(self) -> None:
        cols, rows = forms.table_rows(self.choice.get())
        self.tree.delete(*self.tree.get_children())
        self.tree.configure(columns=cols)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=90, anchor="center")
        for r in rows:
            self.tree.insert("", "end", values=r)


class App(ttk.Frame):
    def __init__(self, root: tk.Tk):
        super().__init__(root, padding=8)
        root.title(f"Titan PCB {__version__}")
        self.pack(fill="both", expand=True)

        # ponytail: lista lateral em vez de ttk.Notebook (as abas não cabem na largura);
        # as Opções são a primeira página da lista, como no app Toga, para sobrar lugar à figura
        self.nav = tk.Listbox(self, exportselection=False, activestyle="none", width=30)
        self.nav.pack(side="left", fill="y", padx=(0, 8))
        body = ttk.Frame(self)
        body.pack(side="left", fill="both", expand=True)
        body.rowconfigure(0, weight=1)
        body.columnconfigure(0, weight=1)

        side = ttk.Frame(body, padding=14)
        self.opts = {
            key: _field(side, label, default, choices[0] if choices else None, self.refresh_all, i)
            for i, (key, label, default, *choices) in enumerate(forms.OPTION_FIELDS)
        }
        self.material = self.opts["material"]
        self.material.trace_add("write", self._material_changed)
        self.metric = False
        self.opts["units"].trace_add("write", self._units_changed)
        self.copper_info = ttk.Label(side, foreground="#666")
        self.copper_info.grid(row=len(self.opts), column=0, columnspan=2, sticky="w", pady=(10, 0))

        self.tabs = [CalcTab(body, self, i) for i in range(len(forms.TABS))]
        self.pages = [side] + self.tabs + [TablesTab(body)]
        titles = ["⚙ Opções (cobre, substrato, unidades)"] + [t[0] for t in forms.TABS] + ["Tabelas mecânicas"]
        for title, page in zip(titles, self.pages):
            self.nav.insert("end", title)
            page.grid(row=0, column=0, sticky="nsew")
        self.nav.bind("<<ListboxSelect>>", lambda _: self.select(self.nav.curselection()[0]))
        self.select(1)
        self.refresh_all()

    def select(self, index: int) -> None:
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
        for key, value in forms.material_values(self.material.get()).items():
            self.opts[key].set(value)

    def options(self):
        return forms.make_options({k: v.get() for k, v in self.opts.items()})

    def refresh_all(self) -> None:
        try:
            self.copper_info.configure(text=f"Cobre total: {forms.mil(self.options().total_copper_mil)}")
        except forms.ERRORS:
            pass
        for tab in self.tabs:
            tab.refresh()


def main() -> int:
    root = tk.Tk()
    root.minsize(1180, 640)
    ttk.Style(root).theme_use("clam")
    App(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
