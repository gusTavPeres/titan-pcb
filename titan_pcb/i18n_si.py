"""Inglês das páginas de integridade de sinal: Er efetivo, par diferencial, banda,
comprimento de onda, reatância e PDN (chave = texto em português)."""

EN = {
    # ------------------------------------------------------------ Er Effective
    "Altura H (mil)": "Height H (mil)",
    "Frequência (MHz)": "Frequency (MHz)",
    "Hammerstad & Jensen com espessura de cobre e dispersão de Kirschning & Jansen.":
        "Hammerstad & Jensen with copper thickness and Kirschning & Jansen dispersion.",
    "Er efetivo (f = 0)": "Effective Er (f = 0)",
    "Cobre total (opções)": "Total copper (options)",
    "ar acima · Er {er} abaixo": "air above · Er {er} below",
    "frequência (GHz)": "frequency (GHz)",
    "Er efetivo (tracejado: Er {er})": "effective Er (dashed: Er {er})",
    "Er ef. = {er}": "Eff. Er = {er}",
    "cobre {t} · campo parte no ar, parte no dielétrico; sobe com f":
        "copper {t} · field partly in air, partly in the dielectric; rises with f",
    # --------------------------------------------------------- par diferencial
    "Par diferencial": "Differential pair",
    "Espaçamento S (mil)": "Spacing S (mil)",
    "H2 (mil, Int Asym / Embed)": "H2 (mil, Int Asym / Embed)",
    "Tempo de subida (ns)": "Rise time (ns)",
    "Protocolo": "Protocol",
    "Zdiff alvo (Ω, só Custom)": "Target Zdiff (Ω, Custom only)",
    "Tolerância ± (%)": "Tolerance ± (%)",
    "Int Sym e broadside: H = plano a plano (broadside: S = separação vertical). Int Asym: H1 abaixo, "
    "H2 acima. Embed: H1 = altura do condutor, H2 = dielétrico total.":
        "Int Sym and broadside: H = plane to plane (broadside: S = vertical separation). Int Asym: H1 below, "
        "H2 above. Embed: H1 = conductor height, H2 = total dielectric.",
    "{z} Ω  ✔ dentro de {target} Ω ± {tol}%": "{z} Ω  ✔ within {target} Ω ± {tol}%",
    "{z} Ω  ✘ fora de {target} Ω ± {tol}%": "{z} Ω  ✘ outside {target} Ω ± {tol}%",
    "Faixa alvo": "Target range",
    "{lo} a {hi} Ω": "{lo} to {hi} Ω",
    "  ⚠ fora da faixa das fórmulas": "  ⚠ outside the formulas' range",
    "o cobre não cabe entre os planos": "the copper does not fit between the planes",
    "H2 (dielétrico total) deve ser maior que H1 (altura do condutor)":
        "H2 (total dielectric) must be greater than H1 (conductor height)",
    "⚠ H1 + cobre ≥ H2: condutor fora do dielétrico": "⚠ H1 + copper ≥ H2: conductor outside the dielectric",
    "Broadside: só o modo diferencial (sem Zo nem NEXT).":
        "Broadside: differential mode only (no Zo or NEXT).",
    "Kb (terminado)": "Kb (terminated)",
    "NEXT (terminado)": "NEXT (terminated)",
    "Kb' (não terminado)": "Kb' (unterminated)",
    "NEXT (não terminado)": "NEXT (unterminated)",
    "alvo {target} Ω ± {tol}%  ({lo} a {hi} Ω)": "target {target} Ω ± {tol}%  ({lo} to {hi} Ω)",
    "⚠ condutor acima do dielétrico": "⚠ conductor above the dielectric",
    "⚠ W/H ou S/H fora da validade": "⚠ W/H or S/H outside the valid range",
    "{proto} · Er {er} · cobre {t}": "{proto} · Er {er} · copper {t}",
    # ------------------------------------------------------ banda / compr. máx.
    "Banda / compr. máx.": "Bandwidth / max. length",
    "Entrada": "Input",
    "tempo de subida": "rise time",
    "frequência": "frequency",
    "Fator de Sr": "Sr factor",
    "Circuito passivo": "Passive circuit",
    "Fração de λ": "Fraction of λ",
    "Er vem das opções. Use o campo da entrada escolhida.":
        "Er comes from the options. Fill in the field of the selected input.",
    "λ no ar": "λ in air",
    "Comprimento máx. ({frac} λ no ar)": "Max. length ({frac} λ in air)",
    "IPC-2251 só vale com tempo de subida.": "IPC-2251 only applies with a rise time.",
    "Banda (0,35/tr)": "Bandwidth (0.35/tr)",
    "Velocidade (c/√Er)": "Velocity (c/√Er)",
    "IPC-2251: distância de subida": "IPC-2251: rise distance",
    "IPC-2251: comprimento máx.": "IPC-2251: max. length",
    "Frequência: λ no ar": "Frequency domain: λ in air",
    "Frequência: comprimento máx. (λ no ar)": "Frequency domain: max. length (λ in air)",
    "borda: Sr = tr·v": "edge: Sr = tr·v",
    "λ × {frac} (f = 0,35/tr)": "λ × {frac} (f = 0.35/tr)",
    "tr {tr} · banda {bw}": "tr {tr} · bandwidth {bw}",
    "trilha ({unit})": "trace ({unit})",
    "curta": "short",
    "linha de transmissão": "transmission line",
    "máx. {length}": "max. {length}",
    "trilha mais longa que o máximo: casar impedância (linha de transmissão)":
        "trace longer than the maximum: match the impedance (transmission line)",
    # ------------------------------------------------------ comprimento de onda
    "Comprimento de onda": "Wavelength",
    "Período ou frequência": "Period or frequency",
    "Dividir por": "Divide by",
    "Frequência": "Frequency",
    "um ciclo na trilha: λ = c / (f·√Er) · T = {t} · Er {er}":
        "one cycle on the trace: λ = c / (f·√Er) · T = {t} · Er {er}",
    # ---------------------------------------------------------------- reatância
    "Reatância": "Reactance",
    "frequência (Hz)": "frequency (Hz)",
    "reatância (Ω)": "reactance (Ω)",
    # ---------------------------------------------------------------------- PDN
    "PDN": "PDN",
    "Trilho (V)": "Rail voltage (V)",
    "Corrente máx. (A)": "Max. current (A)",
    "Transiente (%)": "Transient (%)",
    "Ripple AC máx. (%)": "Max. AC ripple (%)",
    "Área do plano (in²)": "Plane area (in²)",
    "Distância entre planos (mil)": "Plane separation (mil)",
    "Er vem das opções.": "Er comes from the options.",
    "Impedância alvo": "Target impedance",
    "Capacitância do plano": "Plane capacitance",
    "Reatância do plano": "Plane reactance",
    "frequência (MHz)": "frequency (MHz)",
    "|Z| do plano (Ω)": "plane |Z| (Ω)",
    "alvo": "target",
    "área {a} in² · Er {er}": "area {a} in² · Er {er}",
    "plano atende acima de {f}": "plane meets target above {f}",
    "Zalvo = {z}": "Ztarget = {z}",
    "|Z| = 1/(2πfC); abaixo do alvo, só os planos já seguram o ripple":
        "|Z| = 1/(2πfC); below the target, the planes alone hold the ripple",
}

GLOSSARY = {
    "Er efetivo": [
        ("Er efetivo", "Constante dielétrica que a onda vê na microstrip: parte do campo passa pelo ar, então o valor "
                       "fica entre 1 e o Er do substrato. Hammerstad & Jensen com correção da espessura do cobre e "
                       "dispersão de Kirschning & Jansen na frequência dada. Define a velocidade (c/√Er efetivo), o "
                       "atraso e o comprimento de onda na trilha.",
         "Effective Er", "Dielectric constant the wave sees on a microstrip: part of the field is in air, so the "
                         "value lies between 1 and the substrate Er. Hammerstad & Jensen with copper thickness "
                         "correction and Kirschning & Jansen dispersion at the given frequency. It sets the velocity "
                         "(c/√effective Er), the delay and the wavelength on the trace."),
        ("Er efetivo (f = 0)", "O mesmo valor sem dispersão (baixa frequência). Com f subindo, o campo se concentra no "
                               "dielétrico e o Er efetivo cresce em direção ao Er do substrato; a diferença mostra "
                               "quanto a dispersão pesa.",
         "Effective Er (f = 0)", "The same value without dispersion (low frequency). As f rises the field "
                                 "concentrates in the dielectric and the effective Er climbs toward the substrate Er; "
                                 "the difference shows how much dispersion matters."),
        ("Cobre total (opções)", "Espessura do condutor usada no cálculo: cobre base + plating das opções. Cobre mais "
                                 "grosso põe mais campo no ar e baixa um pouco o Er efetivo.",
         "Total copper (options)", "Conductor thickness used in the calculation: base copper + plating from the "
                                   "options. Thicker copper puts more field in air and slightly lowers the effective Er."),
    ],
    "Par diferencial": [
        ("Zdiff", "Impedância diferencial: a que o sinal diferencial vê entre as duas trilhas, 2·Zodd. É o valor a "
                  "casar com o protocolo (por exemplo 100 Ω em LVDS e HDMI, 90 Ω em USB). Kirschning & Jansen "
                  "(microstrip) e Cohn (stripline): até 8 % contra um solucionador de campo. As da IPC-2141, que o "
                  "Saturn usa, dão até 34 % a mais numa placa de 1,6 mm com duas camadas.",
         "Zdiff", "Differential impedance: what the differential signal sees between the two traces, 2·Zodd. This "
                  "is the value to match to the protocol (for example 100 Ω for LVDS and HDMI, 90 Ω for USB). Kirschning & "
                  "Jansen (microstrip) and Cohn (stripline): within 8 % of a field solver. The IPC-2141 formulas "
                  "Saturn uses read up to 34 % high on a 1.6 mm two-layer board."),
        ("Faixa alvo", "Alvo do protocolo (ou o digitado em Custom) ± a tolerância escolhida. Zdiff dentro da faixa "
                       "aparece com ✔; fora, com ✘.",
         "Target range", "Protocol target (or the value typed for Custom) ± the chosen tolerance. A Zdiff inside "
                         "the range is marked ✔; outside it, ✘."),
        ("Zodd", "Impedância de cada trilha quando as duas recebem sinais opostos (modo ímpar). O acoplamento baixa "
                 "Zodd em relação a Zo; trilhas mais próximas, Zodd menor.",
         "Zodd", "Impedance of each trace when the two carry opposite signals (odd mode). Coupling pulls Zodd below "
                 "Zo; the closer the traces, the lower Zodd."),
        ("Zo / Zeven", "Zo é a impedância de uma trilha sozinha; Zeven é a do modo par (mesmo sinal nas "
                       "duas), que pesa no ruído de modo comum. Nos tipos broadside só o modo "
                       "diferencial é calculado.",
         "Zo / Zeven", "Zo is the impedance of a single trace on its own; Zeven is that of the even mode "
                       "(same signal on both), which matters for common-mode noise. For the broadside types only "
                       "the differential mode is calculated."),
        ("W/H, S/H", "Proporções da geometria. As fórmulas valem com W e S entre 0,1 e 10 vezes a distância "
                     "ao plano mais próximo e cobre até metade dela; fora disso aparece o "
                     "aviso e o resultado é só uma estimativa.",
         "W/H, S/H", "Geometry ratios. The formulas hold with W and S between 0.1 and 10 times the distance "
                     "to the nearest plane and copper up to half of it; outside that range "
                     "a warning is shown and the result is only an estimate."),
        ("Kb e NEXT (terminado)", "Coeficiente de acoplamento reverso com a linha terminada, "
                                  "Kb = (Zeven − Zodd)/(Zeven + Zodd + 2·Zeven·Zodd/Zo), e o ruído na ponta próxima "
                                  "da vítima: NEXT = Kb·V·(comprimento acoplado/comprimento de saturação, no máximo 1). "
                                  "Em dB, 20·log(Kb).",
         "Kb and NEXT (terminated)", "Backward coupling coefficient with the line terminated, "
                                     "Kb = (Zeven − Zodd)/(Zeven + Zodd + 2·Zeven·Zodd/Zo), and the noise at the "
                                     "victim's near end: NEXT = Kb·V·(coupled length/saturation length, at most 1). "
                                     "In dB, 20·log(Kb)."),
        ("Kb' e NEXT (não terminado)", "O mesmo sem terminação: Kb' = (Zeven − Zodd)/(Zeven + Zodd), cerca do dobro "
                                       "de Kb. Mostra quanto o ruído cresce se a vítima ficar sem terminação.",
         "Kb' and NEXT (unterminated)", "The same without termination: Kb' = (Zeven − Zodd)/(Zeven + Zodd), roughly "
                                        "twice Kb. It shows how much the noise grows if the victim is left "
                                        "unterminated."),
        ("Comprimento de saturação", "Comprimento acoplado a partir do qual o NEXT para de crescer: metade da "
                                     "distância que a borda percorre durante o tempo de subida. Abaixo dele, o NEXT é "
                                     "proporcional ao comprimento.",
         "Saturation length", "Coupled length beyond which NEXT stops growing: half the distance the edge travels "
                              "during the rise time. Below it, NEXT is proportional to the length."),
    ],
    "Banda / compr. máx.": [
        ("Banda (0,35/tr)", "Frequência de joelho de uma borda com tempo de subida tr (10–90 %): a maior parte da "
                            "energia do sinal fica abaixo de 0,35/tr. É a banda que trilhas, conectores e o "
                            "osciloscópio precisam ter.",
         "Bandwidth (0.35/tr)", "Knee frequency of an edge with rise time tr (10–90 %): most of the signal energy "
                                "lies below 0.35/tr. This is the bandwidth that traces, connectors and the "
                                "oscilloscope need."),
        ("Velocidade (c/√Er)", "Velocidade de propagação num dielétrico homogêneo com o Er das opções (caso da "
                               "stripline). Em microstrip a onda é mais rápida, porque parte do campo está no ar.",
         "Velocity (c/√Er)", "Propagation velocity in a homogeneous dielectric with the Er from the options (the "
                             "stripline case). On microstrip the wave is faster, because part of the field is in air."),
        ("IPC-2251: distância de subida", "Sr = tr × velocidade: quanto a borda avança na trilha durante o tempo de "
                                          "subida. A IPC-2251 usa c/√(0,457·Er + 0,67) em microstrip e c/√Er em "
                                          "stripline.",
         "IPC-2251: rise distance", "Sr = tr × velocity: how far the edge travels along the trace during the rise "
                                    "time. IPC-2251 uses c/√(0.457·Er + 0.67) for microstrip and c/√Er for stripline."),
        ("IPC-2251: comprimento máx.", "Sr × fator de Sr. Trilha mais curta que isso se comporta como ligação "
                                       "concentrada; mais longa é linha de transmissão e pede impedância controlada e "
                                       "terminação. Fator menor é mais conservador.",
         "IPC-2251: max. length", "Sr × Sr factor. A shorter trace behaves as a lumped connection; a longer one is a "
                                  "transmission line and needs controlled impedance and termination. A smaller factor "
                                  "is more conservative."),
        ("λ no ar / comprimento máx.", "Comprimento de onda no ar na frequência dada (com tempo de subida, em "
                                       "f = 0,35/tr) e a fração de λ escolhida: regra prática de que acima de λ/7 a "
                                       "λ/10 a trilha já é linha de transmissão. Usa λ no ar, por isso é menos "
                                       "conservadora que a IPC-2251.",
         "λ in air / max. length", "Wavelength in air at the given frequency (with a rise time, at f = 0.35/tr) and "
                                   "the chosen fraction of λ: the rule of thumb that above λ/7 to λ/10 the trace is "
                                   "already a transmission line. It uses λ in air, so it is less conservative than "
                                   "IPC-2251."),
    ],
    "Comprimento de onda": [
        ("Frequência", "A frequência digitada ou, se a entrada for um período T, f = 1/T.",
         "Frequency", "The frequency entered or, if the input is a period T, f = 1/T."),
        ("Comprimento de onda", "λ = c/(f·√Er efetivo), dividido pelo valor de “Dividir por”: a distância que um "
                                "ciclo ocupa na trilha. Use λ/4, λ/10 etc. para dimensionar stubs e antenas e saber "
                                "quando a trilha passa a ser linha de transmissão.",
         "Wavelength", "λ = c/(f·√effective Er), divided by the “Divide by” value: the distance one cycle takes up on "
                       "the trace. Use λ/4, λ/10 etc. to size stubs and antennas and to tell when the trace becomes a "
                       "transmission line."),
    ],
    "Reatância": [
        ("Xc", "Reatância do capacitor: Xc = 1/(2πfC). Cai com a frequência, por isso o capacitor de desacoplamento "
               "desvia o ruído de alta frequência para o terra.",
         "Xc", "Capacitor reactance: Xc = 1/(2πfC). It falls with frequency, which is why a decoupling capacitor "
               "shunts high-frequency noise to ground."),
        ("Xl", "Reatância do indutor: Xl = 2πfL. Sobe com a frequência; a indutância parasita de trilhas e vias é o "
               "que limita o desacoplamento em alta frequência.",
         "Xl", "Inductor reactance: Xl = 2πfL. It rises with frequency; the parasitic inductance of traces and vias "
               "is what limits decoupling at high frequency."),
        ("Ressonância", "Frequência em que Xc = Xl: fres = 1/(2π√(LC)). Num capacitor real (C com sua ESL) é onde a "
                        "impedância é mínima; acima dela ele se comporta como indutor.",
         "Resonance", "Frequency where Xc = Xl: fres = 1/(2π√(LC)). For a real capacitor (C with its ESL) this is "
                      "where the impedance is lowest; above it the capacitor behaves as an inductor."),
    ],
    "PDN": [
        ("Impedância alvo", "Maior impedância que a rede de alimentação pode ter sem que o transiente de corrente "
                            "passe do ripple permitido: Zalvo = V·ripple% / (I·transiente%). Reguladores, capacitores "
                            "e planos devem ficar abaixo dela em toda a faixa de frequência de interesse.",
         "Target impedance", "Highest impedance the power distribution network can have without the current "
                             "transient exceeding the allowed ripple: Ztarget = V·ripple% / (I·transient%). "
                             "Regulators, capacitors and planes must stay below it across the frequency range "
                             "of interest."),
        ("Capacitância do plano", "Capacitância entre os planos de alimentação e terra, como capacitor de placas "
                                  "paralelas: C = ε0·Er·A/d. Planos mais próximos e Er maior dão mais capacitância.",
         "Plane capacitance", "Capacitance between the power and ground planes, as a parallel-plate capacitor: "
                              "C = ε0·Er·A/d. Closer planes and a higher Er give more capacitance."),
        ("Reatância do plano", "|Z| dessa capacitância na frequência dada, 1/(2πfC), sem a indutância dos planos e "
                               "das vias. Abaixo da impedância alvo, os planos sozinhos já seguram o ripple nessa "
                               "frequência; acima, faltam capacitores de desacoplamento.",
         "Plane reactance", "|Z| of that capacitance at the given frequency, 1/(2πfC), ignoring plane and via "
                            "inductance. Below the target impedance the planes alone hold the ripple at that "
                            "frequency; above it, decoupling capacitors are needed."),
    ],
}
