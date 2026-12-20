"""Definição das calculadoras para as interfaces (Tkinter e Toga).

Cada calculadora é (título, campos, cálculo, nota). Campo: (chave, rótulo,
padrão[, opções]). O cálculo recebe (valores, StackupOptions) e devolve linhas
(rótulo, texto); rótulo vazio = linha de continuação/separador. Nada aqui
depende de toolkit gráfico.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

from . import (
    bandwidth,
    conductor_properties,
    conversion,
    crosstalk,
    differential,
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
    via,
    wavelength,
)
from . import conductor_impedance as ci
from . import figures
from .constants import BASE_COPPER_OZ, MIL_TO_MM, PLATING_OZ, StackupOptions, oz_to_mil
from .er_effective import calc_er_effective

MATERIALS = json.loads((Path(__file__).parent / "data" / "materials.json").read_text(encoding="utf-8"))
_PREFIX = {-4: "p", -3: "n", -2: "µ", -1: "m", 0: "", 1: "k", 2: "M", 3: "G", 4: "T"}


def eng(x: float, unit: str = "") -> str:
    """Prefixo SI: eng(3.5e8, 'Hz') -> '350 MHz'."""
    if x == 0 or not math.isfinite(x):
        return f"{x:g} {unit}".strip()
    e = max(-4, min(4, math.floor(math.log10(abs(x)) / 3)))
    return f"{x / 1000.0 ** e:.5g} {_PREFIX[e]}{unit}".strip()


_METRIC = False  # ponytail: unidade da exibição, ligada por calculate(); vale enquanto o cálculo roda


def mil(x: float) -> str:
    if _METRIC:
        return f"{x * MIL_TO_MM:.4f} mm  ({x:.4f} mil)"
    return f"{x:.4f} mil  ({x * MIL_TO_MM:.4f} mm)"


def length(m: float) -> str:
    return f"{m / 0.0254:.5f} in  ({m * 1000:.3f} mm)"


def show_default(d) -> str:
    return str(int(d)) if isinstance(d, float) and d.is_integer() else str(d)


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


_LINE_TYPES = ["Microstrip", "Microstrip Embed", "Stripline", "Stripline Asym", "Dual Stripline", "Coplanar Wave"]
_ASYM_FORMULAS = {"Default": "default", "IPC-2141": "ipc2141", "Wadell": "wadell"}


def _impedance(v, o):
    t, w, h, x, er = v["tipo"], v["w"], v["h"], v["x"], o.substrate_er
    base = oz_to_mil(o.base_copper_oz)  # camadas internas/embutidas: sem plating (como o Saturn)
    if t == "Microstrip":
        r = ci.microstrip_impedance(w, h, er, v["f"], o.total_copper_mil)
    elif t == "Microstrip Embed":
        r = ci.embedded_microstrip_impedance(w, h, x, er, base)
    elif t == "Stripline":
        r = ci.stripline_impedance(w, h, er, base)
    elif t == "Stripline Asym":
        r = ci.asymmetric_stripline_impedance(w, h, x, er, base, formula=_ASYM_FORMULAS[v["formula"]])
    elif t == "Dual Stripline":
        r = ci.dual_stripline_impedance(w, h, x, er, base)
    else:
        r = ci.coplanar_waveguide_impedance(w, h, x, er)
        return [("Zo", f"{r['zo_ohm']:.4f} Ω"), ("Er efetivo", f"{r['er_effective']:.4f}")]
    rows = [
        ("Zo", f"{r['zo_ohm']:.4f} Ω"),
        ("Lo", f"{r['lo_nh_in']:.4f} nH/in"),
        ("Co", f"{r['co_pf_in']:.4f} pF/in"),
        ("Tpd", f"{r['tpd_ps_in']:.4f} ps/in"),
    ]
    if "er_effective" in r:
        rows.append(("Er efetivo", f"{r['er_effective']:.4f}"))
    if r.get("warning"):
        rows.append(("", "⚠ H2 + cobre ≥ H1: condutor fora do dielétrico"))
    return rows


_PAIR_TYPES = {
    "Edge Cpld Ext": "edge_ext", "Edge Cpld Int Sym": "edge_int_sym", "Edge Cpld Int Asym": "edge_int_asym",
    "Edge Cpld Embed": "edge_embed", "Broad Cpld Shld": "broadside_shld", "Broad Cpld NShld": "broadside_nshld",
}
_PROTOCOLS = {p["name"]: p["zdiff_ohm"] for p in differential.PROTOCOLS}


def _diff_pair(v, o):
    r = differential.differential_pair(
        _PAIR_TYPES[v["tipo"]], v["w"], v["s"], v["h"], v["h2"], o.substrate_er,
        oz_to_mil(o.base_copper_oz), oz_to_mil(o.plating_oz), v["v"], v["l"], v["tr"],
    )
    target = _PROTOCOLS[v["proto"]] or v["alvo"]  # "Custom" não tem valor: usa o alvo digitado
    win = differential.target_window(r["zdiff_ohm"], target, float(v["tol"]))
    rows = [
        ("Zdiff", f"{r['zdiff_ohm']:.3f} Ω  " + ("✔ dentro" if win["ok"] else "✘ fora") + f" de {target:g} Ω ± {v['tol']}%"),
        ("Faixa alvo", f"{win['minus_ohm']:.3f} a {win['plus_ohm']:.3f} Ω"),
        ("Zodd", f"{r['zodd_ohm']:.3f} Ω"),
        ("Zo / Zeven", f"{_opt(r['zo_ohm'], '.3f', 'Ω')} / {_opt(r['zeven_ohm'], '.3f', 'Ω')}"),
        ("W/H, S/H", f"{r['w_h']:.3f}, {r['s_h']:.3f}" + ("  ⚠ fora de 0,1–3" if r["warning"] else "")),
    ]
    if r["kb"] is None:
        return rows + [("", "Broadside: o Saturn não calcula Zo/NEXT para este tipo.")]
    return rows + [
        ("", ""),
        ("Kb (terminado)", f"{r['kb']:.4f}  ({r['kb_db']:.3f} dB)"),
        ("NEXT (terminado)", f"{r['next_v']:.4f} V"),
        ("Kb' (não terminado)", f"{r['kb_unterm']:.4f}  ({r['kb_unterm_db']:.3f} dB)"),
        ("NEXT (não terminado)", f"{r['next_unterm_v']:.4f} V"),
        ("Comprimento de saturação", mil(r["lsat_mil"])),
    ]


def _ohms_or_matched(text: str, label: str) -> float | None:
    """'Z0' = casado (None), 'aberto' = alta impedância, senão número em ohms."""
    t = text.strip().lower()
    if t in ("z0", "casado", ""):
        return None
    if t in ("aberto", "open", "inf"):
        return 1e12
    try:
        return float(t.replace(",", "."))
    except ValueError:
        raise ValueError(f"valor inválido em “{label}” (use Z0, aberto ou ohms)") from None


_LAST_XT: dict | None = None  # último crosstalk calculado (com formas de onda), para a figura


def last_crosstalk() -> dict | None:
    return _LAST_XT


def _crosstalk(v, o):
    stripline = v["tipo"] == "stripline"
    t = oz_to_mil(o.base_copper_oz) if stripline else o.total_copper_mil  # interna sem plating
    args = (v["tipo"], v["w"], v["s"], v["h"], t, o.substrate_er, v["l"], v["tr"], v["v"],
            _ohms_or_matched(v["rs"], "Driver"), _ohms_or_matched(v["rl"], "Receptor"))
    global _LAST_XT
    r = crosstalk.crosstalk(*args, waveforms=True)
    _LAST_XT = {**r, "_t": t}
    pct = lambda x: f"{x:+.4f} V  ({100 * x / v['v']:+.2f} %)"  # noqa: E731
    if v["perdas"] == "sim":
        if not 0 <= v["tand"] < 1 or v["rug"] < 0:
            raise ValueError("tanδ deve estar entre 0 e 1 e a rugosidade ≥ 0")
        x = crosstalk.crosstalk_lossy(*args, tand=v["tand"], roughness_um=v["rug"], waveforms=True)
        _LAST_XT.update(t_ns=x["t_ns"], near_v=x["near_v"], far_v=x["far_v"], lossy_next_v=x["next_v"])
        rows = [
            ("NEXT com perdas", pct(x["next_v"])),
            ("FEXT com perdas", pct(x["fext_v"])),
            ("  sem perdas: NEXT / FEXT", f"{r['next_v']:+.4f} / {r['fext_v']:+.4f} V"),
            ("Subida na ponta distante", f"{x['far_risetime_ns'] * 1000:.0f} ps (10–90 %)"),
        ]
    else:
        rows = [
            ("NEXT (ponta próxima da vítima)", pct(r["next_v"])),
            ("FEXT (ponta distante da vítima)", pct(r["fext_v"]) + ("  (stripline: ~0)" if stripline else "")),
        ]
    return rows + [
        ("", ""),
        ("Kb (NEXT saturado, casado)", f"{r['kb']:.4f}"),
        ("Kf (FEXT, casado)", f"{r['kf']:+.4f}"),
        ("Comprimento de saturação", mil(r["lsat_mil"])),
        ("Atraso do trecho / defasagem dos modos", f"{r['td_ns'] * 1000:.1f} ps / {r['skew_ns'] * 1000:.1f} ps"),
        ("", ""),
        ("Zpar / Zímpar", f"{r['z_even']:.2f} / {r['z_odd']:.2f} Ω"),
        ("Z0 de cada trilha / Zdiff", f"{r['z0']:.2f} / {r['z_diff']:.2f} Ω"),
        ("Er efetivo par / ímpar", f"{r['er_even']:.3f} / {r['er_odd']:.3f}"),
        ("Lm/L, Cm/C", f"{r['kl']:.4f}, {r['kc']:.4f}"),
        ("Cobre usado", mil(t)),
    ]


def _bandwidth(v, o):
    lam = bandwidth.LAMBDA_FACTORS[v["lam"]]
    if v["im"] == "frequência":
        fd = bandwidth.frequency_domain_hz(v["f"] * 1e6, lambda_factor=lam)
        return [
            ("λ no ar", length(fd["lambda_air_m"])),
            (f"Comprimento máx. ({v['lam']} λ)", length(fd["max_length_m"])),
            ("", "IPC-2251 só vale com tempo de subida."),
        ]
    tr = v["tr"] * 1e-9
    ipc = bandwidth.ipc2251_max_length_m(tr, o.substrate_er, sr_factor=float(v["sr"]), passive_circuit=v["pc"])
    fd = bandwidth.frequency_domain(tr, lambda_factor=lam)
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
    h = ppm_xtal.hertz_to_ppm(v["fc"], v["fm"])
    return [
        ("Carga vista (C1, C2, parasita)", f"{c['based_on_c1_c2_pf']:.3f} pF"),
        ("C1 = C2 sugerido", f"{c['rule_of_thumb_pf']:.3f} pF"),
        ("", ""),
        ("PPM → Hz: variação", f"± {p['variation_hz']:.3f} Hz"),
        ("PPM → Hz: mínimo / máximo", f"{p['min_hz']:.3f} / {p['max_hz']:.3f} Hz"),
        ("Hz → PPM: variação", f"{h['variation_hz']:.3f} Hz  =  {h['ppm']:.2f} ppm"),
    ]


def _thermal(v, o):
    tj = thermal.junction_temperature(v["rth"], v["p"], o.ambient_temp_c)
    ths = thermal.heat_sink_temperature(v["rhs"], v["ph"], o.ambient_temp_c)
    return [
        ("Temperatura de junção (dispositivo)", f"{tj:.3f} °C"),
        ("Temperatura no dissipador", f"{ths:.3f} °C"),
        ("Ambiente (opções)", f"{o.ambient_temp_c:.1f} °C"),
    ]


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
    led_i = ohms_law.led_current(v["vs"], v["vl"], v["rl"])
    return [
        (f"V / I / R  (resolvendo {v['solve']})", f"{r['volts']:.4g} V  {r['amps']:.4g} A  {r['ohms']:.4g} Ω"),
        ("Potência", f"{r['watts']:.4g} W"),
        ("", ""),
        ("LED: resistor para a corrente pedida", f"{led['resistance_ohm']:.2f} Ω  ({led['power_w'] * 1000:.2f} mW)"),
        ("LED: corrente com o resistor dado", f"{led_i['current_a'] * 1000:.2f} mA  ({led_i['power_w'] * 1000:.2f} mW)"),
    ]


def _networks(v, o):
    vals = _num_list(v["vals"])
    ser = ohms_law.resistors_series_voltage(vals, v["vin"])
    par = ohms_law.resistors_parallel_voltage(vals, v["vin"])
    pi = ohms_law.pi_attenuator(v["db"], v["zi"], v["zo"])
    t = ohms_law.t_attenuator(v["db"], v["zi"], v["zo"])

    def each(xs, unit):
        return "  ".join(f"{x:.4g}" for x in xs) + f" {unit}"

    return [
        ("Série (R, L) / paralelo (C)", f"{ser['total_ohm']:.6g}"),
        ("Paralelo (R, L) / série (C)", f"{par['total_ohm']:.6g}"),
        ("", ""),
        (f"R em série com {v['vin']:g} V: corrente", f"{ser['amps']:.4g} A"),
        ("  tensão em cada", each(ser["volts_each"], "V")),
        ("  potência em cada", each(ser["watts_each"], "W")),
        (f"R em paralelo com {v['vin']:g} V: corrente", f"{par['amps']:.4g} A"),
        ("  corrente em cada", each(par["amps_each"], "A")),
        ("  potência em cada", each(par["watts_each"], "W")),
        ("", ""),
        ("Atenuador π: R1 / R2 (shunt)", f"{pi['r1_ohm']:.2f} Ω / {pi['r2_ohm']:.2f} Ω"),
        ("Atenuador π: R3 (série)", f"{pi['r3_ohm']:.2f} Ω"),
        ("Atenuador T: R1 / R2 (série)", f"{t['r1_ohm']:.2f} Ω / {t['r2_ohm']:.2f} Ω"),
        ("Atenuador T: R3 (shunt)", f"{t['r3_ohm']:.2f} Ω"),
    ]


def _conversion(v, o):
    d = conversion.distance_convert(v["d"], v["du"])
    if v["tu"] == "°C":
        temp = f"{conversion.c_to_f(v['t']):.2f} °F"
    else:
        temp = f"{conversion.f_to_c(v['t']):.2f} °C"
    mag, ang = conversion.rectangular_to_polar(v["re"], v["im"])
    re_, im_ = conversion.polar_to_rectangular(v["mag"], v["ang"])
    return [
        ("Distância", f"{d['mils']:.4f} mil  =  {d['mm']:.4f} mm"),
        ("", f"{d['in']:.5f} in  =  {d['um']:.2f} µm"),
        ("Temperatura", temp),
        ("Saída (dBm in + ganho − atenuador)", f"{conversion.dbm_chain(v['dbm'], v['g'], v['att']):.2f} dBm"),
        ("Ganho de tensão / volts de saída",
         f"{conversion.db_to_voltage_ratio(v['g']):.4f}  /  {conversion.volts_out(v['vin'], v['g']):.4f} V"),
        ("Retangular → polar", f"{mag:.4f} ∠ {ang:.4f}°"),
        ("Polar → retangular", f"{re_:.4f} {'+' if im_ >= 0 else '−'} j{abs(im_):.4f}"),
        ("Ângulo", f"{v['deg']:g}° = {conversion.degrees_to_radians(v['deg']):.6f} rad"),
        ("", f"{v['deg']:g} rad = {conversion.radians_to_degrees(v['deg']):.4f}°"),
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
    r = padstack.thru_hole_pad(v["hole"], v["ring"], v["iso"], plated=v["style"] == "metalizado", hole_type=v["type"])
    rows = [
        ("Pad camada externa", mil(r["external_layer_pad"])),
        ("Pad interno (sinal)", mil(r["internal_signal_pad"])),
        ("Pad interno (plano)", mil(r["internal_plane_pad"])),
    ]
    if r["spoke_width"] is None:
        return rows + [("", "Furo não metalizado: sem alívio térmico.")]
    return rows + [
        ("Alívio térmico: Ø externo", mil(r["thermal_outer_diameter"])),
        ("Alívio térmico: Ø interno", mil(r["thermal_inner_diameter"])),
        ("Largura do raio (spoke)", mil(r["spoke_width"])),
    ]


def _bga_land(v, o):
    r = padstack.bga_land(float(v["ball"]))
    return [
        ("Land nominal", f"{r['land_mm']:.2f} mm"),
        ("Variação do land", f"{r['land_min_mm']:.2f} a {r['land_max_mm']:.2f} mm"),
        ("", "A IPC-7351A usa o maior valor da variação."),
    ]


def _between_th(v, o):
    fn = padstack.conductor_between_th_pads if v["n"] == "1" else padstack.two_conductors_between_th_pads
    r = fn(v["d"], v["w"], v["s"], v["hole"], v["ar"])
    rows = [("Pad máximo", mil(r["max_pad_diameter"])), ("Anel anular resultante", mil(r["annular_ring"]))]
    if not r["ring_ok"]:
        rows.append(("", "⚠ anel menor que o mínimo permitido"))
    return rows


def _between_bga(v, o):
    fn = padstack.conductor_between_bga_pads if v["n"] == "1" else padstack.two_conductors_between_bga_pads
    return [("Largura máxima do condutor", mil(fn(v["d"], v["land"], v["s"])["max_conductor_width"]))]


def _corner(v, o):
    r = padstack.corner_to_corner(v["a"], v["b"])
    return [
        ("Distância entre cantos", mil(r["diagonal"])),
        ("Broca mínima / máxima sugerida", f"{r['min_drill']:g} / {r['max_drill']:g} mil"),
    ]


_VIA_SETS = {"2 camadas": "2layer", "multicamada": "multi", "microvia": "microvia"}


def _opt(x, fmt, unit=""):
    return "—" if x is None else f"{x:{fmt}} {unit}".strip()


def _via(v, o):
    r = via.via_properties(
        v["d"], v["pad"], v["ap"], v["h"], v["t"], layer_set=_VIA_SETS[v["ls"]], er=o.substrate_er,
        temp_rise_c=o.temp_rise_c, ambient_c=o.ambient_temp_c, via_count=v["n"], ipc_version=o.ipc_version,
    )
    rows = [
        ("Razão de aspecto", f"{r['aspect_ratio']:.2f}:1" + ("  ⚠ acima do limite" if r["aspect_ratio_exceeded"] else "")),
        ("Capacitância", _opt(r["capacitance_pf"], ".4f", "pF")),
        ("Indutância", _opt(r["inductance_nh"], ".4f", "nH")),
        ("Impedância", _opt(r["impedance_ohm"], ".3f", "Ω")),
        ("Ressonância", _opt(r["resonant_freq_mhz"], ".3f", "MHz")),
        ("Resposta ao degrau (T10-90)", _opt(r["step_response_ps"], ".4f", "ps")),
        ("Resistência DC", f"{r['resistance_ohm']:.5f} Ω"),
        ("", ""),
        (f"Corrente p/ +{o.temp_rise_c:g} °C", f"{r['current_a']:.4f} A"),
        ("Seção do cobre", f"{r['area_sq_mil']:.2f} mil²"),
        ("Potência", f"{r['power_w']:.5f} W  ({r['power_dbm']:.4f} dBm)"),
        ("Queda de tensão", f"{r['voltage_drop_mv']:.4f} mV"),
        ("Temperatura da via", f"{r['via_temp_c']:.1f} °C"),
        ("Resistência térmica", f"{r['thermal_resistance_c_w']:.1f} °C/W"),
        (f"  com {v['n']} vias em paralelo", f"{r['thermal_resistance_per_via_c_w']:.1f} °C/W"),
    ]
    return rows


def _diff_via(v, o):
    r = via.differential_via(v["d"], v["hh"], v["ww"], v["s"], er=o.substrate_er, anisotropy_pct=v["an"],
                             baud_gbd=v["baud"], pair_z_ohm=v["z0"])
    return [
        ("Dk médio / Er efetivo", f"{r['dk_avg']:.3f} / {r['er_effective']:.3f}"),
        ("Zodd", f"{r['odd_mode_impedance_ohm']:.3f} Ω"),
        ("Zdiff", f"{r['differential_impedance_ohm']:.3f} Ω"),
        ("Perda de inserção vs par", f"{r['insertion_loss_db']:.4f} dB"),
        ("Comprimento máx. do stub", mil(r["max_stub_length_mil"])),
    ]


_PLANES = {"não": None, "0.5oz / 1oz": "1oz", "2oz": "2oz"}


def _conductor_props(v, o):
    method = {"2152_mod": "ipc2152_mod", "2152": "ipc2152", "2221": "ipc2221"}[o.ipc_version]
    common = dict(
        method=method, internal=v["layer"] == "interna", base_copper_oz=o.base_copper_oz,
        plating_oz=o.plating_oz, temp_rise_c=o.temp_rise_c, ambient_c=o.ambient_temp_c,
        material_tg_c=o.substrate_tg, freq_mhz=v["f"],
    )
    if v["solve"] == "largura" and method == "ipc2152_mod":
        r = conductor_properties.conductor_width_mod(
            v["i"], v["l"], etch_factor=o.etch_factor, pcb_thickness_mil=v["pcb"], plane=_PLANES[v["plane"]],
            plane_distance_mil=v["dist"], parallel_count=v["n"], material=o.material,
            **{k: x for k, x in common.items() if k != "method"},
        )
        rows = [("Largura da base (layout)", mil(r["width_mil"]))]
        if r["limited"]:
            rows.append(("", "a trilha mínima já leva essa corrente: use o mínimo do fabricante"))
    elif v["solve"] == "largura":
        r = conductor_properties.conductor_width(v["i"], v["l"], **common)
        rows = [("Largura necessária (média da seção)", mil(r["width_mil"]))]
    else:
        r = conductor_properties.conductor_properties(
            v["w"], v["l"], etch_factor=o.etch_factor, load_current_a=v["iload"],
            pcb_thickness_mil=v["pcb"], plane=_PLANES[v["plane"]], plane_distance_mil=v["dist"],
            parallel_count=v["n"], material=o.material, **common,
        )
        rows = [(f"Corrente p/ +{o.temp_rise_c:g} °C", f"{r['current_a']:.4f} A")]
    rows += [
        ("Seção total", f"{r['area_sq_mil']:.2f} mil²"),
        ("Resistência DC", f"{r['resistance_ohm']:.5f} Ω"),
        ("Potência", f"{r['power_w']:.5f} W  ({r['power_dbm']:.4f} dBm)"),
        ("Queda de tensão", f"{r['voltage_drop_v']:.5f} V"),
    ]
    if v["solve"] == "corrente":
        rows += [
            (f"Com {v['iload']:g} A de carga: queda", f"{r['loaded_voltage_drop_v']:.5f} V"),
            ("  temperatura do condutor", f"{r['loaded_temp_c']:.1f} °C"),
            ("Densidade de corrente", f"{r['current_density_a_per_sq_mil']:.4f} A/mil²"),
        ]
    if math.isfinite(r["skin_depth_mil"]):
        rows.append(("Profundidade de pele", f"{r['skin_depth_mil']:.5f} mil  ({r['skin_depth_pct']:.2f} %)"))
    if r["tg_exceeded"]:
        rows.append(("", f"⚠ ambiente + elevação acima do Tg ({o.substrate_tg:g} °C)"))
    return rows


_FREQ = ["GHz", "MHz", "KHz", "Hz"]

# (título, campos, cálculo, nota). Campo: (chave, rótulo, padrão[, opções]).
TABS = [
    ("Er Effective", [("w", "Largura W (mil)", 17.0), ("h", "Altura H (mil)", 10.0), ("f", "Frequência (MHz)", 500.0)],
     _er_eff, "Hammerstad & Jensen com espessura de cobre e dispersão de Kirschning & Jansen."),
    ("Impedância", [("tipo", "Tipo", "Microstrip", _LINE_TYPES), ("w", "Largura W (mil)", 17.0),
                    ("h", "Altura H / H1 (mil)", 10.0), ("x", "H2 / C / gap G (mil)", 8.0),
                    ("f", "Frequência (MHz, só microstrip)", 500.0),
                    ("formula", "Fórmula (Stripline Asym)", "Default", list(_ASYM_FORMULAS))],
     _impedance, "Microstrip: W, H, f (cobre base + plating). Embed: H1 = dielétrico total, H2 = altura do "
     "condutor. Stripline: H = condutor a cada plano. Asym: H1/H2 = condutor a cada plano. Dual: H e C. "
     "Coplanar: H e gap G (sem cobre). Internas usam só o cobre base."),
    ("Par diferencial", [("tipo", "Tipo", "Edge Cpld Ext", list(_PAIR_TYPES)), ("w", "Largura W (mil)", 10.0),
                         ("s", "Espaçamento S (mil)", 5.0), ("h", "Altura H / H1 (mil)", 15.0),
                         ("h2", "H2 (mil, Int Asym / Embed)", 5.0), ("v", "Tensão aplicada (V)", 1.0),
                         ("l", "Comprimento acoplado (mil)", 100.0), ("tr", "Tempo de subida (ns)", 1.0),
                         ("proto", "Protocolo", differential.PROTOCOLS[0]["name"], list(_PROTOCOLS)),
                         ("alvo", "Zdiff alvo (Ω, só Custom)", 100.0),
                         ("tol", "Tolerância ± (%)", "12.5", [show_default(x) for x in differential.TOLERANCES_PCT])],
     _diff_pair, "Int Sym e broadside: H = plano a plano (broadside: S = separação vertical). Int Asym: H1 abaixo, "
     "H2 acima. Embed: H1 = altura do condutor, H2 = dielétrico total. Fórmulas válidas em 0,1 < W/H, S/H < 3."),
    ("Crosstalk (NEXT / FEXT)", [("tipo", "Geometria", "microstrip", ["microstrip", "stripline"]),
                                 ("w", "Largura W (mil)", 6.0), ("s", "Espaçamento S, borda a borda (mil)", 6.0),
                                 ("h", "H: dielétrico (microstrip) ou plano a plano (stripline), mil", 5.0),
                                 ("l", "Comprimento acoplado (mil)", 2000.0),
                                 ("tr", "Tempo de subida da agressora (ns)", 0.5),
                                 ("v", "Amplitude do sinal na agressora (V)", 3.3),
                                 ("rs", "Driver (Ω, Z0 = casado)", "Z0"),
                                 ("rl", "Receptor (Ω, Z0 = casado, ou aberto)", "Z0"),
                                 ("perdas", "Perdas e dispersão", "sim", ["sim", "não"]),
                                 ("tand", "tanδ (Df) do dielétrico a 1 GHz", 0.02),
                                 ("rug", "Rugosidade do cobre (µm rms)", 0.5)],
     _crosstalk, "Duas trilhas paralelas, driver e receptor iguais nas duas. Modos par/ímpar por Kirschning & "
     "Jansen (microstrip) e Cohn (stripline, trilhas centradas), com todas as reflexões. Com perdas: dispersão "
     "de K&J, Dk/Df causais (Djordjevic-Sarkar, Er das opções a 1 GHz), cobre com efeito pelicular e "
     "rugosidade, resolvido por FFT. Conferido contra atlc, qucsator e SPICE. Er e cobre vêm das opções."),
    ("Banda / compr. máx.", [("im", "Entrada", "tempo de subida", ["tempo de subida", "frequência"]),
                             ("tr", "Tempo de subida (ns)", 1.0), ("f", "Frequência (MHz)", 100.0),
                             ("sr", "Fator de Sr", "0.25", [show_default(x) for x in bandwidth.SR_FACTORS]),
                             ("pc", "Circuito passivo", "microstrip", ["microstrip", "stripline"]),
                             ("lam", "Fração de λ", "1/7", list(bandwidth.LAMBDA_FACTORS))],
     _bandwidth, "Er vem das opções. Use o campo da entrada escolhida."),
    ("Propriedades do condutor", [("solve", "Resolver", "corrente", ["corrente", "largura"]),
                                  ("layer", "Camada", "externa", ["externa", "interna"]),
                                  ("w", "Largura (mil)", 50.0), ("i", "Corrente desejada (A, p/ largura)", 10.0),
                                  ("l", "Comprimento (mil)", 1000.0),
                                  ("pcb", "Espessura da placa (mil)", 62.0),
                                  ("plane", "Plano de cobre", "não", list(_PLANES)),
                                  ("dist", "Distância ao plano (mil)", 10.0),
                                  ("n", "Condutores em paralelo", 1), ("f", "Frequência (MHz, 0 = DC)", 1.0),
                                  ("iload", "Corrente de carga (A)", 5.0)],
     _conductor_props, "Corrente × elevação de temperatura. Norma, cobre, etch, ambiente, elevação e Tg vêm das "
     "opções. Placa, plano e paralelos só contam na IPC-2152 com modificadores; camada interna não tem plating."),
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
                       ("fc", "Frequência central (Hz)", 50000000.0), ("ppm", "Tolerância (ppm)", 25.0),
                       ("fm", "Frequência medida (Hz)", 50001250.0)],
     _xtal, ""),
    ("Térmico", [("rth", "Rth do dispositivo (°C/W)", 3.0), ("p", "Potência no dispositivo (W)", 5.0),
                 ("rhs", "Rth do dissipador (°C/W)", 25.0), ("ph", "Potência no dissipador (W)", 5.0)],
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
                    ("il", "LED: corrente desejada (mA)", 10.0), ("rl", "LED: resistor existente (Ω)", 300.0)],
     _ohm, "O campo que está sendo resolvido é ignorado."),
    ("Associações / atenuadores", [("vals", "Valores (separe com ;)", "100; 220; 330"),
                                   ("vin", "Tensão aplicada (V)", 5.0), ("db", "Atenuação (dB)", 3.0),
                                   ("zi", "Zin (Ω)", 50.0), ("zo", "Zout (Ω)", 50.0)],
     _networks, "Com Zin ≠ Zout, abaixo da perda mínima saem resistores negativos (como no Saturn)."),
    ("Conversões", [("d", "Distância", 10.0), ("du", "Unidade", "mils", ["mils", "mm", "in", "um"]),
                    ("t", "Temperatura", 72.0), ("tu", "Unidade", "°F", ["°F", "°C"]),
                    ("dbm", "Potência de entrada (dBm)", -60.0), ("g", "Ganho (dB)", 23.0),
                    ("att", "Atenuador (dB)", 10.0), ("vin", "Tensão de entrada (V)", 1.0),
                    ("re", "Real", 50.0), ("im", "Imaginário", 0.0),
                    ("mag", "Módulo", 50.0), ("ang", "Ângulo (°)", 0.0), ("deg", "Ângulo a converter", 1.0)],
     _conversion, "Retangular → polar usa atan(Im/Re) sem ajuste de quadrante, como o Saturn."),
    ("Fios AWG", [("awg", "Bitola", "4/0", mechanical.AWG_LIST), ("a", "Carga (A)", 5.0),
                  ("l", "Comprimento (ft)", 10.0)], _wire, ""),
    ("Via", [("ls", "Tipo de via", "multicamada", list(_VIA_SETS)),
             ("d", "Furo acabado (mil)", 10.0), ("pad", "Pad interno (mil)", 20.0),
             ("ap", "Abertura no plano (mil)", 40.0), ("h", "Altura da via (mil)", 62.0),
             ("t", "Espessura do plating (mil)", 1.0), ("n", "Nº de vias (térmica)", 10)],
     _via, "Er, elevação, ambiente e norma de corrente vêm das opções."),
    ("Vias diferenciais / stub", [("d", "Furo de broca (mil)", 10.0), ("hh", "Abertura no plano H (mil)", 40.0),
                                  ("ww", "Abertura no plano W (mil)", 62.0), ("s", "Espaçamento entre vias (mil)", 60.0),
                                  ("an", "Anisotropia (%)", 18.0), ("baud", "Taxa (GBaud)", 1.0),
                                  ("z0", "Z do par diferencial (Ω)", 100.0)],
     _diff_via, "Simonovich, Method of Modeling Differential Vias. Use o diâmetro da broca, não o acabado."),
    ("Padstack: pad passante", [("hole", "Furo (mil)", 32.0),
                                ("type", "Tipo de furo", "Custom", list(padstack.HOLE_TYPES)),
                                ("style", "Pad", "metalizado", ["metalizado", "não metalizado"]),
                                ("ring", "Anel anular (mil)", 12.0), ("iso", "Isolação do alívio (mil)", 12.0)],
     _padstack, "Tipos pré-definidos (Std Tooling, NP MTG) são não metalizados e ignoram o furo digitado."),
    ("Padstack: land BGA", [("ball", "Esfera nominal (mm)", "0.75", [f"{b:.2f}" for b in padstack.BGA_BALLS_MM])],
     _bga_land, "IPC-7351."),
    ("Padstack: condutor entre pads TH", [("n", "Condutores", "1", ["1", "2"]),
                                          ("d", "Distância entre pads (mil)", 100.0),
                                          ("w", "Largura do condutor (mil)", 12.0), ("s", "Espaçamento (mil)", 12.0),
                                          ("hole", "Furo (mil)", 32.0), ("ar", "Anel mínimo (mil)", 7.0)],
     _between_th, ""),
    ("Padstack: condutor entre pads BGA", [("n", "Condutores", "1", ["1", "2"]),
                                           ("d", "Distância entre pads (mil)", 40.0),
                                           ("land", "Diâmetro do land (mil)", 13.0), ("s", "Espaçamento (mil)", 6.0)],
     _between_bga, ""),
    ("Padstack: canto a canto", [("a", "Lado a (mil)", 100.0), ("b", "Lado b (mil)", 100.0)],
     _corner, "Pino quadrado/retangular: diagonal e broca sugerida."),
]


IPC_VERSIONS = {"IPC-2152 c/ modificadores": "2152_mod", "IPC-2152 s/ modificadores": "2152", "IPC-2221": "2221"}

OPTION_FIELDS = [
    ("base", "Cobre base (oz)", "0.5", [show_default(x) for x in BASE_COPPER_OZ]),
    ("plating", "Plating (oz, 0 = sem)", "1", [show_default(x) for x in PLATING_OZ]),
    ("etch", "Fator de etch", "2:1", ["2:1", "1:1", "none"]),
    ("material", "Substrato", MATERIALS[0]["name"], [m["name"] for m in MATERIALS]),
    ("er", "Er", 4.6),
    ("tg", "Tg (°C)", 130.0),
    ("ambient", "Ambiente (°C)", 22.0),
    ("rise", "Elevação de temperatura (°C)", 20.0),
    ("ipc", "Norma de corrente", "IPC-2152 c/ modificadores", list(IPC_VERSIONS)),
    ("units", "Unidades de comprimento", "mil", ["mil", "mm"]),
]

TABLES = {
    "Brocas": (mechanical.drill_chart, ["drill", "dia_in", "dia_mm"]),
    "Parafusos imperiais": (mechanical.screws_imperial, None),
    "Parafusos métricos": (mechanical.screws_metric, None),
}

ERRORS = (ValueError, ZeroDivisionError, OverflowError)


def parse_values(fields, texts: dict[str, str]) -> dict:
    """Converte os textos digitados conforme o tipo do padrão de cada campo."""
    out = {}
    for key, label, default, *choices in fields:
        s = texts[key].strip()
        kind = str if choices or isinstance(default, str) else type(default)
        try:
            out[key] = s if kind is str else kind(s.replace(",", "."))
        except ValueError:
            raise ValueError(f"valor inválido em “{label}”") from None
        if kind is float and not math.isfinite(out[key]):
            raise ValueError(f"valor inválido em “{label}”")
    return out


def make_options(texts: dict[str, str]) -> StackupOptions:
    try:
        v = parse_values(OPTION_FIELDS, texts)
    except ValueError as e:
        raise ValueError(f"Opções: {e}") from None
    return StackupOptions(
        base_copper_oz=float(v["base"]),
        plating_oz=float(v["plating"]),
        etch_factor=v["etch"],
        substrate_er=v["er"],
        ambient_temp_c=v["ambient"],
        temp_rise_c=v["rise"],
        substrate_tg=v["tg"],
        material=v["material"],
        ipc_version=IPC_VERSIONS[v["ipc"]],
        units="metric" if v["units"] == "mm" else "imperial",
    )


def material_values(name: str) -> dict[str, str]:
    """Er e Tg do substrato, para preencher as opções ao escolher o material."""
    m = next((m for m in MATERIALS if m["name"] == name), None)
    return {"er": show_default(m["er"]), "tg": show_default(m["tg"])} if m else {}


def table_rows(name: str) -> tuple[list[str], list[list]]:
    load, cols = TABLES[name]
    rows = load()
    cols = cols or list(rows[0])
    return cols, [[r.get(c, "") for c in cols] for r in rows]


_MIL_WORD = re.compile(r"\bmil\b")


def is_length(label: str) -> bool:
    """Campos de comprimento são os que têm 'mil' no rótulo (convertidos em mm)."""
    return bool(_MIL_WORD.search(label))


def unit_label(label: str, metric: bool) -> str:
    return _MIL_WORD.sub("mm", label) if metric else label


def convert_lengths(fields, texts: dict[str, str], to_metric: bool) -> dict[str, str]:
    """Converte os comprimentos já digitados ao trocar mil ↔ mm (o resto fica igual)."""
    out = dict(texts)
    k = MIL_TO_MM if to_metric else 1 / MIL_TO_MM
    for key, label, *_ in fields:
        if is_length(label):
            try:
                out[key] = f"{float(texts[key].replace(',', '.')) * k:.6g}"
            except ValueError:
                pass  # texto inválido fica como está (o erro aparece no cálculo)
    return out


def _values_in_mil(index: int, texts: dict[str, str], opts: StackupOptions) -> dict:
    global _METRIC
    fields = TABS[index][1]
    v = parse_values(fields, texts)
    _METRIC = opts.units == "metric"
    if _METRIC:
        for key, label, *_ in fields:
            if is_length(label):
                v[key] = v[key] / MIL_TO_MM
    return v


def calculate(index: int, texts: dict[str, str], opts: StackupOptions) -> list[tuple[str, str]]:
    """Roda a calculadora TABS[index]; erros de entrada sobem como ERRORS.

    Os textos estão na unidade das opções; o cálculo é sempre em mil.
    """
    return TABS[index][2](_values_in_mil(index, texts, opts), opts)


def calculate_with_figure(index: int, texts: dict[str, str], opts: StackupOptions):
    """(linhas, figura ou None): a figura ilustra o cálculo com os mesmos valores."""
    v = _values_in_mil(index, texts, opts)
    rows = TABS[index][2](v, opts)
    draw = figures.FIGURES.get(TABS[index][0])
    if draw is None:
        return rows, None
    try:
        return rows, draw(v, opts, rows)
    except Exception:  # ponytail: um bug de desenho não pode derrubar a página; tests/test_figures.py cobre
        return rows, None
