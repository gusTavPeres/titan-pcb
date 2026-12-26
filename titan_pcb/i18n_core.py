"""Inglês da moldura das interfaces, das opções, das mensagens de erro do núcleo,
dos textos que várias páginas usam e das páginas Impedância, Crosstalk e
Propriedades do condutor (chave = texto em português)."""

EN = {
    "Sinal": "Signal",
    "NEXT (perto)": "NEXT (near)",
    "FEXT (longe)": "FEXT (far)",
    "Corrente e isolação": "Current and insulation",
    "Alimentação e componentes": "Power and components",
    "Consulta": "Reference",
    "Opções": "Options",
    "Página seguinte": "Next page",
    "Página anterior": "Previous page",
    # ------------------------------------------------------------ moldura
    "Resultado": "Result",
    "Opções (cobre, substrato, unidades)": "Options (copper, substrate, units)",
    "Tabelas mecânicas": "Mechanical tables",
    "Cobre total: {copper}": "Total copper: {copper}",
    "Nova versão {tag} disponível: baixar": "New version {tag} available: download",
    "⚠ figura: {error}": "⚠ figure: {error}",
    "Como ler os resultados": "How to read the results",
    "Sobre o Titan PCB": "About Titan PCB",
    "Sair": "Quit",
    "Abrir a página do projeto": "Visit homepage",
    "Preferências": "Preferences",
    "Arquivo": "File",
    "Editar": "Edit",
    "Exibir": "View",
    "Comandos": "Commands",
    "Janela": "Window",
    "Configurações": "Settings",
    "Ajuda": "Help",
    "Brocas": "Drills",
    "Parafusos imperiais": "Imperial screws",
    "Parafusos métricos": "Metric screws",
    "broca": "drill",
    "Ø (in)": "Ø (in)",
    "Ø (mm)": "Ø (mm)",
    "tamanho": "size",
    "classe": "class",
    "Ø maior nominal": "major Ø, basic",
    "Ø maior máx.": "major Ø, max",
    "Ø maior mín.": "major Ø, min",
    "Ø primitivo nominal": "pitch Ø, basic",
    "Ø primitivo máx.": "pitch Ø, max",
    "Ø primitivo mín.": "pitch Ø, min",
    "Ø menor máx.": "minor Ø, max",
    "mm": "mm",
    "in": "in",
    # ------------------------------------------------------------ opções
    "Idioma / Language": "Language / Idioma",
    "Cobre base (oz)": "Base copper (oz)",
    "Plating (oz, 0 = sem)": "Plating (oz, 0 = none)",
    "Fator de etch": "Etch factor",
    "2:1": "2:1",
    "1:1": "1:1",
    "nenhum": "none",
    "Substrato": "Substrate",
    "Er": "Er",
    "Tg (°C, vazio = não tem)": "Tg (°C, empty = none)",
    "“{x}” é ambíguo: escreva {a} ou {b}": "“{x}” is ambiguous: type {a} or {b}",
    "“{label}” não pode ser negativo": "“{label}” cannot be negative",
    "⚠ cobre acima de metade da altura do condutor: pode errar mais de 5 %":
        "⚠ copper above half the conductor height: may be off by more than 5 %",
    "⚠ trilha mais estreita que a espessura do cobre: pode errar mais de 10 %":
        "⚠ trace narrower than the copper thickness: may be off by more than 10 %",
    "as dimensões devem ser maiores que 0": "dimensions must be greater than 0",
    "Ambiente (°C)": "Ambient (°C)",
    "Elevação de temperatura (°C)": "Temperature rise (°C)",
    "Norma de corrente": "Current standard",
    "IPC-2152 c/ modificadores": "IPC-2152 with modifiers",
    "IPC-2152 s/ modificadores": "IPC-2152 without modifiers",
    "IPC-2221": "IPC-2221",
    "Unidades de comprimento": "Length units",
    # ------------------------------------------------------------ erros
    "Opções: {error}": "Options: {error}",
    "valor inválido em “{label}”": "invalid value in “{label}”",
    "valor inválido em “{label}” (use Z0, aberto ou ohms)": "invalid value in “{label}” (use Z0, open or ohms)",
    "informe ao menos um valor": "enter at least one value",
    "divisão por zero: algum valor não pode ser 0": "division by zero: some value cannot be 0",
    "valor grande demais": "value too large",
    "valor fora do domínio da fórmula (por exemplo, raiz ou log de número negativo)":
        "value outside the formula's domain (for example, square root or log of a negative number)",
    "tanδ deve estar entre 0 e 1 e a rugosidade ≥ 0": "tanδ must be between 0 and 1 and roughness ≥ 0",
    "passive_circuit deve ser 'microstrip' ou 'stripline'": "passive_circuit must be 'microstrip' or 'stripline'",
    "unidade de distância inválida": "invalid distance unit",
    "informe amps e ohms": "enter amps and ohms",
    "informe volts e ohms": "enter volts and ohms",
    "informe volts e amps": "enter volts and amps",
    "solve_for deve ser volts, amps ou ohms": "solve_for must be volts, amps or ohms",
    "corrente do LED não pode ser zero": "LED current cannot be zero",
    "atenuação deve ser > 0 dB": "attenuation must be > 0 dB",
    "número de espiras deve ser >= 1": "number of turns must be >= 1",
    "as espiras não cabem no diâmetro externo": "the turns do not fit in the outer diameter",
    "furo deve estar entre 1 e 250 mils": "hole must be between 1 and 250 mils",
    "comprimento deve estar entre 0 e 1200000 mils": "length must be between 0 and 1200000 mils",
    "elevação de temperatura deve estar entre 0 e 200 °C": "temperature rise must be between 0 and 200 °C",
    "largura do condutor deve ser maior que a espessura do cobre": "conductor width must be larger than the copper thickness",
    "o Saturn não resolve largura com modificadores": "Saturn does not solve for width with modifiers",
    "corrente deve ser > 0": "current must be > 0",
    "corrente grande demais para uma trilha": "current too large for one trace",
    "W, S, H e H2 devem ser > 0 e Er >= 1": "W, S, H and H2 must be > 0 and Er >= 1",
    "cobre e tensão devem ser >= 0; comprimento e tempo de subida > 0":
        "copper and voltage must be >= 0; length and rise time > 0",
    "2·cobre + S deve ser menor que H": "2·copper + S must be smaller than H",
    "W, S e H devem ser > 0, T >= 0 e Er >= 1": "W, S and H must be > 0, T >= 0 and Er >= 1",
    "W, S e B devem ser > 0, 0 <= T < B e Er >= 1": "W, S and B must be > 0, 0 <= T < B and Er >= 1",
    "kind deve ser 'microstrip' ou 'stripline'": "kind must be 'microstrip' or 'stripline'",
    "comprimento e tempo de subida devem ser > 0": "length and rise time must be > 0",
    "impedâncias de driver e receptor devem ser >= 0": "driver and receiver impedances must be >= 0",
    "espessura do cobre deve ser > 0 para calcular perdas no cobre":
        "copper thickness must be > 0 to compute conductor losses",
    "trecho longo demais para esse tempo de subida no cálculo com perdas "
    "(encurte, use subida mais lenta ou calcule sem perdas)":
        "coupled length too long for this rise time in the lossy calculation "
        "(shorten it, use a slower edge or calculate without losses)",
    "PPM deve ser maior que zero": "PPM must be greater than zero",
    "largura não pode ser zero": "width cannot be zero",
    "largura e altura devem ser > 0": "width and height must be > 0",
    "Er deve ser >= 1": "Er must be >= 1",
    "frequência e espessura do cobre devem ser >= 0": "frequency and copper thickness must be >= 0",
    "altura, elevação de temperatura e nº de vias devem ser positivos":
        "height, temperature rise and number of vias must be positive",
    "o pad deve ser maior que o furo da via": "the pad must be larger than the via hole",
    "a abertura do plano deve ser maior que o pad": "the plane opening must be larger than the pad",
    "o espaçamento deve ser maior que o furo": "the spacing must be larger than the hole",
    "a abertura do plano deve ser maior que o furo": "the plane opening must be larger than the hole",
    "distância não pode ser zero": "distance cannot be zero",
    "tensão deve ser >= 0": "voltage must be >= 0",
    "na faixa '> 500V' a tensão deve ser > 500 V": "in the '> 500V' range the voltage must be > 500 V",
    # --------------------------------------------- usados por várias páginas
    "Tipo": "Type",
    "Resolver": "Solve for",
    "Unidade": "Unit",
    "Largura (mil)": "Width (mil)",
    "Largura W (mil)": "Width W (mil)",
    "Altura H / H1 (mil)": "Height H / H1 (mil)",
    "Comprimento (mil)": "Length (mil)",
    "Comprimento acoplado (mil)": "Coupled length (mil)",
    "Tensão aplicada (V)": "Applied voltage (V)",
    "Comprimento de saturação": "Saturation length",
    "Er efetivo": "Effective Er",
    "Impedância": "Impedance",
    "Capacitância": "Capacitance",
    "Indutância": "Inductance",
    "Ressonância": "Resonance",
    "Resistência": "Resistance",
    "Resistência DC": "DC resistance",
    "Potência": "Power",
    "Queda de tensão": "Voltage drop",
    "Corrente p/ +{rise} °C": "Current for +{rise} °C",
    "corrente": "current",
    "corrente (A)": "current (A)",
    # ---------------------------------------------------------- impedância
    "Frequência (MHz, só microstrip)": "Frequency (MHz, microstrip only)",
    "H2 / C / gap G (mil)": "H2 / C / gap G (mil)",
    "Microstrip: W, H, f (cobre base + plating). Embed: H1 = dielétrico total, H2 = altura do condutor. "
    "Stripline: H = condutor a cada plano. Asym: H1/H2 = condutor a cada plano. Dual: H e C. "
    "Coplanar: H e gap G (sem cobre). Internas usam só o cobre base.":
        "Microstrip: W, H, f (base copper + plating). Embed: H1 = total dielectric, H2 = conductor height. "
        "Stripline: H = conductor to each plane. Asym: H1/H2 = conductor to each plane. Dual: H and C. "
        "Coplanar: H and gap G (no copper). Inner layers use the base copper only.",
    "⚠ H2 + cobre ≥ H1: condutor fora do dielétrico": "⚠ H2 + copper ≥ H1: conductor outside the dielectric",
    "Er {er} · cobre {t} (em escala; o cobre tem espessura mínima visível)":
        "Er {er} · copper {t} (to scale; copper is drawn with a minimum visible thickness)",
    # ----------------------------------------------------------- crosstalk
    "Geometria": "Geometry",
    "Espaçamento S, borda a borda (mil)": "Spacing S, edge to edge (mil)",
    "H: dielétrico (stripline: entre planos), mil": "H: dielectric (stripline: plane to plane), mil",
    "Tempo de subida da agressora (ns, 0–100 %)": "Aggressor rise time (ns, 0–100 %)",
    "Amplitude do sinal na agressora (V)": "Aggressor signal amplitude (V)",
    "Driver (Ω, Z0 = casado)": "Driver (Ω, Z0 = matched)",
    "Receptor (Ω, Z0 = casado, ou aberto)": "Receiver (Ω, Z0 = matched, or open)",
    "Driver": "Driver",
    "Receptor": "Receiver",
    "Perdas e dispersão": "Losses and dispersion",
    "sim": "yes",
    "não": "no",
    "tanδ (Df) do dielétrico a 1 GHz": "Dielectric tanδ (Df) at 1 GHz",
    "Rugosidade do cobre (µm rms)": "Copper roughness (µm rms)",
    "Duas trilhas paralelas, driver e receptor iguais nas duas. Modos par/ímpar por Kirschning & Jansen "
    "(microstrip) e Cohn (stripline, trilhas centradas), com todas as reflexões. Com perdas: dispersão de K&J, "
    "Dk/Df causais (Djordjevic-Sarkar, Er das opções a 1 GHz), cobre com efeito pelicular e rugosidade, "
    "resolvido por FFT. Conferido contra atlc, qucsator e SPICE. Er e cobre vêm das opções.":
        "Two parallel traces, the same driver and receiver on both. Even/odd modes by Kirschning & Jansen "
        "(microstrip) and Cohn (stripline, centered traces), with every reflection. With losses: K&J dispersion, "
        "causal Dk/Df (Djordjevic-Sarkar, Er from the options at 1 GHz), copper with skin effect and roughness, "
        "solved by FFT. Checked against atlc, qucsator and SPICE. Er and copper come from the options.",
    "NEXT com perdas": "NEXT with losses",
    "FEXT com perdas": "FEXT with losses",
    "  sem perdas: NEXT / FEXT": "  lossless: NEXT / FEXT",
    "Subida na ponta distante": "Rise time at the far end",
    "NEXT (ponta próxima da vítima)": "NEXT (victim near end)",
    "FEXT (ponta distante da vítima)": "FEXT (victim far end)",
    "Kb (NEXT saturado, casado)": "Kb (saturated NEXT, matched)",
    "Kf (FEXT, casado)": "Kf (FEXT, matched)",
    "Atraso do trecho / defasagem dos modos": "Line delay / mode skew",
    "Zpar / Zímpar": "Zeven / Zodd",
    "Z0 de cada trilha / Zdiff": "Z0 of each trace / Zdiff",
    "Er efetivo par / ímpar": "Effective Er even / odd",
    "Cobre usado": "Copper used",
    "agressora": "aggressor",
    "vítima": "victim",
    "Zpar {even} Ω · Zímpar {odd} Ω": "Zeven {even} Ω · Zodd {odd} Ω",
    "com perdas e dispersão": "with losses and dispersion",
    "tempo (ns)": "time (ns)",
    "tensão na vítima (V)": "victim voltage (V)",
    # ------------------------------------------------ propriedades do condutor
    "largura": "width",
    "Camada": "Layer",
    "externa": "external",
    "interna": "internal",
    "Corrente desejada (A, p/ largura)": "Desired current (A, for width)",
    "Espessura da placa (mil)": "Board thickness (mil)",
    "Plano de cobre": "Copper plane",
    "0.5oz / 1oz": "0.5oz / 1oz",
    "2oz": "2oz",
    "Distância ao plano (mil)": "Distance to plane (mil)",
    "Condutores em paralelo": "Parallel conductors",
    "Frequência (MHz, 0 = DC)": "Frequency (MHz, 0 = DC)",
    "Corrente de carga (A, em cada condutor)": "Load current (A, in each conductor)",
    "a corrente de carga não pode ser negativa": "the load current cannot be negative",
    "Corrente × elevação de temperatura. Norma, cobre, etch, ambiente, elevação e Tg vêm das opções. "
    "Placa, plano e paralelos só contam na IPC-2152 com modificadores; camada interna não tem plating. "
    "Com paralelos, toda corrente é a de cada condutor.":
        "Current × temperature rise. Standard, copper, etch, ambient, rise and Tg come from the options. "
        "Board, plane and parallel conductors only count in IPC-2152 with modifiers; inner layers have no plating. "
        "With parallel conductors, every current is per conductor.",
    "Largura da base (layout)": "Base width (layout)",
    "a trilha mínima já leva essa corrente: use o mínimo do fabricante":
        "the minimum trace already carries this current: use the fab's minimum",
    "  média da seção (o que o Saturn mostra)": "  cross-section average (what Saturn shows)",
    "⚠ placa grossa: o fator da tabela pode ser otimista (um modelo térmico dá até 20 % menos corrente)":
        "⚠ thick board: the table factor may be optimistic (a thermal model gives up to 20 % less current)",
    "⚠ o ganho do plano só vale com plano contínuo de uns 50 mm de lado ou mais":
        "⚠ the plane gain only holds for a solid plane about 50 mm per side or larger",
    "⚠ a curva externa da IPC-2221 é antiga: aqui ela dá bem mais corrente que a IPC-2152":
        "⚠ the IPC-2221 external curve is dated: here it allows much more current than IPC-2152",
    "Seção total": "Total cross-section",
    "Com {i} A de carga: queda": "With {i} A load: drop",
    "  temperatura do condutor": "  conductor temperature",
    "Densidade de corrente": "Current density",
    "Profundidade de pele": "Skin depth",
    "⚠ o condutor passa do Tg do material ({tg} °C)": "⚠ the conductor goes above the material Tg ({tg} °C)",
    "{layer} · cobre {t} · etch {etch}": "{layer} · copper {t} · etch {etch}",
    "largura {w}": "width {w}",
    "largura ({unit})": "width ({unit})",
    "{norm} · ambiente {amb} °C": "{norm} · ambient {amb} °C",
    # títulos das páginas
    "Crosstalk (NEXT / FEXT)": "Crosstalk (NEXT / FEXT)",
    "Propriedades do condutor": "Conductor properties",
}

GLOSSARY = {
    "Impedância": [
        ("Zo", "Impedância característica: a razão tensão/corrente de uma onda que corre pela trilha. Terminar a "
               "linha com o mesmo valor evita reflexões; 50 Ω é o padrão para sinais de ponta única.",
         "Zo", "Characteristic impedance: the voltage/current ratio of a wave travelling along the trace. "
               "Terminating the line with the same value avoids reflections; 50 Ω is the usual single-ended target."),
        ("Lo", "Indutância por polegada da linha. Junto com Co define Zo = √(Lo/Co) e o atraso.",
         "Lo", "Inductance per inch of line. Together with Co it sets Zo = √(Lo/Co) and the delay."),
        ("Co", "Capacitância por polegada até o plano de referência. Trilha mais larga ou mais perto do plano "
               "aumenta Co e baixa Zo.",
         "Co", "Capacitance per inch to the reference plane. A wider trace, or one closer to the plane, raises Co "
               "and lowers Zo."),
        ("Tpd", "Atraso de propagação por polegada (√(Lo·Co)). Serve para casar comprimentos e estimar o tempo de voo.",
         "Tpd", "Propagation delay per inch (√(Lo·Co)). Use it to match lengths and estimate flight time."),
        ("De onde vêm as contas", "Microstrip: Hammerstad & Jensen. Stripline: Wheeler (1978); a assimétrica e a dual "
                                  "interpolam entre a simétrica do plano mais próximo e a do outro plano muito longe. "
                                  "Embutida: Er efetivo com cobertura, de Bahl & Stuchly. Medidas contra um "
                                  "solucionador de campo, erram até 5 %. Não são as fórmulas da IPC-2141 que o Saturn "
                                  "usa nas internas: elas erram até 77 % e podem dar impedância negativa.",
         "Where the numbers come from", "Microstrip: Hammerstad & Jensen. Stripline: Wheeler (1978); asymmetric and dual "
                                        "interpolate between the symmetric line of the nearest plane and the line with "
                                        "the other plane far away. Embedded: Bahl & Stuchly's covered effective Er. "
                                        "Measured against a field solver they are within 5 %. These are not the "
                                        "IPC-2141 formulas Saturn uses for inner layers, which can be 77 % off and even "
                                        "give a negative impedance."),
        ("Er efetivo", "A constante dielétrica que a onda “enxerga”: em microstrip parte do campo passa pelo ar, então "
                       "fica entre 1 e o Er do substrato; em stripline é o próprio Er.",
         "Effective Er", "The dielectric constant the wave actually sees: in microstrip part of the field is in "
                         "air, so it lies between 1 and the substrate Er; in stripline it equals the Er."),
    ],
    "Crosstalk (NEXT / FEXT)": [
        ("NEXT", "Ruído na vítima na ponta próxima ao driver da agressora (diafonia reversa). Cresce com o "
                 "comprimento acoplado até o comprimento de saturação e depois fica constante.",
         "NEXT", "Noise on the victim at the end near the aggressor's driver (backward crosstalk). It grows with "
                 "coupled length up to the saturation length and then stays flat."),
        ("FEXT", "Ruído na vítima na ponta distante (diafonia direta): um pulso estreito que cresce com o comprimento "
                 "e com bordas mais rápidas. Em stripline homogênea é quase zero.",
         "FEXT", "Noise on the victim at the far end (forward crosstalk): a narrow pulse that grows with length and "
                 "with faster edges. In homogeneous stripline it is almost zero."),
        ("Com perdas", "Os mesmos ruídos com dielétrico e cobre reais: as perdas e a dispersão arredondam a borda e "
                       "costumam reduzir o pico do FEXT em trechos longos.",
         "With losses", "The same noise with a real dielectric and copper: losses and dispersion round the edge and "
                        "usually lower the FEXT peak on long runs."),
        ("Subida na ponta distante", "Tempo de subida (10–90 %) do sinal que chega ao fim da agressora, já degradado "
                                     "pelas perdas.",
         "Rise time at the far end", "Rise time (10–90 %) of the signal arriving at the end of the aggressor, "
                                     "already degraded by the losses."),
        ("Kb e Kf", "Coeficientes de acoplamento reverso e direto com as duas pontas casadas: NEXT saturado = Kb·V; "
                    "FEXT ≈ Kf·V·(atraso do trecho)/(tempo de subida).",
         "Kb and Kf", "Backward and forward coupling coefficients with both ends matched: saturated NEXT = Kb·V; "
                      "FEXT ≈ Kf·V·(line delay)/(rise time)."),
        ("Comprimento de saturação", "Comprimento acoplado a partir do qual o NEXT para de crescer: metade da "
                                     "distância que a borda percorre durante o tempo de subida.",
         "Saturation length", "Coupled length beyond which NEXT stops growing: half the distance the edge "
                              "travels during the rise time."),
        ("Atraso / defasagem", "Tempo de voo do trecho acoplado e a diferença de velocidade entre os modos par e "
                               "ímpar, que é o que gera o FEXT.",
         "Delay / skew", "Flight time of the coupled section and the speed difference between the even and odd "
                         "modes, which is what creates FEXT."),
        ("Zpar / Zímpar", "Impedâncias dos modos par (as duas trilhas com o mesmo sinal) e ímpar (sinais opostos). "
                          "Quanto mais afastadas, mais as duas se aproximam de Z0.",
         "Zeven / Zodd", "Impedances of the even mode (both traces driven alike) and the odd mode (opposite "
                         "signals). The farther apart the traces, the closer both get to Z0."),
        ("Z0 / Zdiff", "Z0 = √(Zpar·Zímpar) é a impedância de cada trilha com a vizinha presente; Zdiff = 2·Zímpar "
                       "é a do par usado como diferencial.",
         "Z0 / Zdiff", "Z0 = √(Zeven·Zodd) is each trace's impedance with its neighbour present; Zdiff = 2·Zodd is "
                       "the impedance of the pair used as a differential pair."),
        ("Er efetivo par / ímpar", "Constante dielétrica vista por cada modo; quando diferem (microstrip), os modos "
                                   "viajam em velocidades diferentes.",
         "Effective Er even / odd", "Dielectric constant seen by each mode; when they differ (microstrip) the "
                                    "modes travel at different speeds."),
        ("Lm/L, Cm/C", "Acoplamento indutivo e capacitivo relativo. Kb = (Lm/L + Cm/C)/4; o FEXT vem da diferença "
                       "entre os dois.",
         "Lm/L, Cm/C", "Relative inductive and capacitive coupling. Kb = (Lm/L + Cm/C)/4; FEXT comes from the "
                       "difference between them."),
    ],
    "Propriedades do condutor": [
        ("Corrente / largura", "Quanto a trilha conduz para a elevação de temperatura das opções, ou a largura "
                               "necessária para a corrente desejada, pela norma escolhida (IPC-2152 ou IPC-2221).",
         "Current / width", "How much current the trace carries for the temperature rise in the options, or the "
                            "width needed for the desired current, by the chosen standard (IPC-2152 or IPC-2221)."),
        ("Seção total", "Área de cobre da seção (largura × espessura, com o etch). É ela que conduz a corrente.",
         "Total cross-section", "Copper area of the cross-section (width × thickness, with etch). This is what "
                                "carries the current."),
        ("Resistência DC", "Resistência do comprimento informado na temperatura do condutor.",
         "DC resistance", "Resistance of the given length at the conductor temperature."),
        ("Potência e queda de tensão", "Perda I²R e a tensão que se perde no comprimento informado.",
         "Power and voltage drop", "I²R loss and the voltage lost along the given length."),
        ("Com carga", "Queda e temperatura do condutor com a corrente de carga informada, não a máxima. Com condutores "
                      "em paralelo, a carga é a de cada um: a queda é a de um deles e a temperatura é a do conjunto.",
         "With load", "Drop and conductor temperature with the given load current, not the maximum one. With parallel "
                      "conductors the load is the current in each one: the drop is for one of them and the temperature "
                      "is for the group."),
        ("Onde desconfiar", "Os fatores de espessura da placa e de plano são os do Saturn, e a norma é paga: não os "
                            "conferimos no texto dela. Num modelo térmico, placa de 125 mil ajuda bem menos que o fator "
                            "1,3, e plano pequeno (25 mm ou menos) ajuda pouco. Deixe folga.",
         "Where to be careful", "The board thickness and plane factors are Saturn's, and the standard is not free: we "
                                "have not checked them against its text. In a thermal model, a 125 mil board helps much "
                                "less than the 1.3 factor, and a small plane (25 mm or less) helps little. Leave "
                                "margin."),
        ("Densidade de corrente", "Corrente por área de cobre; valores altos indicam trilha no limite.",
         "Current density", "Current per copper area; high values mean the trace is at its limit."),
        ("Profundidade de pele", "Espessura onde a corrente AC se concentra na frequência dada; se for menor que o "
                                 "cobre, a resistência AC sobe.",
         "Skin depth", "Thickness where AC current concentrates at the given frequency; when it is smaller than "
                       "the copper, AC resistance goes up."),
    ],
}
