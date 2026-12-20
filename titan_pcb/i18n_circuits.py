"""Inglês das páginas de circuitos: Cristal / PPM, Resistor embutido, Lei de Ohm,
Associações / atenuadores e Conversões (chave = texto em português)."""

EN = {
    # ------------------------------------------------------------ cristal / PPM
    "Cristal / PPM": "Crystal / PPM",
    "Carga do cristal (pF)": "Crystal load capacitance (pF)",
    "Capacitância parasita (pF)": "Stray capacitance (pF)",
    "C1 (pF)": "C1 (pF)",
    "C2 (pF)": "C2 (pF)",
    "Frequência central (Hz)": "Center frequency (Hz)",
    "Tolerância (ppm)": "Tolerance (ppm)",
    "Frequência medida (Hz)": "Measured frequency (Hz)",
    "Carga vista (C1, C2, parasita)": "Effective load (C1, C2, stray)",
    "C1 = C2 sugerido": "Suggested C1 = C2",
    "PPM → Hz: variação": "PPM → Hz: deviation",
    "PPM → Hz: mínimo / máximo": "PPM → Hz: min / max",
    "Hz → PPM: variação": "Hz → PPM: deviation",
    "Cristal e capacitores de carga": "Crystal and load capacitors",
    "carga {c} pF": "load {c} pF",
    "cristal (pede {c} pF)": "crystal (CL {c} pF)",
    "Cs {c} pF (parasita)": "Cs {c} pF (stray)",
    "pedida {cl} pF · Δ {d} pF{rel}": "specified {cl} pF · Δ {d} pF{rel}",
    "carga casada (±5 %)": "load matched (±5 %)",
    "carga maior: frequência abaixo": "load too high: frequency low",
    "carga menor: frequência acima": "load too low: frequency high",
    "C1 = C2 p/ casar: {c} pF": "C1 = C2 to match: {c} pF",
    "(parasita ≥ carga pedida)": "(stray ≥ specified load)",
    "Faixa: {fc} ± {ppm} ppm = ± {var}": "Range: {fc} ± {ppm} ppm = ± {var}",
    "medida {off} = {ppm} ppm (dentro)": "measured {off} = {ppm} ppm (in spec)",
    "medida {off} = {ppm} ppm (fora)": "measured {off} = {ppm} ppm (out of spec)",
    "carga maior que a pedida puxa a frequência para baixo": "a load above the specified one pulls the frequency down",
    # -------------------------------------------------------- resistor embutido
    "Resistor embutido": "Embedded resistor",
    "Resistência por quadrado (Ω/□)": "Ohms per square (Ω/□)",
    "Área": "Area",
    "cobre": "copper",
    "filme resistivo": "resistive film",
    "Resistor embutido (vista de cima)": "Embedded resistor (top view)",
    "L / W = {n} quadrados × {rq} Ω/□": "L / W = {n} squares × {rq} Ω/□",
    "área {area} · a corrente corre ao longo de L; só a razão L/W importa":
        "area {area} · current flows along L; only the L/W ratio matters",
    # --------------------------------------------------------------- lei de Ohm
    "Lei de Ohm": "Ohm's law",
    "tensão": "voltage",
    "resistência": "resistance",
    "Tensão (V)": "Voltage (V)",
    "Corrente (A)": "Current (A)",
    "Resistência (Ω)": "Resistance (Ω)",
    "LED: alimentação (V)": "LED: supply voltage (V)",
    "LED: tensão direta (V)": "LED: forward voltage (V)",
    "LED: corrente desejada (mA)": "LED: desired current (mA)",
    "LED: resistor existente (Ω)": "LED: existing resistor (Ω)",
    "O campo que está sendo resolvido é ignorado.": "The field being solved for is ignored.",
    "V / I / R  (resolvendo {what})": "V / I / R  (solving for {what})",
    "LED: resistor para a corrente pedida": "LED: resistor for the desired current",
    "LED: corrente com o resistor dado": "LED: current with the given resistor",
    "resolvendo {formula}": "solving {formula}",
    "potência P = V × I = {p}": "power P = V × I = {p}",
    "Resistor do LED": "LED resistor",
    "{v} no R": "{v} across R",
    "R p/ {i}: {r} ({p})": "R for {i}: {r} ({p})",
    "com {r}: {i} ({p})": "with {r}: {i} ({p})",
    "alimentação ≤ tensão do LED": "supply ≤ LED voltage",
    "o resistor do LED fica com a sobra: alimentação − tensão direta":
        "the LED resistor drops the rest: supply − forward voltage",
    # ------------------------------------------------ associações / atenuadores
    "Associações / atenuadores": "Series / parallel / attenuators",
    "Valores (separe com ;)": "Values (separate with ;)",
    "Atenuação (dB)": "Attenuation (dB)",
    "Zin (Ω)": "Zin (Ω)",
    "Zout (Ω)": "Zout (Ω)",
    "Com Zin ≠ Zout, abaixo da perda mínima saem resistores negativos (como no Saturn).":
        "With Zin ≠ Zout, attenuation below the minimum loss gives negative resistors (as in Saturn).",
    "Série (R, L) / paralelo (C)": "Series (R, L) / parallel (C)",
    "Paralelo (R, L) / série (C)": "Parallel (R, L) / series (C)",
    "R em série com {v} V: corrente": "R in series across {v} V: current",
    "  tensão em cada": "  voltage across each",
    "  potência em cada": "  power in each",
    "R em paralelo com {v} V: corrente": "R in parallel across {v} V: current",
    "  corrente em cada": "  current in each",
    "Atenuador π: R1 / R2 (shunt)": "Pi attenuator: R1 / R2 (shunt)",
    "Atenuador π: R3 (série)": "Pi attenuator: R3 (series)",
    "Atenuador T: R1 / R2 (série)": "T attenuator: R1 / R2 (series)",
    "Atenuador T: R3 (shunt)": "T attenuator: R3 (shunt)",
    "Série · {r} · {i}": "Series · {r} · {i}",
    "Paralelo · {r} · {i}": "Parallel · {r} · {i}",
    "corrente em cada ramo": "current in each branch",
    "atenuador: informe atenuação > 0 dB": "attenuator: enter an attenuation > 0 dB",
    "Atenuador π · {db} dB": "Pi attenuator · {db} dB",
    "Atenuador T · {db} dB": "T attenuator · {db} dB",
    "resistor negativo: atenuação abaixo da perda mínima com Zin e Zout diferentes":
        "negative resistor: attenuation below the minimum loss for unequal Zin and Zout",
    # --------------------------------------------------------------- conversões
    "Conversões": "Conversions",
    "Distância": "Distance",
    "Temperatura": "Temperature",
    "Potência de entrada (dBm)": "Input power (dBm)",
    "Ganho (dB)": "Gain (dB)",
    "Atenuador (dB)": "Attenuator (dB)",
    "Tensão de entrada (V)": "Input voltage (V)",
    "Real": "Real",
    "Imaginário": "Imaginary",
    "Módulo": "Magnitude",
    "Ângulo (°)": "Angle (°)",
    "Ângulo a converter": "Angle to convert",
    "Retangular → polar usa atan(Im/Re) sem ajuste de quadrante, como o Saturn.":
        "Rectangular to polar uses atan(Im/Re) without quadrant correction, as Saturn does.",
    "Saída (dBm in + ganho − atenuador)": "Output (dBm in + gain − attenuator)",
    "Ganho de tensão / volts de saída": "Voltage gain / output volts",
    "Retangular → polar": "Rectangular → polar",
    "Polar → retangular": "Polar → rectangular",
    "Ângulo": "Angle",
    "Plano complexo": "Complex plane",
    "Re < 0: o ângulo segue o Saturn (atan sem ajuste de quadrante)":
        "Re < 0: the angle follows Saturn (atan without quadrant correction)",
    "Cadeia de potência": "Power chain",
    "ganho {g} dB": "gain {g} dB",
    "atenuador {a} dB": "attenuator {a} dB",
    "tensão: {v} × {k}": "voltage: {v} × {k}",
    "= {v} (só o ganho)": "= {v} (gain only)",
}

GLOSSARY = {
    "Cristal / PPM": [
        ("Carga vista", "A capacitância que o cristal enxerga: C1·C2/(C1+C2) + Cs, ou seja, os dois capacitores "
                        "em série mais a parasita (pinos do oscilador e trilhas). Deve ficar igual à carga do "
                        "datasheet; carga maior puxa a frequência para baixo, menor puxa para cima.",
         "Effective load", "The capacitance the crystal sees: C1·C2/(C1+C2) + Cs, i.e. the two capacitors in "
                           "series plus the stray capacitance (oscillator pins and traces). It should equal the "
                           "datasheet load capacitance; more load pulls the frequency down, less pulls it up."),
        ("C1 = C2 sugerido", "Valor igual para C1 e C2 que dá a carga pedida: 2·(CL − Cs). Use o valor comercial "
                             "mais próximo; se der zero ou negativo, a parasita sozinha já passa da carga.",
         "Suggested C1 = C2", "Equal C1 and C2 value that gives the specified load: 2·(CL − Cs). Pick the nearest "
                              "standard value; if it comes out zero or negative, the stray capacitance alone "
                              "already exceeds the load."),
        ("PPM → Hz", "Quanto a tolerância em ppm vale em hertz: Δf = f·ppm/10⁶, e a faixa f ± Δf onde a frequência "
                     "real pode estar.",
         "PPM → Hz", "What the ppm tolerance means in hertz: Δf = f·ppm/10⁶, and the range f ± Δf where the actual "
                     "frequency may lie."),
        ("Hz → PPM", "Desvio da frequência medida em relação à central, em hertz e em ppm: (fm − fc)/fc·10⁶. Compare "
                     "com a tolerância do cristal (somada à de temperatura e envelhecimento).",
         "Hz → PPM", "Offset of the measured frequency from the center, in hertz and in ppm: (fm − fc)/fc·10⁶. "
                     "Compare it with the crystal tolerance (plus its temperature and aging terms)."),
    ],
    "Resistor embutido": [
        ("Área", "Área do filme resistivo, L × W. Limita a potência que o resistor aguenta e entra no custo do "
                 "material.",
         "Area", "Area of the resistive film, L × W. It limits the power the resistor can handle and drives the "
                 "material cost."),
        ("Resistência", "R = Ω/□ × L/W: a resistência de folha vezes o número de quadrados no sentido da corrente. "
                        "Só a razão L/W importa, não o tamanho absoluto.",
         "Resistance", "R = Ω/□ × L/W: the sheet resistance times the number of squares along the current path. "
                       "Only the L/W ratio matters, not the absolute size."),
    ],
    "Lei de Ohm": [
        ("V / I / R", "V = I × R resolvida para a grandeza escolhida; o campo resolvido é ignorado e as outras duas "
                      "entram como dados.",
         "V / I / R", "V = I × R solved for the chosen quantity; the field being solved for is ignored and the other "
                      "two are the inputs."),
        ("Potência", "P = V × I dissipada no resistor. Escolha um resistor com potência nominal folgada (tipicamente "
                     "o dobro).",
         "Power", "P = V × I dissipated in the resistor. Pick a part with a comfortable power rating (typically "
                  "twice this value)."),
        ("LED: resistor", "R = (alimentação − tensão direta)/corrente desejada, com a potência no resistor. Use o "
                          "valor comercial logo acima.",
         "LED: resistor", "R = (supply − forward voltage)/desired current, with the power in the resistor. Use the "
                          "next standard value up."),
        ("LED: corrente", "Corrente que passa no LED com o resistor existente: (alimentação − tensão direta)/R, e a "
                          "potência no resistor.",
         "LED: current", "Current through the LED with the existing resistor: (supply − forward voltage)/R, and the "
                         "power in the resistor."),
    ],
    "Associações / atenuadores": [
        ("Série / paralelo", "Resistores ou indutores em série somam; em paralelo vale 1/R = Σ 1/Ri. Capacitores "
                             "fazem o contrário, por isso cada linha indica (C) do outro lado.",
         "Series / parallel", "Resistors or inductors in series add up; in parallel 1/R = Σ 1/Ri. Capacitors do the "
                              "opposite, which is why each row lists (C) on the other side."),
        ("Em série com a tensão", "Corrente única V/ΣR; a tensão em cada resistor é proporcional ao seu valor "
                                  "(divisor de tensão), e a potência é I²·R.",
         "In series across the voltage", "A single current V/ΣR; the voltage across each resistor is proportional "
                                         "to its value (voltage divider), and its power is I²·R."),
        ("Em paralelo com a tensão", "Cada resistor recebe a tensão inteira: corrente V/Ri e potência V²/Ri. A "
                                     "corrente total é a soma dos ramos.",
         "In parallel across the voltage", "Each resistor sees the full voltage: current V/Ri and power V²/Ri. The "
                                           "total current is the sum of the branches."),
        ("Atenuador π", "R1 e R2 em shunt nas portas e R3 em série entre elas, calculados para a atenuação pedida "
                        "casando Zin e Zout. Com Zin ≠ Zout existe uma perda mínima; abaixo dela algum resistor "
                        "sai negativo.",
         "Pi attenuator", "R1 and R2 in shunt at the ports and R3 in series between them, sized for the requested "
                          "attenuation while matching Zin and Zout. With Zin ≠ Zout there is a minimum loss; below it "
                          "some resistor comes out negative."),
        ("Atenuador T", "R1 e R2 em série nas portas e R3 em shunt no meio; mesma atenuação e casamento do π com "
                        "outra topologia.",
         "T attenuator", "R1 and R2 in series at the ports and R3 in shunt in the middle; the same attenuation and "
                         "matching as the pi with another topology."),
    ],
    "Conversões": [
        ("Distância e temperatura", "Conversões diretas: 1 mil = 0,001 in = 25,4 µm; °F = °C × 9/5 + 32.",
         "Distance and temperature", "Direct conversions: 1 mil = 0.001 in = 25.4 µm; °F = °C × 9/5 + 32."),
        ("Saída (dBm)", "Potência na saída de uma cadeia: dBm de entrada + ganho − atenuador. Em dB as etapas "
                        "simplesmente se somam.",
         "Output (dBm)", "Power at the output of a chain: input dBm + gain − attenuator. In dB the stages simply "
                         "add up."),
        ("Ganho de tensão", "Razão de tensão do ganho: 10^(dB/20), e a tensão de saída para a tensão de entrada "
                            "dada (só o ganho, sem o atenuador).",
         "Voltage gain", "Voltage ratio of the gain: 10^(dB/20), and the output voltage for the given input voltage "
                         "(gain only, without the attenuator)."),
        ("Retangular ↔ polar", "Re + jIm vira módulo √(Re² + Im²) e ângulo atan(Im/Re), e vice-versa. Como no "
                               "Saturn, o ângulo não corrige o quadrante quando Re < 0.",
         "Rectangular ↔ polar", "Re + jIm becomes magnitude √(Re² + Im²) and angle atan(Im/Re), and back. As in "
                                "Saturn, the angle is not quadrant-corrected when Re < 0."),
        ("Ângulo", "Graus ↔ radianos: rad = graus × π/180. O mesmo número é convertido nos dois sentidos.",
         "Angle", "Degrees ↔ radians: rad = degrees × π/180. The same number is converted both ways."),
    ],
}
