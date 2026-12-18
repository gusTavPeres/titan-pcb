"""Interface gráfica (Tkinter, só stdlib): `titan-pcb-gui` ou `titan-pcb gui`.

Cada aba é um formulário declarativo (campos + função de cálculo) que recalcula
a cada tecla. O painel de opções (cobre, etch, substrato, ambiente) vale para
todas as abas, como no Saturn. Unidades imperiais (mil), com mm ao lado.
"""

from __future__ import annotations

import json
import math
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from . import (
    __version__,
    bandwidth,
    conversion,
    embedded_resistor,
    fusing,
    mechanical,
    ohms_law,
    padstack,
    pdn,
    planar_inductor,
    ppm_xtal,
    reactance,
    spacing,
    thermal,
    wavelength,
)
from .conductor_impedance import microstrip_impedance
from .constants import BASE_COPPER_OZ, MIL_TO_MM, PLATING_OZ, StackupOptions
from .er_effective import calc_er_effective

MATERIALS = json.loads((Path(__file__).parent / "data" / "materials.json").read_text(encoding="utf-8"))
_PREFIX = {-4: "p", -3: "n", -2: "µ", -1: "m", 0: "", 1: "k", 2: "M", 3: "G", 4: "T"}


def eng(x: float, unit: str = "") -> str:
    """Prefixo SI: eng(3.5e8, 'Hz') -> '350 MHz'."""
    if x == 0 or not math.isfinite(x):
        return f"{x:g} {unit}".strip()
    e = max(-4, min(4, math.floor(math.log10(abs(x)) / 3)))
    return f"{x / 1000.0 ** e:.5g} {_PREFIX[e]}{unit}".strip()


def mil(x: float) -> str:
    return f"{x:.4f} mil  ({x * MIL_TO_MM:.4f} mm)"


def length(m: float) -> str:
    return f"{m / 0.0254:.5f} in  ({m * 1000:.3f} mm)"


def _num_list(s: str) -> list[float]:
    vals = [float(t.replace(",", ".")) for t in s.split(";") if t.strip()]
    if not vals:
        raise ValueError("informe ao menos um valor")
    return vals


# ---------------------------------------------------------------- cálculos
# Cada função recebe (valores do formulário, StackupOptions) e devolve linhas
# (rótulo, texto). Rótulo vazio = linha em branco/separador.

def _er_eff(v, o):
    r = calc_er_effective(v["w"], v["h"], o.substrate_er, v["f"], copper_mil=o.total_copper_mil)
    return [
        ("Er efetivo", f"{r.er_effective:.4f}"),
        ("Er efetivo (f = 0)", f"{r.er_static_dispersion_base:.4f}"),
        ("Cobre total (opções)", mil(o.total_copper_mil)),
    ]


def _impedance(v, o):
    r = microstrip_impedance(v["w"], v["h"], o.substrate_er, v["f"], o.total_copper_mil)
    return [
        ("Zo", f"{r['zo_ohm']:.4f} Ω"),
        ("Lo", f"{r['lo_nh_in']:.4f} nH/in"),
        ("Co", f"{r['co_pf_in']:.4f} pF/in"),
        ("Tpd", f"{r['tpd_ps_in']:.4f} ps/in"),
        ("Er efetivo", f"{r['er_effective']:.4f}"),
    ]


def _bandwidth(v, o):
    tr = v["tr"] * 1e-9
    ipc = bandwidth.ipc2251_max_length_m(tr, o.substrate_er, sr_factor=v["sr"], passive_circuit=v["pc"])
    fd = bandwidth.frequency_domain(tr, lambda_factor=1.0 / v["n"])
    return [
        ("Banda (0,35/tr)", eng(bandwidth.bandwidth_hz(tr), "Hz")),
        ("Velocidade (c/√Er)", f"{bandwidth.propagation_speed(o.substrate_er):.0f} m/s"),
        ("", ""),
        ("IPC-2251: distância de subida", length(ipc["rise_distance_m"])),
        ("IPC-2251: comprimento máx.", length(ipc["max_length_m"])),
        ("Frequência: λ no ar", length(fd["lambda_air_m"])),
        ("Frequência: comprimento máx.", length(fd["max_length_m"])),
    ]


def _fusing(v, o):
    r = fusing.fusing_current(
        v["w"], v["t"], copper_thickness_mil=o.total_copper_mil, ambient_c=o.ambient_temp_c,
        multiplier=v["k"], etch_factor=o.etch_factor,
    )
    return [
        ("Área da seção", f"{r['area_sq_mil']:.2f} mil²"),
        ("Área (circular mils)", f"{r['area_cmil']:.2f} cmil"),
        ("Corrente de fusão", f"{r['current_a']:.4f} A"),
    ]


def _spacing(v, o):
    return [
        ("Faixa IPC-2221", spacing.range_for_voltage(v["v"])),
        ("Espaçamento mínimo", mil(spacing.spacing_for_voltage(v["v"], v["dev"]))),
    ]


def _planar(v, o):
    r = planar_inductor.planar_inductor(v["n"], v["w"], v["s"], v["d"], shape=v["shape"])
    return [
        ("Diâmetro interno", mil(r["inner_diameter"])),
        ("Fator de preenchimento", f"{r['fill_factor']:.4f}"),
        ("Indutância", f"{r['inductance_nh']:.4f} nH"),
    ]


def _pdn(v, o):
    c = pdn.plane_capacitance_pf(v["a"], v["d"], o.substrate_er)
    return [
        ("Impedância alvo", f"{pdn.target_impedance(v['v'], v['i'], v['tr'], v['rp']):.4f} Ω"),
        ("Capacitância do plano", eng(c * 1e-12, "F")),
        ("Reatância do plano", f"{pdn.plane_reactance_ohm(c, v['f'] * 1e6):.4f} Ω"),
    ]


def _xtal(v, o):
    c = ppm_xtal.xtal_capacitors(v["cl"], v["cs"], v["c1"], v["c2"])
    p = ppm_xtal.ppm_to_hertz(v["fc"], v["ppm"])
    return [
        ("Carga vista (C1, C2, parasita)", f"{c['based_on_c1_c2_pf']:.3f} pF"),
        ("C1 = C2 sugerido", f"{c['rule_of_thumb_pf']:.3f} pF"),
        ("", ""),
        ("Variação", f"± {p['variation_hz']:.3f} Hz"),
        ("Mínimo / máximo", f"{p['min_hz']:.3f} / {p['max_hz']:.3f} Hz"),
    ]


def _thermal(v, o):
    tj = thermal.junction_temperature(v["rth"], v["p"], o.ambient_temp_c)
    return [("Temperatura de junção", f"{tj:.2f} °C"), ("Ambiente (opções)", f"{o.ambient_temp_c:.1f} °C")]


def _reactance(v, o):
    r = reactance.calculate(v["f"], v["c"], v["l"], freq_unit=v["fu"], cap_unit=v["cu"], ind_unit=v["lu"])
    return [("Xc", eng(r["xc_ohm"], "Ω")), ("Xl", eng(r["xl_ohm"], "Ω")), ("Ressonância", eng(r["fres_hz"], "Hz"))]


def _wavelength(v, o):
    period = v["u"] in ("ns", "ps")
    r = wavelength.calculate(
        v["x"], input_method="Period" if period else "Frequency",
        period_unit=v["u"] if period else "ns", freq_unit=v["u"] if not period else "MHz",
        er_eff=v["er"], divide_factor=v["div"],
    )
    return [("Frequência", eng(r["freq_hz"], "Hz")), ("Comprimento de onda", length(r["wavelength_m"]))]


def _embedded(v, o):
    r = embedded_resistor.embedded_resistor(v["rq"], v["l"], v["w"])
    return [("Área", f"{r['area']:.2f} mil²"), ("Resistência", f"{r['resistance_ohm']:.3f} Ω")]


def _ohm(v, o):
    r = ohms_law.ohm_law(solve_for=v["solve"], volts=v["v"], amps=v["i"], ohms=v["r"])
    led = ohms_law.led_resistor(v["vs"], v["vl"], v["il"] / 1000.0)
    return [
        (f"V / I / R  (resolvendo {v['solve']})", f"{r['volts']:.4g} V  {r['amps']:.4g} A  {r['ohms']:.4g} Ω"),
        ("Potência", f"{r['watts']:.4g} W"),
        ("", ""),
        ("Resistor do LED", f"{led['resistance_ohm']:.2f} Ω"),
        ("Potência no resistor", f"{led['power_w'] * 1000:.2f} mW"),
    ]


def _networks(v, o):
    vals = _num_list(v["vals"])
    pi = ohms_law.pi_attenuator(v["db"], v["z"])
    t = ohms_law.t_attenuator(v["db"], v["z"])
    return [
        ("Série (R, L) / paralelo (C)", f"{ohms_law.resistors_series(vals):.6g}"),
        ("Paralelo (R, L) / série (C)", f"{ohms_law.resistors_parallel(vals):.6g}"),
        ("", ""),
        ("Atenuador π: shunt / série", f"{pi['r_shunt_ohm']:.3f} Ω / {pi['r_series_ohm']:.3f} Ω"),
        ("Atenuador T: série / shunt", f"{t['r_series_ohm']:.3f} Ω / {t['r_shunt_ohm']:.3f} Ω"),
    ]


def _conversion(v, o):
    d = conversion.distance_convert(v["d"], v["du"])
    if v["tu"] == "°C":
        temp = f"{conversion.c_to_f(v['t']):.2f} °F"
    else:
        temp = f"{conversion.f_to_c(v['t']):.2f} °C"
    mag, ang = conversion.rectangular_to_polar(v["re"], v["im"])
    return [
        ("Distância", f"{d['mils']:.4f} mil  =  {d['mm']:.4f} mm"),
        ("", f"{d['in']:.5f} in  =  {d['um']:.2f} µm"),
        ("Temperatura", temp),
        ("Razão de tensão do ganho", f"{conversion.db_to_voltage_ratio(v['g']):.4f}"),
        ("Saída (dBm in + ganho − atenuador)", f"{conversion.dbm_chain(v['dbm'], v['g'], v['att']):.2f} dBm"),
        ("Polar (módulo ∠ ângulo)", f"{mag:.4f} ∠ {ang:.4f}°"),
    ]


def _wire(v, o):
    r = mechanical.wire_gauge(v["awg"], v["a"], v["l"])
    return [
        ("Diâmetro", f"{r['diameter_in']:.4f} in  ({r['diameter_in'] * 25.4:.3f} mm)"),
        ("Resistência", f"{r['ohms_per_1000ft']:g} Ω / 1000 ft"),
        ("Corrente máx. (chassi)", f"{r['max_amps_chassis']:g} A"),
        ("Corrente máx. (700 cmil/A)", f"{r['max_amps_power_700cmil']:.3f} A"),
        ("Queda de tensão (1 condutor)", f"{r['voltage_drop_v']:.4f} V"),
    ]


def _padstack(v, o):
    r = padstack.thru_hole_pad(v["hole"], v["ring"], v["iso"])
    return [
        ("Pad camada externa", mil(r["external_layer_pad"])),
        ("Pad interno (sinal)", mil(r["internal_signal_pad"])),
        ("Alívio térmico: Ø externo", mil(r["thermal_outer_diameter"])),
        ("Alívio térmico: Ø interno", mil(r["thermal_inner_diameter"])),
        ("Largura do raio (spoke)", mil(r["spoke_width"])),
    ]


_FREQ = ["GHz", "MHz", "KHz", "Hz"]

# (título, campos, cálculo, nota). Campo: (chave, rótulo, padrão[, opções]).
TABS = [
    ("Er Effective", [("w", "Largura W (mil)", 17.0), ("h", "Altura H (mil)", 10.0), ("f", "Frequência (MHz)", 500.0)],
     _er_eff, "Hammerstad & Jensen com espessura de cobre e dispersão de Kirschning & Jansen."),
    ("Impedância", [("w", "Largura W (mil)", 17.0), ("h", "Altura H (mil)", 10.0), ("f", "Frequência (MHz)", 500.0)],
     _impedance, "Microstrip externa. Stripline, coplanar e par diferencial ainda não implementados."),
    ("Banda / compr. máx.", [("tr", "Tempo de subida (ns)", 1.0), ("sr", "Fator de Sr", 0.25),
                             ("pc", "Circuito passivo", "microstrip", ["microstrip", "stripline"]),
                             ("n", "Fração de λ (1/N), N =", 7.0)], _bandwidth, "Er vem das opções."),
    ("Fusão", [("w", "Largura (mil)", 10.0), ("t", "Tempo (s)", 1.0), ("k", "Multiplicador", 1.0)],
     _fusing, "Onderdonk. Cobre, etch e ambiente vêm das opções."),
    ("Espaçamento", [("v", "Tensão (V, pico ou DC)", 50.0),
                     ("dev", "Classe", spacing.DEVICE_TYPES[0], spacing.DEVICE_TYPES)],
     _spacing, "IPC-2221C. Acima de 500 V soma o valor por volt da norma."),
    ("Indutor planar", [("n", "Espiras", 5), ("w", "Largura do condutor (mil)", 10.0),
                        ("s", "Espaçamento (mil)", 10.0), ("d", "Diâmetro externo (mil)", 350.0),
                        ("shape", "Formato", "square", ["square", "hexagonal", "octagonal", "circular"])],
     _planar, "Mohan et al. (1999), Wheeler modificada."),
    ("PDN", [("v", "Trilho (V)", 5.0), ("i", "Corrente máx. (A)", 2.0), ("tr", "Transiente (%)", 50.0),
             ("rp", "Ripple AC máx. (%)", 5.0), ("a", "Área do plano (in²)", 5.0),
             ("d", "Distância entre planos (mil)", 2.0), ("f", "Frequência (MHz)", 1.0)],
     _pdn, "Er vem das opções."),
    ("Cristal / PPM", [("cl", "Carga do cristal (pF)", 10.0), ("cs", "Capacitância parasita (pF)", 3.0),
                       ("c1", "C1 (pF)", 14.0), ("c2", "C2 (pF)", 14.0),
                       ("fc", "Frequência central (Hz)", 50000000.0), ("ppm", "Tolerância (ppm)", 25.0)],
     _xtal, ""),
    ("Térmico", [("rth", "Resistência térmica (°C/W)", 3.0), ("p", "Potência (W)", 5.0)],
     _thermal, "Temperatura ambiente vem das opções."),
    ("Reatância", [("f", "Frequência", 1.0), ("fu", "Unidade", "MHz", _FREQ),
                   ("c", "Capacitância", 1.0), ("cu", "Unidade", "uF", ["uF", "nF", "pF"]),
                   ("l", "Indutância", 1.0), ("lu", "Unidade", "mH", ["mH", "uH", "nH"])], _reactance, ""),
    ("Comprimento de onda", [("x", "Período ou frequência", 10.0), ("u", "Unidade", "ns", ["ns", "ps"] + _FREQ),
                             ("er", "Er efetivo", 4.0), ("div", "Dividir por", 1.0)], _wavelength, ""),
    ("Resistor embutido", [("rq", "Resistência por quadrado (Ω/□)", 25.0), ("l", "Comprimento (mil)", 100.0),
                           ("w", "Largura (mil)", 50.0)], _embedded, ""),
    ("Lei de Ohm", [("solve", "Resolver", "volts", ["volts", "amps", "ohms"]), ("v", "Tensão (V)", 12.0),
                    ("i", "Corrente (A)", 1.0), ("r", "Resistência (Ω)", 12.0),
                    ("vs", "LED: alimentação (V)", 5.0), ("vl", "LED: tensão direta (V)", 2.0),
                    ("il", "LED: corrente (mA)", 10.0)], _ohm, "O campo que está sendo resolvido é ignorado."),
    ("Associações / atenuadores", [("vals", "Valores (separe com ;)", "100; 220; 330"),
                                   ("db", "Atenuação (dB)", 3.0), ("z", "Impedância Zin = Zout (Ω)", 50.0)],
     _networks, ""),
    ("Conversões", [("d", "Distância", 10.0), ("du", "Unidade", "mils", ["mils", "mm", "in", "um"]),
                    ("t", "Temperatura", 72.0), ("tu", "Unidade", "°F", ["°F", "°C"]),
                    ("dbm", "Potência de entrada (dBm)", -60.0), ("g", "Ganho (dB)", 23.0),
                    ("att", "Atenuador (dB)", 10.0), ("re", "Real", 50.0), ("im", "Imaginário", 0.0)],
     _conversion, ""),
    ("Fios AWG", [("awg", "Bitola", "4/0", mechanical.AWG_LIST), ("a", "Carga (A)", 5.0),
                  ("l", "Comprimento (ft)", 10.0)], _wire, ""),
    ("Padstack", [("hole", "Furo (mil)", 32.0), ("ring", "Anel anular (mil)", 12.0),
                  ("iso", "Isolação do alívio (mil)", 12.0)], _padstack, "Pad passante (thru-hole)."),
]


def _show_default(d) -> str:
    return str(int(d)) if isinstance(d, float) and d.is_integer() else str(d)


class CalcTab(ttk.Frame):
    def __init__(self, master, app, fields, compute, note):
        super().__init__(master, padding=14)
        self.app, self.compute = app, compute
        self.fields = {}  # chave -> (rótulo, tipo, StringVar)
        form = ttk.Frame(self)
        form.grid(row=0, column=0, sticky="nw")
        for i, (key, label, default, *choices) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky="w", pady=3, padx=(0, 10))
            var = tk.StringVar(value=_show_default(default))
            if choices:
                widget = ttk.Combobox(form, textvariable=var, values=choices[0], state="readonly", width=20)
            else:
                widget = ttk.Entry(form, textvariable=var, width=22)
            widget.grid(row=i, column=1, sticky="w", pady=3)
            var.trace_add("write", lambda *_: self.refresh())
            kind = str if choices or isinstance(default, str) else type(default)
            self.fields[key] = (label, kind, var)
        box = ttk.LabelFrame(self, text="Resultado", padding=10)
        box.grid(row=1, column=0, sticky="ew", pady=(16, 0))
        self.out = ttk.Label(box, font="TkFixedFont", justify="left", anchor="nw")
        self.out.pack(anchor="w")
        if note:
            ttk.Label(self, text=note, foreground="#666", wraplength=640, justify="left").grid(
                row=2, column=0, sticky="w", pady=(12, 0))
        self.columnconfigure(0, weight=1)

    def values(self) -> dict:
        out = {}
        for key, (label, kind, var) in self.fields.items():
            s = var.get().strip()
            try:
                out[key] = s if kind is str else kind(s.replace(",", "."))
            except ValueError:
                raise ValueError(f"valor inválido em “{label}”") from None
        return out

    def refresh(self) -> None:
        try:
            rows = self.compute(self.values(), self.app.options())
        except (ValueError, ZeroDivisionError, OverflowError) as e:
            self.out.configure(text=f"⚠ {e}", foreground="#b00020")
            return
        width = max(len(label) for label, _ in rows)
        self.out.configure(text="\n".join(f"{a:<{width}}   {b}" for a, b in rows), foreground="")


class TablesTab(ttk.Frame):
    TABLES = {
        "Brocas": (mechanical.drill_chart, ["drill", "dia_in", "dia_mm"]),
        "Parafusos imperiais": (mechanical.screws_imperial, None),
        "Parafusos métricos": (mechanical.screws_metric, None),
    }

    def __init__(self, master):
        super().__init__(master, padding=14)
        self.choice = tk.StringVar(value="Brocas")
        box = ttk.Combobox(self, textvariable=self.choice, values=list(self.TABLES), state="readonly")
        box.pack(anchor="w")
        box.bind("<<ComboboxSelected>>", lambda _: self.show())
        self.tree = ttk.Treeview(self, show="headings", height=22)
        bar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y", pady=(10, 0))
        self.tree.pack(fill="both", expand=True, pady=(10, 0))
        self.show()

    def show(self) -> None:
        load, cols = self.TABLES[self.choice.get()]
        rows = load()
        cols = cols or list(rows[0])
        self.tree.delete(*self.tree.get_children())
        self.tree.configure(columns=cols)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=90, anchor="center")
        for r in rows:
            self.tree.insert("", "end", values=[r.get(c, "") for c in cols])


class App(ttk.Frame):
    def __init__(self, root: tk.Tk):
        super().__init__(root, padding=8)
        root.title(f"Titan PCB {__version__}")
        self.pack(fill="both", expand=True)

        side = ttk.LabelFrame(self, text="Opções", padding=10)
        side.pack(side="left", fill="y", padx=(0, 8))
        d = StackupOptions()
        self.base = self._opt(side, "Cobre base (oz)", _show_default(d.base_copper_oz), [_show_default(x) for x in BASE_COPPER_OZ])
        self.plating = self._opt(side, "Plating (oz, 0 = sem)", _show_default(d.plating_oz), [_show_default(x) for x in PLATING_OZ])
        self.etch = self._opt(side, "Fator de etch", d.etch_factor, ["2:1", "1:1", "none"])
        self.material = self._opt(side, "Substrato", MATERIALS[0]["name"], [m["name"] for m in MATERIALS])
        self.er = self._opt(side, "Er", _show_default(d.substrate_er))
        self.ambient = self._opt(side, "Ambiente (°C)", _show_default(d.ambient_temp_c))
        self.copper_info = ttk.Label(side, foreground="#666")
        self.copper_info.pack(anchor="w", pady=(10, 0))
        self.material.trace_add("write", self._material_changed)

        # ponytail: lista lateral em vez de ttk.Notebook (18 abas não cabem na largura)
        self.nav = tk.Listbox(self, exportselection=False, activestyle="none", width=26)
        self.nav.pack(side="left", fill="y", padx=(0, 8))
        body = ttk.Frame(self)
        body.pack(side="left", fill="both", expand=True)
        body.rowconfigure(0, weight=1)
        body.columnconfigure(0, weight=1)
        self.tabs = [CalcTab(body, self, fields, compute, note) for _, fields, compute, note in TABS]
        self.pages = self.tabs + [TablesTab(body)]
        for title, page in zip([t[0] for t in TABS] + ["Tabelas mecânicas"], self.pages):
            self.nav.insert("end", title)
            page.grid(row=0, column=0, sticky="nsew")
        self.nav.bind("<<ListboxSelect>>", lambda _: self.select(self.nav.curselection()[0]))
        self.select(0)
        self.refresh_all()

    def select(self, index: int) -> None:
        self.nav.selection_clear(0, "end")
        self.nav.selection_set(index)
        self.pages[index].tkraise()

    def _opt(self, parent, label, value, choices=None) -> tk.StringVar:
        ttk.Label(parent, text=label).pack(anchor="w", pady=(6, 0))
        var = tk.StringVar(value=value)
        if choices:
            ttk.Combobox(parent, textvariable=var, values=choices, state="readonly", width=18).pack(anchor="w")
        else:
            ttk.Entry(parent, textvariable=var, width=20).pack(anchor="w")
        var.trace_add("write", lambda *_: self.refresh_all())
        return var

    def _material_changed(self, *_):
        m = next((m for m in MATERIALS if m["name"] == self.material.get()), None)
        if m:
            self.er.set(_show_default(m["er"]))

    def options(self) -> StackupOptions:
        try:
            return StackupOptions(
                base_copper_oz=float(self.base.get()),
                plating_oz=float(self.plating.get()),
                etch_factor=self.etch.get(),
                substrate_er=float(self.er.get().replace(",", ".")),
                ambient_temp_c=float(self.ambient.get().replace(",", ".")),
            )
        except ValueError:
            raise ValueError("opção inválida no painel lateral (Er ou ambiente)") from None

    def refresh_all(self) -> None:
        if not hasattr(self, "tabs"):  # opções disparam antes das abas existirem
            return
        try:
            self.copper_info.configure(text=f"Cobre total: {mil(self.options().total_copper_mil)}")
        except ValueError:
            pass
        for tab in self.tabs:
            tab.refresh()


def main() -> int:
    root = tk.Tk()
    root.minsize(980, 560)
    ttk.Style(root).theme_use("clam")
    App(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
