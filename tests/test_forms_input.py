"""O que a pessoa digita e lê: números ambíguos, classes de espaçamento, avisos e páginas que somam etapas."""

import pytest

from titan_pcb import forms, spacing
from titan_pcb.constants import StackupOptions


def run(title, opts=None, **values):
    i = next(i for i, t in enumerate(forms.TABS) if t[0] == title)
    texts = {k: forms.show_default(d) for k, _, d, *_ in forms.TABS[i][1]}
    assert set(values) <= set(texts), set(values) - set(texts)
    return dict(forms.calculate(i, texts | {k: str(v) for k, v in values.items()}, opts or StackupOptions()))


@pytest.mark.parametrize("text", ["1,000", "1.000", "1,500", "12.340", "-2.000"])
def test_thousands_separator_is_refused(text):
    with pytest.raises(ValueError, match="ambíguo"):
        forms.number(text)
    with pytest.raises(ValueError, match="ambíguo"):  # 1000 V lidos como 1 V davam 0,1 mm em vez de 5
        run("Espaçamento", v=text)
    with pytest.raises(ValueError, match="ambíguo"):
        run("Associações / atenuadores", vals=f"100; {text}")
    with pytest.raises(ValueError, match="ambíguo"):
        run("Crosstalk (NEXT / FEXT)", rl=text)


def test_spacing_voltage_refuses_any_three_decimals():
    for text in ("1,414", "1.325", "12,345"):  # 1414 V é o pico de 1000 V AC: lido como 1,4 V dava 0,1 mm
        with pytest.raises(ValueError, match="ambíguo"):
            run("Espaçamento", v=text)
    assert run("Espaçamento", v="1414")["Espaçamento mínimo"].startswith("278.")
    assert run("PDN", v="1.125")  # em outros campos três casas são normais


def test_ambiguous_length_is_not_converted():
    assert forms.convert_lengths([("w", "Largura W (mil)", 1.0)], {"w": "1,000"}, True) == {"w": "1,000"}


def test_negative_where_it_makes_no_sense():
    for title, field in (("Fusão", "k"), ("Vias diferenciais / stub", "baud"), ("Vias diferenciais / stub", "hh"),
                         ("Banda / compr. máx.", "tr"), ("Fios AWG", "l"), ("Resistor embutido", "w"), ("Reatância", "f")):
        with pytest.raises(ValueError, match="não pode ser negativo"):
            run(title, **{field: -1})
    assert run("Conversões", t=-40, g=-3, re=-1) and run("Lei de Ohm", v=-5)
    assert run("Associações / atenuadores", vin=-5)
    led = run("Lei de Ohm", vs=3, vl=3.4)  # LED branco em 3 V: o aviso não apaga a lei de Ohm
    assert "tensão direta" in "".join(led.values()) and led["Potência"] == "12 W"
    with pytest.raises(ValueError, match="valor inválido"):
        run("Associações / atenuadores", vals="100, 220")


def test_decimals_still_work():
    for text, x in (("0,125", 0.125), ("0.500", 0.5), ("1.575", 1.575), ("1,5", 1.5), ("2.54", 2.54), ("1000", 1000), ("1e3", 1000)):
        assert forms.number(text) == x


def test_converted_lengths_are_never_ambiguous():
    fields = [("a", "x (mil)", 1.0)]
    for n in range(1, 20000):  # trocar mil por mm não pode produzir um texto que o próprio programa recusa
        t = forms.convert_lengths(fields, {"a": f"{n / 10:g}"}, True)["a"]
        forms.number(t)
        forms.number(forms.convert_lengths(fields, {"a": t}, False)["a"])


def test_spacing_defaults_to_the_outer_layer():
    s = "Espaçamento mínimo"
    assert run("Espaçamento", v=325)[s].startswith("98.4")  # 2,5 mm: 230 V AC, trilha externa sem verniz
    inner = spacing.CLASS_MEANING["B1 - Bare PCB"]
    assert "INTERNA" in inner and run("Espaçamento", v=325, dev=inner)[s].startswith("9.84")
    assert run("Espaçamento", v=1000)[s].startswith("196.")  # 5,0 mm
    assert set(spacing.CLASS_MEANING) == set(spacing.DEVICE_TYPES)
    for key, text in spacing.CLASS_MEANING.items():
        assert spacing.spacing_for_voltage(200, text) == spacing.spacing_for_voltage(200, key) == spacing.spacing_for_voltage(200, key[:2])


def test_thermal_adds_the_stages():
    r = run("Térmico", rth=3, rcs=0, rhs=25, p=5)  # a 1.6 mostrava 37 °C na junção e 147 no dissipador
    assert r["Temperatura de junção"] == "162.000 °C" and r["Temperatura no dissipador"] == "147.000 °C"
    assert run("Térmico", rth=0, rcs=0, rhs=62, p=1)["Temperatura de junção"] == "84.000 °C"  # só o Rth junção-ambiente
    assert "Temperatura da cápsula" not in run("Térmico", rth=0, rcs=0, rhs=62, p=1)
    with pytest.raises(ValueError):
        run("Térmico", p=-1)


def test_inner_layer_fuse_has_no_plating():
    outer, inner = (float(run("Fusão", layer=x)["Corrente de fusão"].split()[0]) for x in ("externa", "interna"))
    assert inner == pytest.approx(1.26, abs=0.01) and outer == pytest.approx(3.51, abs=0.01)
    with pytest.raises(ValueError, match="etch"):
        run("Fusão", w=1)


def test_width_for_layout_carries_the_current():
    o = StackupOptions(ipc_version="2221")
    w = run("Propriedades do condutor", o, solve="largura", i=1)["Largura da base (layout)"].split()[0]
    assert float(run("Propriedades do condutor", o, w=w)["Corrente p/ +20 °C"].split()[0]) == pytest.approx(1, abs=1e-3)


def test_solve_width_does_not_cry_tg():
    for n in (1, 2):  # usava os 5 A de carga da outra conta: avisava 130 °C com a trilha a 42
        assert "Tg" not in "".join(run("Propriedades do condutor", solve="largura", i=1, n=n).values())


def test_conductor_figure_uses_the_solved_width_in_both_languages():
    from titan_pcb import i18n

    i = next(i for i, t in enumerate(forms.TABS) if t[0] == "Propriedades do condutor")
    texts = {k: forms.show_default(d) for k, _, d, *_ in forms.TABS[i][1]} | {"solve": "largura", "i": "1"}
    try:
        for lang in ("pt", "en"):
            i18n.set_language(lang)
            rows, fig = forms.calculate_with_figure(i, texts, StackupOptions())
            assert f"{float(rows[0][1].split()[0]):.3g}" in fig.to_svg() and "50 mil" not in fig.to_svg(), lang
    finally:
        i18n.set_language("pt")


def test_warnings_where_the_numbers_are_optimistic():
    def warns(opts=None, **v):
        i = next(i for i, t in enumerate(forms.TABS) if t[0] == "Propriedades do condutor")
        texts = {k: forms.show_default(d) for k, _, d, *_ in forms.TABS[i][1]} | {k: str(x) for k, x in v.items()}
        return " ".join(t for k, t in forms.calculate(i, texts, opts or StackupOptions()) if not k)

    assert "placa grossa" in warns(pcb=125) and "placa grossa" not in warns()
    assert "plano contínuo" in warns(plane="2oz")
    assert "IPC-2221 é antiga" in warns(StackupOptions(ipc_version="2221"), w=300) and "antiga" not in warns(w=300)
    embed = lambda x, oz: "".join(run("Impedância", StackupOptions(base_copper_oz=oz), tipo="Microstrip Embed", w=5, h=12, x=x).values())  # noqa: E731
    assert "metade da altura" in embed(3, 2) and "metade da altura" not in embed(8, 0.5)
    assert "Tg" in warns(StackupOptions(ambient_temp_c=100), iload=5)


def test_material_without_tg_does_not_break_the_pages():
    for m in forms.MATERIALS:
        texts = {k: forms.show_default(d) for k, _, d, *_ in forms.OPTION_FIELDS} | {"material": m["name"]} | forms.material_values(m["name"])
        o = forms.make_options(texts)
        assert o.substrate_er == m["er"] and "Tg" not in "".join(run("Propriedades do condutor", o, iload=2).values())
