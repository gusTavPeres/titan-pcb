"""Interface Toga, a mesma no desktop e no celular.

Seletor de calculadora no topo; abaixo, campos empilhados e o resultado.
As calculadoras vêm de `titan_pcb.forms` (as mesmas da interface Tkinter).
"""

from __future__ import annotations

import textwrap
import webbrowser

import toga
from toga.style.pack import BOLD, COLUMN

from titan_pcb import __version__, forms, update

TABLES_PAGE = "Tabelas mecânicas"
OPTIONS_PAGE = "Opções (cobre, substrato, ambiente)"
GREY, RED = "#666666", "#b00020"
WRAP = 44  # ponytail: Label não quebra linha sozinho no GTK; 44 colunas cabem num celular


def _wrap(text: str) -> str:
    return textwrap.fill(text, WRAP)


def _defaults(fields) -> dict[str, str]:
    return {key: forms.show_default(default) for key, _, default, *_ in fields}


def _form(fields, texts, on_change) -> tuple[toga.Box, dict]:
    """Rótulo + entrada por campo; `texts` acompanha o que foi digitado."""
    box = toga.Box(direction=COLUMN, gap=2)
    widgets = {}
    for key, label, _, *choices in fields:
        def changed(widget, key=key):
            texts[key] = str(widget.value or "")
            on_change()

        if choices:
            w = toga.Selection(items=choices[0], value=texts[key])
        else:
            w = toga.TextInput(value=texts[key])
        w.on_change = changed
        box.add(toga.Label(label, margin_top=6), w)
        widgets[key] = w
    return box, widgets


class TitanPCB(toga.App):
    def startup(self):
        self.options_texts = _defaults(forms.OPTION_FIELDS)
        self.pages = {}  # título -> (widget da página, função de atualização)
        names = [t[0] for t in forms.TABS] + [TABLES_PAGE, OPTIONS_PAGE]
        self.picker = toga.Selection(items=names, on_change=lambda _: self.show(), margin=(8, 8, 0, 8))
        self.current = toga.Box(flex=1)
        self.main = toga.Box(children=[self.picker, self.current], direction=COLUMN)
        self.main_window = toga.MainWindow(title=f"Titan PCB {__version__}", size=(460, 760))
        self.main_window.content = self.main
        self.show()
        self.main_window.show()

    async def on_running(self):
        """Avisa (sem bloquear a interface) se há Release mais nova no GitHub."""
        tag = await self.loop.run_in_executor(None, update.newer_release)
        if tag:
            self.main.insert(0, toga.Button(
                f"Nova versão {tag} disponível: baixar",
                on_press=lambda _: webbrowser.open(update.RELEASES_URL),
                margin=(8, 8, 0, 8),
            ))

    # ------------------------------------------------------------ navegação
    def show(self) -> None:
        name = self.picker.value
        if name not in self.pages:
            if name == TABLES_PAGE:
                self.pages[name] = self._tables_page()
            elif name == OPTIONS_PAGE:
                self.pages[name] = self._options_page()
            else:
                self.pages[name] = self._calc_page([t[0] for t in forms.TABS].index(name))
        page, refresh = self.pages[name]
        refresh()
        self.main.replace(self.current, page)
        self.current = page

    def options(self):
        return forms.make_options(self.options_texts)

    # --------------------------------------------------------------- páginas
    def _calc_page(self, index: int):
        _, fields, _, note = forms.TABS[index]
        texts = _defaults(fields)
        result = toga.Box(direction=COLUMN, margin_top=14)

        def refresh():
            result.clear()
            try:
                rows = forms.calculate(index, texts, self.options())
            except forms.ERRORS as e:
                result.add(toga.Label(_wrap(f"⚠ {e}"), color=RED))
                return
            for label, value in rows:
                if label:
                    result.add(toga.Label(label, color=GREY, margin_top=6))
                result.add(toga.Label(value, font_weight=BOLD))

        form, _ = _form(fields, texts, refresh)
        body = toga.Box(children=[form, result], direction=COLUMN, margin=12)
        if note:
            body.add(toga.Label(_wrap(note), color=GREY, margin_top=14))
        return toga.ScrollContainer(content=body, horizontal=False, flex=1), refresh

    def _options_page(self):
        info = toga.Label("", color=GREY, margin_top=14)

        def refresh():
            try:
                info.text = f"Cobre total: {forms.mil(self.options().total_copper_mil)}"
            except forms.ERRORS as e:
                info.text = _wrap(f"⚠ {e}")

        form, widgets = _form(forms.OPTION_FIELDS, self.options_texts, refresh)
        material_changed = widgets["material"].on_change

        def on_material(widget):
            material_changed(widget)
            for key, value in forms.material_values(widget.value).items():
                widgets[key].value = value

        widgets["material"].on_change = on_material
        body = toga.Box(children=[form, info], direction=COLUMN, margin=12)
        return toga.ScrollContainer(content=body, horizontal=False, flex=1), refresh

    def _tables_page(self):
        box = toga.Box(direction=COLUMN, flex=1, margin=8)
        holder = {"table": None}

        def load(widget=None):
            cols, rows = forms.table_rows(choice.value)
            # "_" vira mnemônico no GTK e some do título
            table = toga.Table(columns=[c.replace("_", " ") for c in cols], data=rows, flex=1, margin_top=8)
            if holder["table"]:
                box.replace(holder["table"], table)
            else:
                box.add(table)
            holder["table"] = table

        choice = toga.Selection(items=list(forms.TABLES), on_change=load)
        box.add(choice)
        load()
        return box, lambda: None


def main():
    return TitanPCB(formal_name="Titan PCB", app_id="io.github.gustavperes.titan-pcb-app")
