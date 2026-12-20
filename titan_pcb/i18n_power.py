"""Inglês das páginas Fusão, Espaçamento, Térmico, Fios AWG, Via e Vias diferenciais / stub
(formulários e figuras) e as explicações dos resultados (chave = texto em português)."""

EN = {
    # ---------------------------------------------------------------- fusão
    "Fusão": "Fusing",
    "Tempo (s)": "Time (s)",
    "Multiplicador": "Multiplier",
    "Onderdonk. Cobre, etch e ambiente vêm das opções.":
        "Onderdonk. Copper, etch and ambient come from the options.",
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
    "Classe": "Class",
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
    "Rth do dispositivo (°C/W)": "Device Rth (°C/W)",
    "Potência no dispositivo (W)": "Device power (W)",
    "Rth do dissipador (°C/W)": "Heat sink Rth (°C/W)",
    "Potência no dissipador (W)": "Heat sink power (W)",
    "Temperatura ambiente vem das opções.": "Ambient temperature comes from the options.",
    "Temperatura de junção (dispositivo)": "Junction temperature (device)",
    "Temperatura no dissipador": "Heat sink temperature",
    "Ambiente (opções)": "Ambient (options)",
    "Dispositivo": "Device",
    "junção": "junction",
    "Dissipador": "Heat sink",
    "dissipador": "heat sink",
    "ambiente": "ambient",
    "temperatura (°C)": "temperature (°C)",
    "T = ambiente + Rth × P (cada seção por si) · tracejado: Tj máx. comum":
        "T = ambient + Rth × P (each section on its own) · dashed: typical max Tj",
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
    "Resposta ao degrau (T10-90)": "Step response (T10-90)",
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
    "Perda de inserção vs par": "Insertion loss vs pair",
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
        ("Espaçamento mínimo", "Distância mínima entre condutores para essa tensão na classe escolhida (B = placa "
                               "nua, A = placa montada; a classe separa camada interna ou externa, revestimento e "
                               "altitude). Acima de 500 V soma um valor por volt. É o mínimo da norma: deixe folga "
                               "e confira também as normas de segurança do produto.",
         "Minimum spacing", "Minimum conductor spacing for that voltage in the chosen class (B = bare board, "
                            "A = assembly; the class covers internal or external layer, coating and altitude). "
                            "Above 500 V a per-volt value is added. It is the standard's minimum: leave margin and "
                            "also check the product's safety standards."),
    ],
    "Térmico": [
        ("Temperatura de junção", "Tj = Ta + Rth × P: a temperatura do chip com a potência dissipada e a "
                                  "resistência térmica até o ambiente (do datasheet, somando as etapas se houver "
                                  "mais de uma). Compare com o Tj máximo do datasheet, em geral 125–150 °C.",
         "Junction temperature", "Tj = Ta + Rth × P: the die temperature from the dissipated power and the "
                                 "thermal resistance to ambient (from the datasheet, adding up the stages if "
                                 "there is more than one). Compare it with the datasheet's max Tj, usually "
                                 "125–150 °C."),
        ("Temperatura no dissipador", "A mesma conta para o dissipador: Ta + Rth do dissipador × potência que "
                                      "passa por ele, calculada à parte do dispositivo.",
         "Heat sink temperature", "The same calculation for the heat sink: Ta + heat sink Rth × the power "
                                  "flowing through it, computed separately from the device."),
        ("Ambiente", "Temperatura ambiente das opções, ponto de partida das duas contas.",
         "Ambient", "Ambient temperature from the options, the starting point of both calculations."),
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
                                             "T10-90 = 2,2·C·Z/2. Mostram até que frequência a via ainda é "
                                             "desprezível no caminho do sinal.",
         "Impedance, resonance and step response", "Z = √(L/C), resonance = 1/(2π√(LC)) and the edge "
                                                   "degradation T10-90 = 2.2·C·Z/2. They show up to what "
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
        ("Perda de inserção vs par", "Perda por descasamento entre o Zdiff da via e o Z do par, somando as "
                                     "reflexões na entrada e na saída. 0 dB quando estão casados.",
         "Insertion loss vs pair", "Mismatch loss between the via Zdiff and the pair Z, adding the reflections "
                                   "at the entry and at the exit. 0 dB when they are matched."),
        ("Comprimento máx. do stub", "Maior stub (o trecho do barril abaixo da camada de saída) que mantém a "
                                     "ressonância de quarto de onda dele em cerca de 3,5× a taxa de símbolos: "
                                     "840/(GBaud·√Er efetivo) mil. Passou disso, faça backdrill ou troque a "
                                     "camada de saída.",
         "Max stub length", "Longest stub (the part of the barrel below the exit layer) that keeps its "
                            "quarter-wave resonance at about 3.5× the baud rate: 840/(GBaud·√effective Er) mil. "
                            "Beyond that, backdrill or move the exit layer."),
    ],
}
