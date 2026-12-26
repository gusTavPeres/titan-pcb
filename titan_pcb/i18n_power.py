"""Inglês das páginas Fusão, Espaçamento, Térmico, Fios AWG, Via e Vias diferenciais / stub
(formulários e figuras) e as explicações dos resultados (chave = texto em português)."""

EN = {
    # ---------------------------------------------------------------- fusão
    "Fusão": "Fusing",
    "Tempo (s)": "Time (s)",
    "Multiplicador": "Multiplier",
    "Onderdonk. Cobre, etch e ambiente vêm das opções; camada interna não tem plating.":
        "Onderdonk. Copper, etch and ambient come from the options; inner layers have no plating.",
    "a trilha some no etch: largura pequena demais para esse cobre":
        "etching removes the whole trace: too narrow for that copper",
    "Área da seção": "Cross-section area",
    "Área (circular mils)": "Area (circular mils)",
    "Corrente de fusão": "Fusing current",
    "cobre {t} · etch {etch}": "copper {t} · etch {etch}",
    "seção {area}": "cross-section {area}",
    "{i} A funde em {t} s": "{i} A fuses in {t} s",
    "etch consome a trilha": "etch eats the whole trace",
    "Onderdonk · ambiente {amb} °C": "Onderdonk · ambient {amb} °C",
    "tempo até fundir (s)": "time to fuse (s)",
    "corrente de fusão (A)": "fusing current (A)",
    # ---------------------------------------------------------- espaçamento
    "Espaçamento": "Conductor spacing",
    "Tensão (V, pico ou DC)": "Voltage (V, peak or DC)",
    "Onde estão os condutores": "Where the conductors are",
    "B1: condutor em camada INTERNA": "B1: conductor on an INNER layer",
    "B2: externa, sem revestimento, até 3050 m": "B2: outer, uncoated, up to 3050 m",
    "B3: externa, sem revestimento, acima de 3050 m": "B3: outer, uncoated, above 3050 m",
    "B4: externa, com máscara de solda": "B4: outer, under solder mask",
    "B5: externa, com verniz (conformal coating)": "B5: outer, conformally coated",
    "A6: terminais de componente, com verniz": "A6: component leads, conformally coated",
    "A7: terminais de componente, sem verniz, até 3050 m": "A7: component leads, uncoated, up to 3050 m",
    "A8: terminais de componente, sem verniz, acima de 3050 m": "A8: component leads, uncoated, above 3050 m",
    "IPC-2221C. Acima de 500 V soma o valor por volt da norma.":
        "IPC-2221C. Above 500 V the standard's per-volt value is added.",
    "Faixa IPC-2221": "IPC-2221 range",
    "Espaçamento mínimo": "Minimum spacing",
    "faixa {range}": "range {range}",
    "IPC-2221C · trilhas de {w} para referência de tamanho": "IPC-2221C · {w} traces shown for scale",
    "tensão (V)": "voltage (V)",
    "espaçamento mín. ({unit})": "min. spacing ({unit})",
    # -------------------------------------------------------------- térmico
    "Térmico": "Thermal",
    "Rth junção → cápsula (°C/W)": "Junction → case Rth (°C/W)",
    "Rth da interface: pasta ou isolador (°C/W)": "Interface Rth: paste or pad (°C/W)",
    "Rth dissipador → ambiente (°C/W)": "Heat sink → ambient Rth (°C/W)",
    "Potência dissipada (W)": "Dissipated power (W)",
    "Sem dissipador: 0 nos dois primeiros e, no terceiro, o Rth junção → ambiente do datasheet. "
    "A temperatura ambiente vem das opções.":
        "No heat sink: 0 in the first two and the datasheet's junction → ambient Rth in the third. "
        "Ambient temperature comes from the options.",
    "resistência térmica e potência não podem ser negativas": "thermal resistance and power cannot be negative",
    "Temperatura de junção": "Junction temperature",
    "Temperatura da cápsula": "Case temperature",
    "cápsula": "case",
    "Temperatura no dissipador": "Heat sink temperature",
    "Ambiente (opções)": "Ambient (options)",
    "junção": "junction",
    "dissipador": "heat sink",
    "ambiente": "ambient",
    "temperatura (°C)": "temperature (°C)",
    "T = ambiente + P × (soma das Rth até ele) · tracejado: Tj máx. comum":
        "T = ambient + P × (sum of Rth down to it) · dashed: typical max Tj",
    # ------------------------------------------------------------- fios AWG
    "Fios AWG": "AWG wire",
    "Bitola": "Gauge",
    "Carga (A)": "Load (A)",
    "Comprimento (ft)": "Length (ft)",
    "Diâmetro": "Diameter",
    "Corrente máx. (chassi)": "Max current (chassis wiring)",
    "Corrente máx. (700 cmil/A)": "Max current (700 cmil/A)",
    "Queda de tensão (1 condutor)": "Voltage drop (1 conductor)",
    "{a} A chassi": "{a} A chassis",
    "bitolas vizinhas em escala": "neighboring gauges to scale",
    "comprimento (ft) · carga {a} A": "length (ft) · load {a} A",
    "queda de tensão (V)": "voltage drop (V)",
    # ------------------------------------------------------------------ via
    "Via": "Via",
    "Tipo de via": "Via type",
    "2 camadas": "2-layer",
    "multicamada": "multilayer",
    "microvia": "microvia",
    "Furo acabado (mil)": "Finished hole (mil)",
    "Pad interno (mil)": "Pad diameter (mil)",
    "Abertura no plano (mil)": "Plane opening / antipad (mil)",
    "Altura da via (mil)": "Via height (mil)",
    "Espessura do plating (mil)": "Plating thickness (mil)",
    "Nº de vias (térmica)": "Number of vias (thermal)",
    "Er, elevação, ambiente e norma de corrente vêm das opções.":
        "Er, temperature rise, ambient and current standard come from the options.",
    "Razão de aspecto": "Aspect ratio",
    "  ⚠ acima do limite": "  ⚠ over the limit",
    "Resposta ao degrau (T10-90, trilha de 50 Ω)": "Step response (T10-90, 50 Ω trace)",
    "fora da faixa: furo de 1 a 250 mil (0,025 a 6,35 mm), plating de 0,1 a 3 mil "
    "(2,5 a 76 µm), altura até 1000 mil (25,4 mm)":
        "out of range: hole 1 to 250 mil (0.025 to 6.35 mm), plating 0.1 to 3 mil "
        "(2.5 to 76 µm), height up to 1000 mil (25.4 mm)",
    "a impedância do par deve ser maior que 0": "the pair impedance must be greater than 0",
    "Seção do cobre": "Copper cross-section",
    "Temperatura da via": "Via temperature",
    "Resistência térmica": "Thermal resistance",
    "  com {n} vias em paralelo": "  with {n} vias in parallel",
    "furo {d}": "hole {d}",
    "pad {d}": "pad {d}",
    "abertura {d}": "antipad {d}",
    "via {kind} · furo {d} · plating {t}": "via: {kind} · hole {d} · plating {t}",
    "aspecto": "aspect",
    "acima do limite": "over the limit",
    "Er {er} · corrente para +{rise} °C · em escala (cobre c/ mínimo visível)":
        "Er {er} · current for +{rise} °C · to scale (copper with min. visible thickness)",
    # ---------------------------------------------- vias diferenciais / stub
    "Vias diferenciais / stub": "Differential vias / stub",
    "Furo de broca (mil)": "Drill diameter (mil)",
    "Abertura no plano H (mil)": "Antipad height H (mil)",
    "Abertura no plano W (mil)": "Antipad width W (mil)",
    "Espaçamento entre vias (mil)": "Via spacing (mil)",
    "Anisotropia (%)": "Anisotropy (%)",
    "Taxa (GBaud)": "Baud rate (GBaud)",
    "Z do par diferencial (Ω)": "Differential pair Z (Ω)",
    "Simonovich, Method of Modeling Differential Vias. Use o diâmetro da broca, não o acabado.":
        "Simonovich, Method of Modeling Differential Vias. Use the drill diameter, not the finished hole.",
    "Dk médio / Er efetivo": "Average Dk / effective Er",
    "Zdiff": "Zdiff",
    "Perda por descasamento (pior caso)": "Mismatch loss (worst case)",
    "Comprimento máx. do stub": "Max stub length",
    "vista de cima · broca {d}": "top view · drill {d}",
    "vista lateral (fora de escala)": "side view (not to scale)",
    "Zdiff {zd} · alvo {z0} Ω": "Zdiff {zd} · target {z0} Ω",
    "Simonovich · Er {er} · anisotropia {an} %": "Simonovich · Er {er} · anisotropy {an} %",
    "taxa (GBaud)": "baud rate (GBaud)",
    "stub máximo ({unit})": "max stub ({unit})",
}

GLOSSARY = {
    "Fusão": [
        ("Área da seção", "Área de cobre da seção da trilha (espessura × largura média, já com o etch), em mil² e "
                          "em circular mils (cmil = mil² × 4/π), a unidade que a fórmula usa.",
         "Cross-section area", "Copper area of the trace cross-section (thickness × average width, etch "
                               "included), in mil² and in circular mils (cmil = mil² × 4/π), the unit the "
                               "formula uses."),
        ("Corrente de fusão", "Corrente que leva o cobre do ambiente ao ponto de fusão (1085 °C) no tempo dado, "
                              "pela equação de Onderdonk, vezes o multiplicador. Supõe aquecimento adiabático "
                              "(nenhum calor vai para a placa), então só vale para pulsos curtos, de até uns 10 s: "
                              "serve para trilha-fusível ou para ver se a trilha aguenta um surto, nunca como "
                              "corrente de operação.",
         "Fusing current", "Current that takes the copper from ambient to its melting point (1085 °C) in the given "
                           "time, by the Onderdonk equation, times the multiplier. It assumes adiabatic heating (no "
                           "heat goes into the board), so it only holds for short pulses, up to about 10 s: use it "
                           "for a fuse trace or to check that a trace survives a surge, never as an operating "
                           "current."),
    ],
    "Espaçamento": [
        ("Faixa IPC-2221", "Faixa de tensão da tabela de espaçamento da IPC-2221 em que cai a tensão digitada "
                           "(pico ou DC).",
         "IPC-2221 range", "Voltage range of the IPC-2221 spacing table that contains the entered voltage "
                           "(peak or DC)."),
        ("Espaçamento mínimo", "Distância mínima entre condutores para essa tensão na classe escolhida. A classe "
                               "muda tudo: a 325 V (pico de 230 V AC) a B1, interna, pede 0,25 mm, e a B2, externa "
                               "sem revestimento, 2,5 mm. Na dúvida, use a B2. Acima de 500 V soma um valor por volt. É o mínimo da norma: deixe folga "
                               "e confira também as normas de segurança do produto.",
         "Minimum spacing", "Minimum conductor spacing for that voltage in the chosen class. The class "
                            "changes everything: at 325 V (230 V AC peak) B1, inner, asks for 0.25 mm and B2, outer "
                            "uncoated, 2.5 mm. When in doubt use B2. "
                            "Above 500 V a per-volt value is added. It is the standard's minimum: leave margin and "
                            "also check the product's safety standards."),
    ],
    "Térmico": [
        ("Temperatura de junção", "Tj = Ta + P × (Rth junção-cápsula + interface + dissipador): o mesmo calor passa "
                                  "pelas três, uma depois da outra. Compare com o Tj máximo do datasheet, em geral "
                                  "125–150 °C, e deixe folga.",
         "Junction temperature", "Tj = Ta + P × (junction-case Rth + interface + heat sink): the same heat flows "
                                 "through all three, one after the other. Compare it with the datasheet's max Tj, "
                                 "usually 125–150 °C, and leave margin."),
        ("Cápsula e dissipador", "A mesma conta parando em cada ponto: é o que se mede com termopar para conferir a "
                                 "montagem. Sem dissipador, só aparece a junção.",
         "Case and heat sink", "The same calculation stopping at each point: it is what you measure with a "
                               "thermocouple to check the assembly. With no heat sink only the junction is shown."),
        ("Ambiente", "Temperatura ambiente das opções. Dentro de uma caixa fechada, use a do ar lá dentro.",
         "Ambient", "Ambient temperature from the options. Inside a closed box, use the air temperature in there."),
    ],
    "Fios AWG": [
        ("Diâmetro e resistência", "Diâmetro do fio sólido de cobre e resistência por 1000 ft da bitola, pela "
                                   "tabela AWG. Cada 3 números a menos dobram a seção e cortam a resistência pela "
                                   "metade.",
         "Diameter and resistance", "Solid copper wire diameter and resistance per 1000 ft for the gauge, from "
                                    "the AWG table. Every 3 gauge numbers lower doubles the cross-section and "
                                    "halves the resistance."),
        ("Corrente máx. (chassi)", "Corrente de tabela para fiação de chassi: fio curto, ao ar, fora de chicote. "
                                   "É o valor mais otimista.",
         "Max current (chassis wiring)", "Table current for chassis wiring: a short wire in free air, not "
                                         "bundled. It is the most optimistic value."),
        ("Corrente máx. (700 cmil/A)", "Regra conservadora de transmissão de potência: 700 circular mils de seção "
                                       "por ampere. Use para fios longos ou em chicote.",
         "Max current (700 cmil/A)", "Conservative power transmission rule: 700 circular mils of cross-section "
                                     "per amp. Use it for long or bundled runs."),
        ("Queda de tensão", "Carga × resistência do comprimento informado, num só condutor; ida e volta do "
                            "circuito caem o dobro.",
         "Voltage drop", "Load × resistance of the given length, for one conductor; the round trip of the "
                         "circuit drops twice as much."),
    ],
    "Via": [
        ("Razão de aspecto", "Altura da via ÷ furo acabado. O limite usado é 10:1 para via passante e 1:1 para "
                             "microvia; acima disso a metalização do furo fica difícil. Confirme o limite com o "
                             "fabricante.",
         "Aspect ratio", "Via height ÷ finished hole. The limit used is 10:1 for a through via and 1:1 for a "
                         "microvia; beyond that the hole is hard to plate. Confirm the limit with your fab."),
        ("Capacitância e indutância", "Aproximações de Howard Johnson: C = 1,41·Er·T·D1/(D2−D1) (pad D1, abertura "
                                      "D2, altura T) e L = 5,08·h·(ln(4h/d)+1) nH. C só existe na via multicamada, "
                                      "que atravessa planos; a microvia não tem L calculada.",
         "Capacitance and inductance", "Howard Johnson's approximations: C = 1.41·Er·T·D1/(D2−D1) (pad D1, "
                                       "antipad D2, height T) and L = 5.08·h·(ln(4h/d)+1) nH. C only exists for "
                                       "the multilayer via, which passes through planes; no L is computed for a "
                                       "microvia."),
        ("Impedância, ressonância e degrau", "Z = √(L/C), ressonância = 1/(2π√(LC)) e a degradação da borda "
                                             "T10-90 = 2,2·C·Z/2, com o Z da trilha (50 Ω). Mostram até que frequência a via ainda é "
                                             "desprezível no caminho do sinal.",
         "Impedance, resonance and step response", "Z = √(L/C), resonance = 1/(2π√(LC)) and the edge "
                                                   "degradation T10-90 = 2.2·C·Z/2, with the trace Z (50 Ω). They show up to what "
                                                   "frequency the via is still negligible in the signal path."),
        ("Resistência DC", "Resistência do barril (seção π·(d+t)·t ao longo da altura da via) na temperatura da "
                           "via.",
         "DC resistance", "Resistance of the barrel (cross-section π·(d+t)·t along the via height) at the via "
                          "temperature."),
        ("Corrente e seção do cobre", "Corrente que a via conduz com a elevação de temperatura das opções, "
                                      "tratando o barril como um condutor com essa seção pela norma escolhida "
                                      "(IPC-2152 ou IPC-2221).",
         "Current and copper cross-section", "Current the via carries for the temperature rise in the options, "
                                             "treating the barrel as a conductor of that cross-section under the "
                                             "chosen standard (IPC-2152 or IPC-2221)."),
        ("Potência e queda de tensão", "Perda I²R e queda no barril com essa corrente.",
         "Power and voltage drop", "I²R loss and voltage drop in the barrel at that current."),
        ("Temperatura da via", "Ambiente + elevação de temperatura das opções.",
         "Via temperature", "Ambient + temperature rise from the options."),
        ("Resistência térmica", "Rth = h/(k·A) da condução pelo cobre do barril, em °C/W; com N vias em paralelo "
                                "divide por N. Serve para dimensionar vias térmicas sob componentes de potência.",
         "Thermal resistance", "Rth = h/(k·A) for conduction through the barrel copper, in °C/W; N vias in "
                               "parallel divide it by N. Use it to size thermal vias under power parts."),
    ],
    "Vias diferenciais / stub": [
        ("Dk médio / Er efetivo", "O Dk médio corrige o Er das opções pela anisotropia (o Dk na vertical difere "
                                  "do Dk no plano da placa); o Er efetivo é o que o par de vias enxerga, pela "
                                  "geometria da abertura.",
         "Average Dk / effective Er", "The average Dk corrects the Er from the options for anisotropy (the "
                                      "vertical Dk differs from the in-plane Dk); the effective Er is what the "
                                      "via pair sees, set by the antipad geometry."),
        ("Zodd / Zdiff", "Impedância de modo ímpar e diferencial (Zdiff = 2·Zodd) das duas vias dentro da "
                         "abertura no plano, pelo modelo de Simonovich. Ajuste espaçamento e abertura para "
                         "aproximar Zdiff do Z do par e a via não refletir.",
         "Zodd / Zdiff", "Odd-mode and differential impedance (Zdiff = 2·Zodd) of the two vias inside the plane "
                         "opening, by Simonovich's model. Tune the spacing and antipad to bring Zdiff close to the "
                         "pair Z so the via does not reflect."),
        ("Perda por descasamento (pior caso)", "O que as reflexões na entrada e na saída da via tiram do sinal na "
                                                "frequência em que mais atrapalham (via com 1/4 de onda). 0 dB quando "
                                                "o Zdiff da via é igual ao Z do par.",
         "Mismatch loss (worst case)", "What the reflections at the via's entry and exit take from the signal at the "
                                       "frequency where they hurt most (via a quarter wave long). 0 dB when the via "
                                       "Zdiff equals the pair Z."),
        ("Comprimento máx. do stub", "Maior stub (o trecho do barril abaixo da camada de saída) que mantém a "
                                     "ressonância de quarto de onda dele em cerca de 3,5× a taxa de símbolos: "
                                     "840/(GBaud·√Er efetivo) mil. Passou disso, faça backdrill ou troque a "
                                     "camada de saída.",
         "Max stub length", "Longest stub (the part of the barrel below the exit layer) that keeps its "
                            "quarter-wave resonance at about 3.5× the baud rate: 840/(GBaud·√effective Er) mil. "
                            "Beyond that, backdrill or move the exit layer."),
    ],
}
