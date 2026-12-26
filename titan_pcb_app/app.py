"""Interface Toga, a mesma no desktop e no celular.

Celular: seletor de calculadora no topo; abaixo, campos empilhados, figura e resultado.
PC: lista de páginas à esquerda, campos e resultado no meio, figura e explicação à direita.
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
from toga.style.pack import BOLD, CENTER, COLUMN, ROW

from titan_pcb import __version__, figures, forms, i18n, update
from titan_pcb.i18n import tr

TABLES_PAGE = "Tabelas mecânicas"  # ids das páginas (em português); a tela mostra tr(id)
OPTIONS_PAGE = "Opções (cobre, substrato, unidades)"
GREY, RED = "#666666", "#b00020"
INK, BLUE, NAV_BACK, NAV_ON, CARD = "#1f2328", "#1f5fa8", "#f3f5f8", "#dbe7f5", "#ffffff"
FIG_HEIGHT = 280  # altura da figura (px); a largura acompanha a tela
WRAP = 44  # ponytail: Label não quebra linha sozinho no GTK; 44 colunas cabem num celular
WIDE = toga.platform.current_platform not in ("android", "iOS")  # tela de PC: três colunas
WRAP_SIDE = 78  # colunas do texto debaixo da figura, no PC
NAV_WIDTH, NAV_ROW, FORM_WIDTH = 248, 26, 370


def _dark_palette() -> None:
    """Cores para o sistema em modo escuro (as figuras continuam claras, como papel)."""
    global GREY, RED, INK, BLUE, NAV_BACK, NAV_ON, CARD
    GREY, RED, INK, BLUE = "#a3abb5", "#ff8a80", "#e8eaed", "#8ab8ef"
    NAV_BACK, NAV_ON, CARD = "#1b1e23", "#2a3a50", "#2a2e35"


def _is_dark(app) -> bool:
    if app.dark_mode:
        return True
    if toga.platform.current_platform != "linux":
        return False
    try:  # o Toga só olha a preferência do programa; um tema como Yaru-dark aparece na cor de fundo
        from gi.repository import Gtk

        found, c = Gtk.Window().get_style_context().lookup_color("theme_bg_color")
        return found and c.red + c.green + c.blue < 1.5
    except Exception:  # noqa: BLE001 - outra versão do GTK: fica no claro
        return False


def _wrap(text: str, width: int = WRAP) -> str:
    return textwrap.fill(text, width)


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


def _form(fields, texts, on_change, metric=False, wide=False) -> tuple[toga.Box, dict, dict]:
    """Rótulo + entrada por campo; `texts` acompanha o que foi digitado (escolhas
    guardadas pelo valor interno, em português; a tela mostra a tradução).

    on_change(chave) é chamado depois de `texts` já atualizado.
    """
    box = toga.Box(direction=COLUMN, gap=2)
    widgets, labels = {}, {}
    for key, label, _, *choices in fields:
        def changed(widget, key=key, choices=choices[0] if choices else None):
            value = str(widget.value or "")
            texts[key] = forms.choice_value(choices, value) if choices else value
            on_change(key)

        if choices:
            w = toga.Selection(items=[forms.choice_text(choices[0], c) for c in choices[0]],
                               value=forms.choice_text(choices[0], texts[key]))
        else:
            w = toga.TextInput(value=texts[key])
        w.on_change = changed
        labels[key] = toga.Label(forms.unit_label(tr(label), metric), margin_top=0 if wide and not choices else 6)
        if wide and not choices:  # no PC o número fica ao lado do rótulo; as listas, que são largas, embaixo
            w.width = 92
            labels[key].flex = 1
            box.add(toga.Box(children=[labels[key], w], direction=ROW, align_items=CENTER, margin_top=4))
        else:
            box.add(labels[key], w)
        widgets[key] = w
    return box, widgets, labels


def _glossary(box: toga.Box, entries, width: int = WRAP) -> None:
    """“Como ler os resultados”: termo em negrito e a explicação."""
    if entries:
        box.add(toga.Label(tr("Como ler os resultados"), font_weight=BOLD, margin_top=18, **({"font_size": 12} if WIDE else {})))
    for term, text in entries:
        box.add(toga.Label(term, font_weight=BOLD, margin_top=8), toga.Label(_wrap(text, width), color=GREY))


def _show_rows(box: toga.Box, rows) -> None:
    """As linhas do resultado. No PC a primeira é a manchete e as outras, rótulo e valor lado a lado."""
    head = True
    for label, value in rows:
        if not label and not value:
            box.add(toga.Label("", font_size=4))
        elif not label:
            box.add(toga.Label(_wrap(value, 72) if WIDE else value, font_weight=BOLD, color=RED if "⚠" in value else INK if WIDE else None))
        elif WIDE and head:
            box.add(toga.Label(label, color=GREY), toga.Label(value, font_weight=BOLD, font_size=15, color=BLUE, margin_bottom=6))
        elif WIDE and len(label) + len(value) < 72:
            box.add(toga.Box(children=[toga.Label(label, color=GREY, flex=1), toga.Label(value, font_weight=BOLD, color=INK)],
                             direction=ROW, margin_top=3))
        else:
            box.add(toga.Label(label, color=GREY, margin_top=6), toga.Label(value, font_weight=BOLD, **({"color": INK} if WIDE else {})))
        head = head and not label


class Sidebar:
    """Lista de páginas do PC. ponytail: desenhada numa Canvas porque a Table do Toga não deixa marcar uma
    linha por código nem agrupar; o teclado anda pelas páginas com Ctrl+Page Up/Down (menu)."""

    def __init__(self, on_select):
        self.on_select, self.page = on_select, None
        self.items = [(None, OPTIONS_PAGE, tr("Opções"))]  # (cabeçalho, id, texto)
        for group, pages in forms.NAV:
            self.items.append((group, None, tr(group)))
            self.items += [(None, p, tr(p).removeprefix("Padstack: ")) for p in pages]
        height = 10 + sum(NAV_ROW + (10 if g else 0) for g, *_ in self.items)
        self.canvas = toga.Canvas(width=NAV_WIDTH, height=height, on_press=self.pressed, on_resize=lambda *a, **k: self.draw())
        self.widget = toga.ScrollContainer(content=toga.Box(children=[self.canvas], direction=COLUMN, background_color=NAV_BACK),
                                           horizontal=False, width=NAV_WIDTH)

    def rows(self):
        y = 6
        for group, page, text in self.items:
            y += 10 if group else 0
            yield y, group, page, text
            y += NAV_ROW

    def pressed(self, _widget, x, y, **_kw):
        for top, group, page, _ in self.rows():
            if top <= y < top + NAV_ROW and not group:
                self.on_select(page)

    def draw(self, page=None):
        self.page = page or self.page
        c = self.canvas
        c.root_state.drawing_actions.clear()
        c.redraw()

        def box(x, y, w, h, color):
            c.begin_path()
            c.rect(x, y, w, h)
            c.fill(color=color)

        box(0, 0, NAV_WIDTH, c.layout.content_height or 2000, NAV_BACK)
        for y, group, page_id, text in self.rows():
            on = page_id is not None and page_id == self.page
            if on:
                box(6, y, NAV_WIDTH - 12, NAV_ROW - 2, NAV_ON)
                box(6, y, 3, NAV_ROW - 2, BLUE)
            c.fill_style = GREY if group else BLUE if on else INK
            c.fill_text(text.upper() if group else text, 14 if group else 18, y + 17,
                        font=Font(SANS_SERIF, 8 if group else 10, weight=FONT_BOLD if group or on else "normal"))


PAGE_IDS = [t[0] for t in forms.TABS] + [TABLES_PAGE, OPTIONS_PAGE]
MENU_COMMANDS = {toga.Command.ABOUT: "Sobre o Titan PCB", toga.Command.EXIT: "Sair",
                 toga.Command.VISIT_HOMEPAGE: "Abrir a página do projeto", toga.Command.PREFERENCES: "Preferências"}
MENU_GROUPS = {toga.Group.FILE: "Arquivo", toga.Group.EDIT: "Editar", toga.Group.VIEW: "Exibir",
               toga.Group.COMMANDS: "Comandos", toga.Group.WINDOW: "Janela", toga.Group.SETTINGS: "Configurações",
               toga.Group.HELP: "Ajuda"}


class TitanPCB(toga.App):
    def startup(self):
        self.settings = self.paths.config / "settings.json"
        if _is_dark(self):
            _dark_palette()
        i18n.set_language(i18n.saved_language(self.settings))
        self.saving = True  # o autoteste troca o idioma sem gravar a escolha do usuário
        self.options_texts = _defaults(forms.OPTION_FIELDS)
        self.options_texts["lang"] = self._language_name()
        self.page_texts = {}  # índice da calculadora -> o que foi digitado (sobrevive à troca de idioma)
        self.pages = {}  # id da página -> (widget da página, função de atualização)
        self.results = {}  # id da página -> textos do resultado na tela (para o autoteste)
        self.metric = False
        self.unit_forms = []  # (campos, textos, entradas, rótulos, recalcular) das páginas abertas
        self.banner = None
        self._translate_menus()
        self.current = toga.Box(flex=1)
        self.picker = self._picker()
        self.main = toga.Box(children=[self.picker, self.current], direction=COLUMN, flex=1)
        self.sidebar = None
        if WIDE:
            self.main.remove(self.picker)  # continua valendo por dentro: é ele quem guarda a página aberta
            self.sidebar = Sidebar(self.open_page)
            self.root = toga.Box(children=[self.sidebar.widget, self.main], direction=ROW)
            for text, step, key in (("Página seguinte", 1, toga.Key.PAGE_DOWN), ("Página anterior", -1, toga.Key.PAGE_UP)):
                self.commands.add(toga.Command(lambda *_, step=step: self.turn_page(step), text=tr(text),
                                               shortcut=toga.Key.MOD_1 + key, group=toga.Group.VIEW, id=text))
        self.main_window = toga.MainWindow(title=f"Titan PCB {__version__}", size=(1200, 780) if WIDE else (460, 760))
        self.main_window.content = self.root if WIDE else self.main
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
            self.banner = toga.Button(
                tr("Nova versão {tag} disponível: baixar", tag=tag),
                on_press=lambda _: webbrowser.open(update.RELEASES_URL),
                margin=(8, 8, 0, 8),
            )
            self.banner.tag = tag
            self.main.insert(0, self.banner)

    # ------------------------------------------------------------ navegação
    @staticmethod
    def _language_name() -> str:
        return next(name for name, code in i18n.LANGUAGES.items() if code == i18n.language())

    def _translate_menus(self) -> None:
        """Os menus padrão do Toga vêm em inglês; põe no idioma atual."""
        for group, text in MENU_GROUPS.items():
            group._text = tr(text)  # ponytail: Group.text é só leitura na Toga 0.6
        for cmd_id, text in [*MENU_COMMANDS.items(), *((t, t) for t in ("Página seguinte", "Página anterior"))]:
            if cmd_id in self.commands:
                self.commands[cmd_id].text = tr(text)
        if self.commands.on_change:  # depois do startup: refaz os menus nativos
            self.commands.on_change()

    def _picker(self) -> toga.Selection:
        self.page_ids = {tr(p): p for p in PAGE_IDS}
        return toga.Selection(items=list(self.page_ids), on_change=lambda _: self.show(), margin=(8, 8, 0, 8))

    def open_page(self, page_id: str) -> None:
        self.picker.value = next(shown for shown, p in self.page_ids.items() if p == page_id)

    def turn_page(self, step: int) -> bool:
        order = [p for _, p, _ in self.sidebar.items if p]
        self.open_page(order[(order.index(self.page_ids[self.picker.value]) + step) % len(order)])
        return True

    def _rebuild(self) -> None:
        """Outro idioma: refaz as páginas (o que foi digitado fica em page_texts/options_texts)."""
        lang = i18n.LANGUAGES[self.options_texts["lang"]]
        if lang == i18n.language():
            return
        i18n.set_language(lang)
        if self.saving:
            i18n.save_language(self.settings, lang)
        self._translate_menus()
        here = self.page_ids[self.picker.value]
        self.pages.clear()
        self.results.clear()
        self.unit_forms.clear()
        picker = self._picker()
        if WIDE:
            sidebar = Sidebar(self.open_page)
            self.root.replace(self.sidebar.widget, sidebar.widget)
            self.sidebar = sidebar
        else:
            self.main.replace(self.picker, picker)
        self.picker = picker
        if self.banner is not None:
            self.banner.text = tr("Nova versão {tag} disponível: baixar", tag=self.banner.tag)
        self.open_page(here)
        self.show()

    def show(self) -> None:
        name = self.page_ids[self.picker.value]
        if name not in self.pages:
            if name == TABLES_PAGE:
                self.pages[name] = self._tables_page()
            elif name == OPTIONS_PAGE:
                self.pages[name] = self._options_page()
            else:
                self.pages[name] = self._calc_page(PAGE_IDS.index(name))
        page, refresh = self.pages[name]
        refresh()
        self.main.replace(self.current, page)
        self.current = page
        if self.sidebar:
            self.sidebar.draw(name)

    def options(self):
        return forms.make_options(self.options_texts)

    def set_units(self, metric: bool) -> None:
        """mil ↔ mm: converte o que já foi digitado (em todas as páginas) e troca os rótulos das abertas."""
        if metric == self.metric:
            return
        self.metric = metric
        for index, texts in self.page_texts.items():
            texts.update(forms.convert_lengths(forms.TABS[index][1], texts, metric))
        for fields, texts, widgets, labels, refresh in self.unit_forms:
            for key, label, *_ in fields:
                labels[key].text = forms.unit_label(tr(label), metric)
                if forms.is_length(label):
                    widgets[key].value = texts[key]  # mudar .value por código nem sempre chama on_change
            refresh()

    async def _selftest(self, path: str | None) -> None:
        """Percorre todas as páginas em mil, em mm e em inglês; grava OK/erros em `path` (e no stdout) e fecha."""
        problems, seen = [], {}
        self.saving = False
        if i18n.language() != "pt":
            self.open_page(OPTIONS_PAGE)
            await asyncio.sleep(0.2)
            self.lang_widget.value = "Português"
            await asyncio.sleep(0.5)
        for step in ("mil", "mm", "en"):
            if step != "mil":
                self.open_page(OPTIONS_PAGE)
                await asyncio.sleep(0.2)
                if step == "mm":
                    self.unit_widget.value = "mm"
                else:
                    self.lang_widget.value = "English"
                await asyncio.sleep(0.5)
            for name in PAGE_IDS:
                self.open_page(name)
                await asyncio.sleep(0.1)
                texts = self.results.get(name)
                if texts is None:
                    continue
                if not texts or any(t.startswith("⚠") for t in texts):
                    problems.append(f"{name} ({step}): {texts[:2]}")
                if step == "en":
                    pt = [t for t in texts + list(self.page_ids) if i18n.looks_portuguese(t)]
                    if pt:
                        problems.append(f"{name} em inglês ainda tem português: {pt[:3]}")
                first = texts[1] if len(texts) > 1 else ""
                if step == "mm" and name == "Er efetivo" and first != seen.get(name):
                    problems.append(f"Er efetivo muda com a unidade: {seen.get(name)} vs {first}")
                seen.setdefault(name, first)
        other = forms.MATERIALS[1]
        self.open_page(OPTIONS_PAGE)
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
        verdict = f"OK {len(PAGE_IDS)} páginas, mil, mm e inglês" if not problems else "FALHOU: " + " | ".join(problems)
        verdict += f" (crosstalk com perdas, pior caso: {slow:.2f} s)"
        print(f"TITAN_PCB_SELFTEST: {verdict}", flush=True)
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(verdict + "\n")
        self.request_exit()

    # --------------------------------------------------------------- páginas
    def _calc_page(self, index: int):
        title, fields, _, note = forms.TABS[index]
        if index not in self.page_texts:
            d = _defaults(fields)
            self.page_texts[index] = forms.convert_lengths(fields, d, True) if self.metric else d
        texts = self.page_texts[index]
        result = toga.Box(direction=COLUMN, margin=14) if WIDE else toga.Box(direction=COLUMN, margin_top=14)
        canvas = toga.Canvas(height=FIG_HEIGHT + 20) if WIDE else toga.Canvas(height=FIG_HEIGHT, margin_top=12)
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
                self.results[title] = [f"⚠ {forms.error_text(e)}"]
                result.add(toga.Label(_wrap(self.results[title][0]), color=RED))
                state["fig"] = None
                draw_figure(canvas, None, *state["size"])
                return
            self.results[title] = [t for row in rows for t in row if t]
            try:
                draw_figure(canvas, state["fig"], *state["size"])
            except Exception as e:  # a figura nunca derruba a página; o autoteste pega o "⚠"
                self.results[title].insert(0, tr("⚠ figura: {error}", error=e))
                result.add(toga.Label(_wrap(self.results[title][0]), color=RED))
            _show_rows(result, rows)

        pending = []

        def typed(_key):  # recalcula 0,25 s depois da última tecla (no celular o pior caso leva ~1 s)
            while pending:
                pending.pop().cancel()
            pending.append(self.loop.call_later(0.25, refresh))

        form, widgets, labels = _form(fields, texts, typed, self.metric, WIDE)
        self.unit_forms.append((fields, texts, widgets, labels, refresh))
        if WIDE:
            form.width = FORM_WIDTH
            card = toga.Box(children=[result], direction=COLUMN, background_color=CARD, margin_top=12)
            right = toga.Box(children=[canvas, card] if title in figures.FIGURES else [card], direction=COLUMN, flex=1,
                             margin_left=24)
            if note:
                right.add(toga.Label(_wrap(tr(note), WRAP_SIDE), color=GREY, margin_top=12))
            _glossary(right, i18n.glossary(title), WRAP_SIDE)
            page = toga.Box(children=[toga.Label(tr(title), font_size=16, font_weight=BOLD, margin_bottom=10),
                                      toga.Box(children=[form, right], direction=ROW)], direction=COLUMN, margin=20)
            return toga.ScrollContainer(content=page, horizontal=False, flex=1), refresh
        children = [form, canvas, result] if title in figures.FIGURES else [form, result]
        body = toga.Box(children=children, direction=COLUMN, margin=12)
        if note:
            body.add(toga.Label(_wrap(tr(note)), color=GREY, margin_top=14))
        _glossary(body, i18n.glossary(title))
        return toga.ScrollContainer(content=body, horizontal=False, flex=1), refresh

    def _options_page(self):
        info = toga.Label("", color=GREY, margin_top=14)

        def refresh():
            try:
                info.text = tr("Cobre total: {copper}", copper=forms.mil(self.options().total_copper_mil))
            except forms.ERRORS as e:
                info.text = _wrap(f"⚠ {forms.error_text(e)}")

        def on_change(key):
            # ponytail: nada de reembrulhar o on_change do Toga: o getter devolve um
            # embrulho que repassa o widget e a chave chegava errada.
            if key == "material":
                for k, value in forms.material_values(self.options_texts["material"]).items():
                    self.options_texts[k] = value
                    widgets[k].value = value
            elif key == "units":
                self.set_units(self.options_texts["units"] == "mm")
            elif key == "lang":
                self.loop.call_soon(self._rebuild)  # refaz a tela fora do on_change do próprio seletor
                return
            refresh()

        form, widgets, _ = _form(forms.OPTION_FIELDS, self.options_texts, on_change)
        self.unit_widget, self.material_widget, self.lang_widget = widgets["units"], widgets["material"], widgets["lang"]
        if WIDE:
            form.width = FORM_WIDTH + 60
            form.insert(0, toga.Label(tr("Opções"), font_size=16, font_weight=BOLD))
        body = toga.Box(children=[form, info], direction=COLUMN, margin=20 if WIDE else 12)
        return toga.ScrollContainer(content=body, horizontal=False, flex=1), refresh

    def _tables_page(self):
        box = toga.Box(direction=COLUMN, flex=1, margin=20 if WIDE else 8)
        if WIDE:
            box.add(toga.Label(tr(TABLES_PAGE), font_size=16, font_weight=BOLD, margin_bottom=10))
        holder = {"table": None}

        def load(widget=None):
            cols, rows = forms.table_rows(names[choice.value])
            # "_" vira mnemônico no GTK e some do título
            table = toga.Table(columns=[c.replace("_", " ") for c in cols], data=rows, flex=1, margin_top=8)
            if holder["table"]:
                box.replace(holder["table"], table)
            else:
                box.add(table)
            holder["table"] = table

        names = {tr(name): name for name in forms.TABLES}
        choice = toga.Selection(items=list(names), on_change=load, **({"width": 260} if WIDE else {}))
        box.add(choice)
        load()
        return box, lambda: None


def main():
    return TitanPCB(formal_name="Titan PCB", app_id="io.github.gustavperes.titan-pcb-app")
