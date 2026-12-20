"""Interface Toga, a mesma no desktop e no celular.

Seletor de calculadora no topo; abaixo, campos empilhados e o resultado.
As calculadoras vêm de `titan_pcb.forms` (as mesmas da interface Tkinter).
"""

from __future__ import annotations

import asyncio
import os
import subprocess
import sys
import textwrap
import webbrowser

import toga
from toga.fonts import BOLD as FONT_BOLD
from toga.fonts import SANS_SERIF, Font
from toga.style.pack import BOLD, COLUMN

from titan_pcb import __version__, figures, forms, update

TABLES_PAGE = "Tabelas mecânicas"
OPTIONS_PAGE = "Opções (cobre, substrato, ambiente)"
GREY, RED = "#666666", "#b00020"
FIG_HEIGHT = 280  # altura da figura (px); a largura acompanha a tela
WRAP = 44  # ponytail: Label não quebra linha sozinho no GTK; 44 colunas cabem num celular


def _wrap(text: str) -> str:
    return textwrap.fill(text, WRAP)


def draw_figure(canvas: toga.Canvas, fig, width: float, height: float) -> None:
    """Traça uma drawing.Figure na toga.Canvas (API no estilo do canvas do HTML5)."""
    # ponytail: na Toga 0.6 `canvas.clear()` é o do widget (filhos); o desenho fica
    # registrado em root_state.drawing_actions e não há clear público para ele.
    canvas.root_state.drawing_actions.clear()
    canvas.redraw()
    if fig is None or width < 20 or height < 20:
        return
    s = min(width / fig.width, height / fig.height)
    ox = (width - fig.width * s) / 2
    canvas.begin_path()
    canvas.rect(0, 0, width, height)
    canvas.fill(color="#ffffff")

    def path(points, close=False):
        canvas.begin_path()
        canvas.move_to(ox + points[0][0] * s, points[0][1] * s)
        for x, y in points[1:]:
            canvas.line_to(ox + x * s, y * s)
        if close:
            canvas.close_path()

    def paint(fill, stroke, width_):
        if fill:
            canvas.fill(color=fill)
        if stroke:
            canvas.stroke(color=stroke, line_width=max(width_ * s, 0.8))

    for it in fig.items:
        kind = it[0]
        if kind == "rect":
            _, x, y, w, h, fill, stroke, width_ = it
            canvas.begin_path()
            canvas.rect(ox + x * s, y * s, w * s, h * s)
            paint(fill, stroke, width_)
        elif kind == "poly":
            _, p, fill, stroke, width_ = it
            path(p, close=True)
            paint(fill, stroke, width_)
        elif kind == "line":
            _, p, color, width_, dash = it
            path(p)
            canvas.stroke(color=color, line_width=max(width_ * s, 0.8), line_dash=[d * s for d in dash] if dash else None)
        elif kind == "circle":
            _, cx, cy, r, fill, stroke, width_ = it
            canvas.begin_path()
            canvas.arc(ox + cx * s, cy * s, r * s)
            paint(fill, stroke, width_)
        elif kind == "text":
            _, x, y, text, color, size, anchor, bold = it
            font = Font(SANS_SERIF, max(6.0, size * s * 0.8), weight=FONT_BOLD if bold else "normal")
            tw = canvas.measure_text(text, font)[0] if anchor != "start" else 0
            canvas.fill_style = color
            canvas.fill_text(text, ox + x * s - (tw / 2 if anchor == "middle" else tw if anchor == "end" else 0), y * s,
                             font=font)


def _selftest_requested() -> tuple[bool, str | None]:
    """Autoteste: TITAN_PCB_SELFTEST=arquivo (desktop) ou, no Android, a propriedade
    `adb shell setprop debug.titanpcb.selftest 1` (resultado no logcat)."""
    path = os.environ.get("TITAN_PCB_SELFTEST")
    if path:
        return True, path
    if hasattr(sys, "getandroidapilevel"):
        try:
            prop = subprocess.run(["getprop", "debug.titanpcb.selftest"], capture_output=True, text=True, timeout=5)
            return prop.stdout.strip() == "1", None
        except (OSError, subprocess.SubprocessError):
            pass
    return False, None


def _defaults(fields) -> dict[str, str]:
    return {key: forms.show_default(default) for key, _, default, *_ in fields}


def _form(fields, texts, on_change, metric=False) -> tuple[toga.Box, dict, dict]:
    """Rótulo + entrada por campo; `texts` acompanha o que foi digitado.

    on_change(chave) é chamado depois de `texts` já atualizado.
    """
    box = toga.Box(direction=COLUMN, gap=2)
    widgets, labels = {}, {}
    for key, label, _, *choices in fields:
        def changed(widget, key=key):
            texts[key] = str(widget.value or "")
            on_change(key)

        if choices:
            w = toga.Selection(items=choices[0], value=texts[key])
        else:
            w = toga.TextInput(value=texts[key])
        w.on_change = changed
        labels[key] = toga.Label(forms.unit_label(label, metric), margin_top=6)
        box.add(labels[key], w)
        widgets[key] = w
    return box, widgets, labels


class TitanPCB(toga.App):
    def startup(self):
        self.options_texts = _defaults(forms.OPTION_FIELDS)
        self.pages = {}  # título -> (widget da página, função de atualização)
        self.results = {}  # título -> caixa de resultado (para o autoteste)
        self.metric = False
        self.unit_forms = []  # (campos, textos, entradas, rótulos, recalcular) das páginas abertas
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
        wanted, path = _selftest_requested()
        if wanted:
            await self._selftest(path)
            return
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

    def set_units(self, metric: bool) -> None:
        """mil ↔ mm: troca rótulos e converte o que já foi digitado nas páginas abertas."""
        if metric == self.metric:
            return
        self.metric = metric
        for fields, texts, widgets, labels, refresh in self.unit_forms:
            new = forms.convert_lengths(fields, texts, metric)
            for key, label, *_ in fields:
                labels[key].text = forms.unit_label(label, metric)
                if forms.is_length(label):
                    texts[key] = new[key]  # mudar .value por código nem sempre chama on_change
                    widgets[key].value = new[key]
            refresh()

    async def _selftest(self, path: str | None) -> None:
        """Percorre todas as páginas em mil e em mm; grava OK/erros em `path` (e no stdout) e fecha."""
        problems, seen = [], {}
        names = [str(i.value) for i in self.picker.items]
        for metric in (False, True):
            if metric:
                self.picker.value = OPTIONS_PAGE
                await asyncio.sleep(0.2)
                self.unit_widget.value = "mm"
                await asyncio.sleep(0.2)
            for name in names:
                self.picker.value = name
                await asyncio.sleep(0.1)
                box = self.results.get(name)
                if box is None:
                    continue
                texts = [c.text for c in box.children]
                if not texts or any(t.startswith("⚠") for t in texts):
                    problems.append(f"{name} ({'mm' if metric else 'mil'}): {texts[:2]}")
                first = texts[1] if len(texts) > 1 else ""
                if metric and name == "Er Effective" and first != seen.get(name):
                    problems.append(f"Er Effective muda com a unidade: {seen.get(name)} vs {first}")
                seen.setdefault(name, first)
        other = forms.MATERIALS[1]
        self.picker.value = OPTIONS_PAGE
        await asyncio.sleep(0.2)
        self.material_widget.value = other["name"]
        await asyncio.sleep(0.3)
        o = self.options()
        if (o.material, o.substrate_er) != (other["name"], other["er"]):
            problems.append(f"troca de material não chegou ao cálculo: {o.material} / {o.substrate_er}")
        import time

        t0 = time.perf_counter()  # pior caso do crosstalk com perdas (10", borda de 50 ps)
        idx = [t[0] for t in forms.TABS].index("Crosstalk (NEXT / FEXT)")
        fields = forms.TABS[idx][1]
        heavy = _defaults(fields) | {"l": "10000", "tr": "0.05"}
        forms.calculate(idx, heavy, forms.make_options(_defaults(forms.OPTION_FIELDS)))
        slow = time.perf_counter() - t0
        verdict = f"OK {len(names)} páginas, mil e mm" if not problems else "FALHOU: " + " | ".join(problems)
        verdict += f" (crosstalk com perdas, pior caso: {slow:.2f} s)"
        print(f"TITAN_PCB_SELFTEST: {verdict}", flush=True)
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(verdict + "\n")
        self.request_exit()

    # --------------------------------------------------------------- páginas
    def _calc_page(self, index: int):
        title, fields, _, note = forms.TABS[index]
        texts = forms.convert_lengths(fields, _defaults(fields), True) if self.metric else _defaults(fields)
        result = toga.Box(direction=COLUMN, margin_top=14)
        self.results[title] = result
        canvas = toga.Canvas(height=FIG_HEIGHT, margin_top=12)
        state = {"fig": None, "size": (0, 0)}

        def resized(widget, width, height, **kw):
            state["size"] = (width, height)
            draw_figure(canvas, state["fig"], width, height)

        canvas.on_resize = resized

        def refresh():
            result.clear()
            try:
                rows, state["fig"] = forms.calculate_with_figure(index, texts, self.options())
            except forms.ERRORS as e:
                result.add(toga.Label(_wrap(f"⚠ {e}"), color=RED))
                state["fig"] = None
                draw_figure(canvas, None, *state["size"])
                return
            try:
                draw_figure(canvas, state["fig"], *state["size"])
            except Exception as e:  # a figura nunca derruba a página; o autoteste pega o "⚠"
                result.add(toga.Label(_wrap(f"⚠ figura: {e}"), color=RED))
            for label, value in rows:
                if label:
                    result.add(toga.Label(label, color=GREY, margin_top=6))
                result.add(toga.Label(value, font_weight=BOLD))

        pending = []

        def typed(_key):  # recalcula 0,25 s depois da última tecla (no celular o pior caso leva ~1 s)
            while pending:
                pending.pop().cancel()
            pending.append(self.loop.call_later(0.25, refresh))

        form, widgets, labels = _form(fields, texts, typed, self.metric)
        self.unit_forms.append((fields, texts, widgets, labels, refresh))
        children = [form, canvas, result] if title in figures.FIGURES else [form, result]
        body = toga.Box(children=children, direction=COLUMN, margin=12)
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

        def on_change(key):
            # ponytail: nada de reembrulhar o on_change do Toga: o getter devolve um
            # embrulho que repassa o widget e a chave chegava errada.
            if key == "material":
                for k, value in forms.material_values(self.options_texts["material"]).items():
                    self.options_texts[k] = value
                    widgets[k].value = value
            elif key == "units":
                self.set_units(self.options_texts["units"] == "mm")
            refresh()

        form, widgets, _ = _form(forms.OPTION_FIELDS, self.options_texts, on_change)
        self.unit_widget, self.material_widget = widgets["units"], widgets["material"]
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
