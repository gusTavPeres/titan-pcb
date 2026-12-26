"""Inglês das páginas de geometria: padstack (pad passante, land BGA, condutor
entre pads TH/BGA, canto a canto) e indutor planar (chave = texto em português)."""

EN = {
    # ------------------------------------------------------- títulos das páginas
    "Padstack: pad passante": "Padstack: thru-hole pad",
    "Padstack: land BGA": "Padstack: BGA land",
    "Padstack: condutor entre pads TH": "Padstack: conductor between TH pads",
    "Padstack: condutor entre pads BGA": "Padstack: conductor between BGA pads",
    "Padstack: canto a canto": "Padstack: corner to corner",
    "Indutor planar": "Planar inductor",
    # ------------------------------------------------------------ pad passante
    "Furo (mil)": "Hole size (mil)",
    "Tipo de furo": "Hole type",
    "Pad": "Pad",
    "metalizado": "plated",
    "não metalizado": "non-plated",
    "Anel anular (mil)": "Annular ring (mil)",
    "Isolação do alívio (mil)": "Isolation width (mil)",
    "Tipos pré-definidos (Std Tooling, NP MTG) são não metalizados e ignoram o furo digitado.":
        "Predefined types (Std Tooling, NP MTG) are non-plated and ignore the entered hole size.",
    "Pad camada externa": "External layer pad",
    "Pad interno (sinal)": "Internal signal pad",
    "Pad interno (plano)": "Internal plane pad",
    "Furo não metalizado: sem alívio térmico.": "Non-plated hole: no thermal relief.",
    "Alívio térmico: Ø externo": "Thermal relief: outer Ø",
    "Alívio térmico: Ø interno": "Thermal relief: inner Ø",
    "Largura do raio (spoke)": "Spoke width",
    "camada externa": "outer layer",
    "sinal interno": "inner signal layer",
    "plano interno: alívio térmico": "inner plane: thermal relief",
    "plano interno: isolação": "inner plane: clearance",
    "furo Ø{d}": "hole Ø{d}",
    "pad Ø{d}": "pad Ø{d}",
    "Ø interno {d}": "inner Ø {d}",
    "Ø externo {d}": "outer Ø {d}",
    "isolação Ø{d}": "clearance Ø{d}",
    "raio (spoke) {w} × 4": "spoke {w} × 4",
    "vista de cima em escala · anel {ring} · isolação {iso}": "top view to scale · ring {ring} · isolation {iso}",
    "vista de cima em escala · na camada externa o NP fica só com o furo":
        "top view to scale · NP: the outer layer has the bare hole only",
    # ---------------------------------------------------------------- land BGA
    "Esfera nominal (mm)": "Nominal ball diameter (mm)",
    "IPC-7351.": "IPC-7351.",
    "Land nominal": "Nominal land",
    "Variação do land": "Land variation",
    "{lo} a {hi} mm": "{lo} to {hi} mm",
    "A IPC-7351A usa o maior valor da variação.": "IPC-7351A uses the largest value of the variation.",
    "de lado": "side view",
    "de cima": "top view",
    "esfera": "ball",
    "esfera Ø{d} mm": "ball Ø{d} mm",
    "land máx Ø{d} mm": "max land Ø{d} mm",
    "land mín Ø{d} mm": "min land Ø{d} mm",
    "land nominal Ø{d} mm": "nominal land Ø{d} mm",
    "variação {lo} a {hi} mm": "range {lo} to {hi} mm",
    "land/esfera = {pct}": "land/ball = {pct}",
    "BGA · esfera {d} mm": "BGA · {d} mm ball",
    "em escala · a IPC-7351A usa o maior valor da faixa": "to scale · IPC-7351A uses the top of the range",
    # ------------------------------------------------ condutor entre pads TH/BGA
    "Condutores": "Conductors",
    "Passo entre pads, centro a centro (mil)": "Pad pitch, center to center (mil)",
    "a área e a distância devem ser maiores que 0": "the area and the distance must be greater than 0",
    "Largura do condutor (mil)": "Conductor width (mil)",
    "Espaçamento (mil)": "Spacing (mil)",
    "Anel mínimo (mil)": "Minimum annular ring (mil)",
    "Diâmetro do land (mil)": "Land diameter (mil)",
    "Pad máximo": "Max pad diameter",
    "Anel anular resultante": "Resulting annular ring",
    "⚠ anel menor que o mínimo permitido": "⚠ annular ring below the allowed minimum",
    "Largura máxima do condutor": "Max conductor width",
    "distância {d}": "pitch {d}",
    "anel resultante {ring} ≥ mínimo {min}": "resulting ring {ring} ≥ minimum {min}",
    "anel resultante {ring} < mínimo {min}: não serve": "resulting ring {ring} < minimum {min}: fails",
    "{n} condutor entre pads TH": "{n} conductor between TH pads",
    "{n} condutores entre pads TH": "{n} conductors between TH pads",
    "pad máx Ø{d}": "max pad Ø{d}",
    "não cabe pad": "no room for a pad",
    "S {s} · W {w} · furo {hole}": "S {s} · W {w} · hole {hole}",
    "círculo vermelho = furo + 2 × anel mínimo": "red circle = hole + 2 × minimum ring",
    "largura máxima {w}": "max width {w}",
    "largura máxima {w} por condutor": "max width {w} per conductor",
    "não cabe: distância ≤ land + {k}·S": "does not fit: pitch ≤ land + {k}·S",
    "{n} condutor entre lands BGA": "{n} conductor between BGA lands",
    "{n} condutores entre lands BGA": "{n} conductors between BGA lands",
    "W máx {w}": "max W {w}",
    "não cabe": "does not fit",
    # ----------------------------------------------------------- canto a canto
    "Lado a (mil)": "Side a (mil)",
    "Lado b (mil)": "Side b (mil)",
    "Pino quadrado/retangular: diagonal e broca sugerida.": "Square/rectangular pin: diagonal and suggested drill.",
    "Distância entre cantos": "Corner to corner distance",
    "Broca mínima / máxima sugerida": "Suggested min / max drill",
    "broca mínima": "min drill",
    "broca máxima": "max drill",
    "folga no canto": "corner clearance",
    "{lo} a {hi}": "{lo} to {hi}",
    "pino {a} × {b}": "pin {a} × {b}",
    "broca {lo} a {hi}": "drill {lo} to {hi}",
    "vista de cima em escala · broca = diagonal + 8 a 14 mil": "top view to scale · drill = diagonal + 8 to 14 mil",
    # ---------------------------------------------------------- indutor planar
    "Espiras": "Turns",
    "Diâmetro externo (mil)": "Outer diameter (mil)",
    "Formato": "Shape",
    "quadrado": "square",
    "hexagonal": "hexagonal",
    "octogonal": "octagonal",
    "circular": "circular",
    "Mohan et al. (1999), Wheeler modificada.": "Mohan et al. (1999), modified Wheeler.",
    "Diâmetro interno": "Inner diameter",
    "Fator de preenchimento": "Fill factor",
    "Ø ext": "OD",
    "espiras": "turns",
    "largura W": "width W",
    "espaçamento S": "spacing S",
    "Ø externo": "outer Ø",
    "Ø interno": "inner Ø",
    "preenchimento": "fill factor",
    "espiral {shape}": "{shape} spiral",
    "vista de cima em escala · Mohan et al. (1999)": "top view to scale · Mohan et al. (1999)",
}

GLOSSARY = {
    "Padstack: pad passante": [
        ("Pad da camada externa", "Pad nas camadas externas: furo + 2 × anel anular. Em furo não metalizado (NP) "
                                  "fica só o furo, sem cobre em volta.",
         "External layer pad", "Pad on the outer layers: hole + 2 × annular ring. A non-plated (NP) hole gets "
                               "just the hole, with no copper around it."),
        ("Pad interno (sinal)", "Pad nas camadas internas de sinal, com o mesmo anel: furo + 2 × anel. É o pad "
                                "onde uma trilha interna se liga ao furo.",
         "Internal signal pad", "Pad on the inner signal layers, with the same ring: hole + 2 × annular ring. "
                                "It is where an inner trace connects to the hole."),
        ("Pad interno (plano)", "Abertura no plano (antipad) que afasta o furo do cobre do plano: pad + 2 × isolação "
                                "no metalizado, pad + isolação no NP. No metalizado é também o Ø externo do alívio.",
         "Internal plane pad", "Plane opening (antipad) that keeps the hole clear of the plane copper: pad + 2 × "
                               "isolation width when plated, pad + isolation width when NP. When plated it is also "
                               "the thermal relief outer Ø."),
        ("Alívio térmico", "Liga o furo metalizado ao plano por 4 raios em vez de cobre cheio, para o plano não "
                           "roubar o calor da soldagem. Ø interno = pad; Ø externo = pad + 2 × isolação.",
         "Thermal relief", "Connects the plated hole to the plane through 4 spokes instead of solid copper, so the "
                           "plane does not sink the soldering heat. Inner Ø = pad; outer Ø = pad + 2 × isolation "
                           "width."),
        ("Largura do raio (spoke)", "Largura de cada raio, escolhida pela faixa do furo (6 a 25 mil, tabela do "
                                    "Saturn). Raio mais largo conduz mais corrente e mais calor; mais estreito "
                                    "facilita a soldagem.",
         "Spoke width", "Width of each spoke, picked by hole size range (6 to 25 mil, Saturn's table). Wider "
                        "spokes carry more current and heat; narrower ones make soldering easier."),
    ],
    "Padstack: land BGA": [
        ("Land nominal", "Diâmetro do land de cobre que a IPC-7351 recomenda para a esfera escolhida, cerca de 75 a "
                         "85 % da esfera. É o valor para desenhar o footprint.",
         "Nominal land", "Copper land diameter that IPC-7351 recommends for the chosen ball, about 75 to 85 % of "
                         "the ball. It is the value to draw the footprint with."),
        ("Variação do land", "Faixa mín–máx da IPC-7351 para o land. A IPC-7351A manda usar o maior valor; o menor "
                             "ajuda quando falta espaço para passar trilhas entre os lands.",
         "Land variation", "IPC-7351 min–max range for the land. IPC-7351A calls for the largest value; the "
                           "smallest one helps when routing between the lands is tight."),
    ],
    "Padstack: condutor entre pads TH": [
        ("Pad máximo", "Maior pad que ainda deixa os condutores passarem entre dois pads na distância dada: "
                       "distância − W − 2·S (um condutor) ou distância − 2·W − 3·S (dois). Zero ou negativo: não cabe.",
         "Max pad diameter", "Largest pad that still lets the conductors run between two pads at the given pitch: "
                             "pitch − W − 2·S (one conductor) or pitch − 2·W − 3·S (two). Zero or negative: it "
                             "does not fit."),
        ("Anel anular resultante", "(pad máximo − furo)/2: o cobre que sobra em volta do furo. Precisa ficar ≥ o "
                                   "anel mínimo do fabricante ou da classe IPC; se não, reduza W ou S ou aumente a "
                                   "distância.",
         "Resulting annular ring", "(max pad − hole)/2: the copper left around the hole. It must be ≥ the fab's "
                                   "or IPC class minimum ring; if not, reduce W or S or increase the pitch."),
    ],
    "Padstack: condutor entre pads BGA": [
        ("Largura máxima do condutor", "Trilha mais larga que passa entre dois lands vizinhos mantendo S de cada "
                                       "lado: distância − land − 2·S, ou (distância − land − 3·S)/2 para cada um de "
                                       "dois condutores. Compare com a largura mínima do fabricante e com a que a "
                                       "impedância pede.",
         "Max conductor width", "Widest trace that runs between two adjacent lands while keeping S on each side: "
                                "pitch − land − 2·S, or (pitch − land − 3·S)/2 for each of two conductors. Compare "
                                "it with the fab's minimum width and with the width the impedance requires."),
    ],
    "Padstack: canto a canto": [
        ("Distância entre cantos", "Diagonal do pino retangular, √(a² + b²): é a maior medida do pino e o que "
                                   "precisa passar pelo furo.",
         "Corner to corner distance", "Diagonal of the rectangular pin, √(a² + b²): the largest dimension of the "
                                      "pin and what has to pass through the hole."),
        ("Broca mínima / máxima", "Faixa sugerida para a broca: diagonal + 8 mil a diagonal + 14 mil. São 0,15 mm "
                                  "(6 mil) de folga no furo acabado e 2 mil de plating. O Saturn sugere diagonal + 2 "
                                  "mil, e com o plating o pino não entra; "
                                  "acima da máxima a folga fica grande demais para a solda preencher.",
         "Min / max drill", "Suggested drill range: diagonal + 8 mil to diagonal + 14 mil. That is 0.15 mm "
                            "(6 mil) of clearance in the finished hole plus 2 mil of plating. Saturn suggests "
                            "diagonal + 2 mil, and once plated the pin does not fit; above the maximum the gap "
                            "is too wide for solder to fill."),
    ],
    "Indutor planar": [
        ("Diâmetro interno", "Diâmetro do vão central: Ø externo − 2·n·W − 2·(n − 1)·S. Se der zero ou menos, as "
                             "espiras não cabem.",
         "Inner diameter", "Diameter of the central opening: outer Ø − 2·n·W − 2·(n − 1)·S. At zero or below, "
                           "the turns do not fit."),
        ("Fator de preenchimento", "(Ø ext − Ø int)/(Ø ext + Ø int), de 0 a 1: quanto a espiral avança para o "
                                   "centro. Valores altos põem voltas pequenas perto do centro, que somam pouca "
                                   "indutância e bastante resistência.",
         "Fill factor", "(OD − ID)/(OD + ID), from 0 to 1: how far the spiral reaches into the center. High values "
                        "put small turns near the center, which add little inductance and plenty of resistance."),
        ("Indutância", "Wheeler modificada de Mohan et al. (1999): L = K1·µ0·n²·d_méd/(1 + K2·ρ), com K1 e K2 do "
                       "formato, d_méd a média dos diâmetros e ρ o fator de preenchimento. Erra até 11 % "
                       "numa espiral de uma camada com 2 ou mais voltas (de 8 a 20 % para menos com uma só), sem "
                       "plano de cobre logo abaixo.",
         "Inductance", "Mohan et al. (1999) modified Wheeler: L = K1·µ0·n²·d_avg/(1 + K2·ρ), with K1 and K2 set by "
                       "the shape, d_avg the mean diameter and ρ the fill factor. Within 11 % for a "
                       "single-layer spiral with 2 or more turns (8 to 20 % low with just one), with no copper plane "
                       "right below it."),
    ],
}
