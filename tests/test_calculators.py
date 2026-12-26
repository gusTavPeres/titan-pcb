import pytest

from titan_pcb.er_effective import calc_er_effective
from titan_pcb import conversion, reactance, wavelength, fusing, embedded_resistor
from titan_pcb import ppm_xtal, thermal, planar_inductor, pdn, ohms_law
from titan_pcb import padstack, spacing, mechanical, bandwidth


def test_er_effective_default_and_sweeps():
    # Valores verificados contra o Saturn PCB Toolkit V8.48
    assert calc_er_effective(17, 10, 4.6, 500.0, copper_mil=2.1).er_effective == pytest.approx(3.2802477, rel=1e-6)
    # varredura de largura (H=10, T=2.1, Er=4.6, f=0)
    obs_w = {
        1: 2.6292, 2: 2.7216, 5: 2.9058, 10: 3.0989,
        17: 3.2799, 20: 3.3402, 50: 3.7061, 100: 3.9774, 1000: 4.4771,
    }
    for w, expected in obs_w.items():
        got = calc_er_effective(w, 10, 4.6, 0.0, copper_mil=2.1).er_effective
        assert got == pytest.approx(expected, abs=5e-5), (w, got, expected)
    # varredura de espessura de cobre (W=17, H=10)
    obs_t = {0.7: 3.3633, 1.4: 3.3172, 1.75: 3.2977, 2.1: 3.2799, 2.8: 3.2481, 3.5: 3.2205, 4.2: 3.1958, 4.9: 3.1737, 8.4: 3.0876}
    for t, expected in obs_t.items():
        got = calc_er_effective(17, 10, 4.6, 0.0, copper_mil=t).er_effective
        assert got == pytest.approx(expected, abs=5e-5), (t, got, expected)
    # frequência
    obs_f = {0: 3.2799, 1: 3.2799, 1000: 3.2810, 10000: 3.3135, 50000: 3.5509, 100000: 3.8489}
    for f, expected in obs_f.items():
        got = calc_er_effective(17, 10, 4.6, f, copper_mil=2.1).er_effective
        assert got == pytest.approx(expected, abs=5e-5), (f, got, expected)


def test_conversion():
    d = conversion.distance_convert(10, "mils")
    assert d["mm"] == pytest.approx(0.254)
    assert d["in"] == pytest.approx(0.01)
    assert d["um"] == pytest.approx(254.0)
    assert conversion.db_to_voltage_ratio(23) == pytest.approx(14.125375446, rel=1e-9)
    assert conversion.dbm_chain(-60, 23, 10) == pytest.approx(-47)
    assert conversion.volts_out(1, 23) == pytest.approx(14.125375446, rel=1e-9)
    assert conversion.degrees_to_radians(1) == pytest.approx(0.0174532777778, rel=1e-9)
    mag, ang = conversion.rectangular_to_polar(50, 0)
    assert mag == pytest.approx(50)
    assert ang == pytest.approx(0)


def test_reactance():
    r = reactance.calculate(1, 1, 1)
    assert r["xc_ohm"] == pytest.approx(0.1591550775, rel=1e-6)
    assert r["xl_ohm"] == pytest.approx(6283.18, rel=1e-6)
    assert r["fres_hz"] == pytest.approx(5032.9254616, rel=1e-6)


def test_wavelength():
    r = wavelength.calculate(10)  # 10 ns, Er=4
    assert r["wavelength_in"] == pytest.approx(59.0142634, rel=1e-6)
    assert r["wavelength_m"] == pytest.approx(1.49896229, rel=1e-6)


def test_fusing_current():
    r = fusing.fusing_current(10, 1)
    assert r["area_sq_mil"] == pytest.approx(18.795, rel=1e-9)
    assert r["current_a"] == pytest.approx(3.5147, abs=1e-3)


def test_embedded_resistor():
    r = embedded_resistor.embedded_resistor(25, 100, 50)
    assert r["area"] == pytest.approx(5000)
    assert r["resistance_ohm"] == pytest.approx(50)


def test_ppm_xtal():
    r = ppm_xtal.xtal_capacitors(10, 3, 14, 14)
    assert r["based_on_c1_c2_pf"] == pytest.approx(10)
    assert r["rule_of_thumb_pf"] == pytest.approx(14)
    p = ppm_xtal.ppm_to_hertz(50_000_000, 25)
    assert p["variation_hz"] == pytest.approx(1250)
    assert p["max_hz"] == pytest.approx(50_001_250)
    assert p["min_hz"] == pytest.approx(49_998_750)
    h = ppm_xtal.hertz_to_ppm(32000, 32001)
    assert h["variation_hz"] == pytest.approx(1)
    assert h["ppm"] == pytest.approx(31.25)


def test_thermal():
    assert thermal.junction_temperature(3, 5, 22) == pytest.approx(37)
    assert thermal.junction_temperature(25, 5, 22) == pytest.approx(147)


def test_planar_inductor():
    r = planar_inductor.planar_inductor(5, 10, 10, 350)
    assert r["inner_diameter"] == pytest.approx(170)
    assert r["fill_factor"] == pytest.approx(0.346153846, rel=1e-9)
    assert r["inductance_nh"] == pytest.approx(248.5936, rel=1e-4)


def test_pdn():
    assert pdn.target_impedance(5, 2, 50, 5) == pytest.approx(0.25)
    c = pdn.plane_capacitance_pf(5, 2, 4.6)
    assert c == pytest.approx(2587.5)
    assert pdn.plane_reactance_ohm(c, 1e6) == pytest.approx(61.5092, rel=1e-4)


def test_ohms_law():
    r = ohms_law.ohm_law(solve_for="volts", amps=1, ohms=12)
    assert r["volts"] == pytest.approx(12)
    assert r["watts"] == pytest.approx(12)
    led = ohms_law.led_resistor(5, 2, 0.01)
    assert led["resistance_ohm"] == pytest.approx(300)
    assert ohms_law.resistors_series([1, 2, 3]) == pytest.approx(6)
    assert ohms_law.resistors_parallel([2, 2]) == pytest.approx(1)
    assert ohms_law.capacitors_series([2, 2]) == pytest.approx(1)
    assert ohms_law.inductors_parallel([2, 2]) == pytest.approx(1)
    pi = ohms_law.pi_attenuator(3, 50)
    t = ohms_law.t_attenuator(3, 50)
    assert pi["r_series_ohm"] > 0 and t["r_shunt_ohm"] > 0


def test_padstack():
    r = padstack.thru_hole_pad(32, 12, 12)
    assert r["external_layer_pad"] == pytest.approx(56)
    assert r["internal_signal_pad"] == pytest.approx(56)
    assert r["thermal_outer_diameter"] == pytest.approx(80)
    assert r["thermal_inner_diameter"] == pytest.approx(56)


def test_spacing():
    assert spacing.spacing_mil("0 -15V", "B1 - Bare PCB") == pytest.approx(1.97)
    assert spacing.spacing_mil("0 -15V", "B2 - Bare PCB") == pytest.approx(3.94)
    assert spacing.spacing_mil("101 - 150V", "B3 - Bare PCB") == pytest.approx(125.98)
    assert spacing.spacing_mil("> 500V", "B1 - Bare PCB") == pytest.approx(9.9409)
    assert spacing.spacing_mil("> 500V", "A8 - Assembly") == pytest.approx(118.3502)
    # tabela completa presente
    assert len(spacing.VOLTAGE_RANGES) == 10
    assert len(spacing.DEVICE_TYPES) == 8


def test_mechanical():
    w = mechanical.wire_gauge("4/0")
    assert w["diameter_in"] == pytest.approx(0.46)
    assert w["ohms_per_1000ft"] == pytest.approx(0.05)
    assert w["max_amps_chassis"] == pytest.approx(380)
    assert w["max_amps_power_700cmil"] == pytest.approx(302.285714, rel=1e-6)
    assert w["voltage_drop_v"] == pytest.approx(0.0025)
    w7 = mechanical.wire_gauge("7")
    assert w7["diameter_in"] == pytest.approx(0.1443)
    assert w7["ohms_per_1000ft"] == pytest.approx(0.50)
    assert w7["max_amps_chassis"] == pytest.approx(89)
    assert w7["max_amps_power_700cmil"] == pytest.approx(29.746414, rel=1e-6)
    assert len(mechanical.AWG_LIST) == 44
    assert len(mechanical.drill_chart()) > 0
    assert len(mechanical.screws_metric()) > 0
    assert len(mechanical.screws_imperial()) > 0


def test_bandwidth():
    assert bandwidth.bandwidth_hz(1e-9) == pytest.approx(350e6, rel=1e-9)
    assert bandwidth.propagation_speed(4.6) == pytest.approx(139_778_954.2796, rel=1e-9)
    ipc = bandwidth.ipc2251_max_length_m(1e-9, 4.6)
    assert ipc["max_length_m"] / 0.0254 == pytest.approx(1.77221, abs=2e-5)
    fd = bandwidth.frequency_domain(1e-9)
    assert fd["lambda_air_m"] / 0.0254 == pytest.approx(33.72244, abs=1e-4)
    assert fd["max_length_m"] / 0.0254 == pytest.approx(4.81749, abs=1e-4)


def test_conductor_impedance_microstrip():
    from titan_pcb.conductor_impedance import microstrip_impedance
    from titan_pcb.crosstalk import _hj_z_air
    from titan_pcb.er_effective import calc_er_effective, z01
    # O Saturn fixa em 2π um termo de Hammerstad & Jensen que varia com W/H e mostra 1 a 3 % a mais;
    # desde a 1.7 usamos o publicado. k é essa diferença exata: com ela, os números dele voltam.
    # (W, H, f MHz) -> Saturn V8.48: Zo, Lo, Co, Tpd (Er 4.6, cobre 2.1 mil)
    ref = {
        (17, 10, 500): (50.7426, 7.7883, 3.0248, 153.4869),
        (17, 10, 0.001): (50.7370, 7.7870, 3.0250, 153.4779),
        (5, 10, 0.001): (84.7530, 12.2435, 1.7045, 144.4611),
        (50, 10, 0.001): (25.4547, 4.1528, 6.4093, 163.1463),
        (17, 10, 10000): (51.2240, 7.9020, 3.0115, 154.2634),
    }
    for (w, h, f), expected in ref.items():
        r = microstrip_impedance(w, h, 4.6, f, 2.1)
        u = calc_er_effective(w, h, 4.6, f, copper_mil=2.1).u_effective
        k = z01(u) / _hj_z_air(u)
        assert 1 < k < 1.04
        got = (r["zo_ohm"] * k, r["lo_nh_in"] * k, r["co_pf_in"] / k, r["tpd_ps_in"])
        assert got == pytest.approx(expected, abs=6e-5), (w, h, f, got)


def test_planar_inductor_width_ne_spacing():
    # Saturn V8.48 com W != S: din = dout - 2nW - 2(n-1)S
    ref = {(5, 5, 10, 350): (220, 326.8775), (3, 20, 8, 400): (248, 132.3258), (4, 6, 15, 500): (362, 357.4349)}
    for args, (din, l_nh) in ref.items():
        r = planar_inductor.planar_inductor(*args)
        assert r["inner_diameter"] == pytest.approx(din)
        assert r["inductance_nh"] == pytest.approx(l_nh, abs=1e-4)
    with pytest.raises(ValueError):
        planar_inductor.planar_inductor(20, 10, 10, 350)  # não cabe


def test_spacing_above_500v():
    # Saturn V8.48 em 1000 V e 2500 V (base + valor por volt da IPC-2221)
    ref = {
        "B1 - Bare PCB": (59.0550, 206.6925), "B2 - Bare PCB": (196.8502, 492.1252),
        "B3 - Bare PCB": (984.2520, 2460.6300), "B4 - Bare PCB": (123.0250, 303.1300),
        "B5 - Bare PCB": (91.5311, 271.6361), "A6 - Assembly": (91.5311, 271.6361),
        "A7 - Assembly": (119.0901, 299.1951), "A8 - Assembly": (238.1885, 598.4240),
    }
    for dev, (v1000, v2500) in ref.items():
        assert spacing.spacing_for_voltage(1000, dev) == pytest.approx(v1000, abs=2e-4)
        assert spacing.spacing_for_voltage(2500, dev) == pytest.approx(v2500, abs=2e-4)
    assert spacing.range_for_voltage(15) == "0 -15V"
    assert spacing.range_for_voltage(15.5) == "16 - 30V"
    assert spacing.range_for_voltage(500) == "301 - 500V"
    assert spacing.spacing_for_voltage(12, "B1 - Bare PCB") == pytest.approx(1.97)
    with pytest.raises(ValueError):
        spacing.spacing_mil("> 500V", "B1 - Bare PCB", 400)


def test_gui_all_tabs_compute(tmp_path, monkeypatch):
    tk = pytest.importorskip("tkinter")
    from titan_pcb import forms, gui, i18n
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("sem display")
    monkeypatch.setattr(gui, "SETTINGS", tmp_path / "settings.json")
    i18n.set_language("pt")
    try:
        app = gui.App(root)
        for tab in app.tabs:
            assert tab.shown and not tab.shown.startswith("⚠"), tab.shown
        # Er Effective padrão = 3.2802, e erro de entrada aparece sem exceção
        assert "3.2802" in app.tabs[0].shown
        app.tabs[0].vars["w"].set("abc")
        assert app.tabs[0].shown.startswith("⚠")
        # trocar o substrato muda o Er de todas as abas
        app.opts["material"].set(forms.MATERIALS[1]["name"])
        assert app.options().substrate_er == forms.MATERIALS[1]["er"]
        # mil -> mm converte o digitado e o resultado não muda
        app.tabs[0].vars["w"].set("17")
        app.opts["units"].set("mm")
        assert app.tabs[0].vars["w"].get() == "0.4318"
        assert "mm" in app.tabs[0].vars["w"].label.cget("text")
        app.opts["material"].set(forms.MATERIALS[0]["name"])
        assert "3.2802" in app.tabs[0].shown
        app.opts["units"].set("mil")
        assert app.tabs[0].vars["w"].get() == "17"
        # inglês: a janela é refeita, o digitado e as escolhas continuam, e a escolha fica gravada
        app.tabs[3].vars["perdas"].set("não")
        app.opts["lang"].set("English")
        root.update()
        app = next(w for w in root.winfo_children() if isinstance(w, gui.App))
        assert app.tabs[0].vars["w"].get() == "17" and app.tabs[3].vars["perdas"].get() == "não"
        assert app.tabs[3].vars["perdas"].var.get() == "no"
        assert app.tabs[0].shown.startswith("Effective Er")
        assert app.nav.item("2", "text").strip() == "Impedance" and app.page == 2
        # a lista: todas as páginas uma vez; setas pulam os cabeçalhos de grupo, e clicar num deles não troca nada
        listed = [i for i in app.nav.get_children() if i.isdigit()]
        assert sorted(map(int, listed)) == list(range(len(app.pages)))
        app._step(-1)
        assert app.page == 0
        app._step(-1)
        app._step(1)
        assert app.page == 2
        app.nav.selection_set(next(i for i in app.nav.get_children() if not i.isdigit()))
        root.update()
        assert app.page == 2 and app.nav.selection() == ("2",)
        assert i18n.saved_language(gui.SETTINGS) == "en"
    finally:
        i18n.set_language("pt")
        root.destroy()


def test_forms_all_calculators_default_and_errors():
    from titan_pcb import forms
    defaults = lambda fields: {k: forms.show_default(d) for k, _, d, *_ in fields}
    opts = forms.make_options(defaults(forms.OPTION_FIELDS))
    for i, (title, fields, _, _) in enumerate(forms.TABS):
        rows = forms.calculate(i, defaults(fields), opts)
        assert rows and all(isinstance(b, str) for _, b in rows), title
    bad = defaults(forms.TABS[0][1]) | {"w": "x"}
    with pytest.raises(ValueError, match="Largura"):
        forms.calculate(0, bad, opts)
    assert forms.calculate(0, defaults(forms.TABS[0][1]) | {"w": "17,0"}, opts)[0][1] == "3.2802"
    for name in forms.TABLES:
        cols, rows = forms.table_rows(name)
        assert cols and rows and len(rows[0]) == len(cols)


def test_toga_backend_loads():
    """No app empacotado (briefcase run --test) confere que o backend da plataforma carrega."""
    platform = pytest.importorskip("toga.platform")
    try:
        factory = platform.get_factory()
    except Exception as e:  # sem backend instalado (ex.: pytest fora do Briefcase)
        pytest.skip(f"sem backend Toga: {e}")
    assert factory.App
