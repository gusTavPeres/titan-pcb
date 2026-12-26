# Titan PCB

Calculadoras de PCB **open source** para Windows, Linux e Android: impedância
(6 tipos de linha), par diferencial e crosstalk, corrente × temperatura
(IPC-2152 / IPC-2221), vias, padstack, espaçamento IPC-2221, fusão, PDN,
indutor planar e mais.

As fórmulas vêm de normas e artigos públicos (IPC-2152, IPC-2221C, IPC-2251,
IPC-2316, IPC-7351, Hammerstad & Jensen, Kirschning & Jansen, Wheeler, Cohn,
Onderdonk, Mohan et al., Simonovich). Os resultados foram conferidos, número a
número, contra o Saturn PCB Toolkit V8.48 (freeware da Saturn PCB Design, Inc.),
e **onde o Saturn erra, o Titan não copia**: [veja a lista](#onde-o-titan-discorda-do-saturn).
Projeto independente: não contém código nem binários do Saturn.

## Instalar

Baixe na página de [Releases](https://github.com/gusTavPeres/titan-pcb/releases/latest):

| Sistema | Arquivo da Release | Como instalar |
|---|---|---|
| Windows 10/11 | `.msi` | dois cliques. Sem certificado pago, o SmartScreen pede "Mais informações → Executar assim mesmo" |
| Ubuntu 24.04 / 26.04, Debian 13 | `.deb` com o nome da sua distro | `sudo apt install ./titan-pcb-app_*.deb` |
| Outras distros Linux | `.flatpak` | `flatpak install --user Titan*.flatpak` |
| Android 8+ | `-signed.apk` | abra o arquivo no celular e permita "instalar apps desconhecidos" |
| Qualquer um com Python ≥ 3.10 | — | `pip install git+https://github.com/gusTavPeres/titan-pcb` e `titan-pcb-gui` |

**Atualizar:** instale o arquivo da versão nova por cima; as configurações e
o atalho continuam. O app mostra um botão quando sai versão nova no GitHub.

## Figuras

Cada calculadora desenha, com os números que você digitou, o que está sendo
decidido: cortes transversais em escala com as cotas (trilhas, planos, vias,
pads, espiral do indutor), esquemas com os valores calculados (atenuadores,
divisores, LED, cristal) e gráficos com o ponto de operação marcado (NEXT/FEXT
no tempo, corrente × largura, Xc/Xl × frequência, impedância do PDN). A figura
acompanha a digitação, em mil ou mm, no PC e no celular.

![Algumas figuras do Titan PCB](docs/figuras.png)

Abaixo da figura, **Como ler os resultados** explica cada métrica da página:
o que o número é, de onde vem (fórmula ou norma) e quando importa.

## Português ou inglês

O idioma se escolhe nas **Opções** (*Idioma / Language*). Começa pelo idioma do
sistema e fica gravado para a próxima vez. Trocar refaz a tela sem perder o que
foi digitado. Tudo é traduzido: rótulos, resultados, avisos, erros, figuras e
explicações. Nomes que são dados ficam como estão: tipos do Saturn
("Edge Cpld Ext"), protocolos, materiais e unidades. A linha de comando
continua em português.

## Calculadoras

Todas recalculam enquanto você digita. O painel **Opções** (cobre base e
plating, fator de etch, substrato com Er/Tg, ambiente, elevação de temperatura,
norma de corrente e **unidades mil ou mm**) vale para todas, como no Saturn.
Trocar mil ↔ mm converte os valores já digitados.

| Página | O que calcula |
|---|---|
| Er efetivo | permissividade efetiva da microstrip com espessura e dispersão |
| Impedância | Zo, Lo, Co, Tpd: microstrip, microstrip embutida, stripline, stripline assimétrica, dual stripline, coplanar |
| Par diferencial | Zdiff, Zodd, Zeven, NEXT (Kb, Kb'), 6 geometrias, protocolos (USB, PCIe, HDMI, DDR...) com tolerância |
| Crosstalk (NEXT / FEXT) | ruído na trilha vizinha (microstrip ou stripline): picos exatos com driver/receptor reais, Kb/Kf, saturação; conferido contra solver de campo e SPICE ([detalhes](#crosstalk)) |
| Propriedades do condutor | corrente × elevação (IPC-2152 com/sem modificadores, IPC-2221), resolver largura, resistência, queda, pele |
| Via | C, L, Zo, ressonância, T10-90, resistência, corrente, resistência térmica, N vias |
| Vias diferenciais / stub | Zdiff da via e comprimento máximo de stub pela taxa |
| Banda / compr. máx. | IPC-2251 e domínio da frequência, por tempo de subida ou frequência |
| Fusão | corrente de fusão (Onderdonk), trilha externa ou interna |
| Espaçamento | IPC-2221C, com o nome de cada classe (interna, externa, máscara, verniz, altitude), inclusive acima de 500 V |
| Indutor planar | Mohan (quadrado, hexagonal, octogonal, circular) |
| PDN | impedância alvo, capacitância e reatância entre planos |
| Cristal / PPM | capacitores de carga, PPM ↔ Hz |
| Térmico | junção, cápsula e dissipador, com as três resistências térmicas em série |
| Reatância, comprimento de onda, resistor embutido | — |
| Lei de Ohm, associações / atenuadores | V/I/R, LED, série/paralelo com tensão, π e T com Zin ≠ Zout |
| Conversões | distância, temperatura, dB/dBm/volts, retangular ↔ polar, graus ↔ rad |
| Fios AWG | diâmetro, resistência, corrente, queda |
| Padstack (5 páginas) | pad passante (metalizado ou não, furos padrão), land BGA (IPC-7351), condutor(es) entre pads TH/BGA, canto a canto |
| Tabelas mecânicas | brocas e parafusos |

## Onde o Titan discorda do Saturn

Até a 1.6 o Titan reproduzia o Saturn também nos erros. Uma revisão independente
refez as contas com um solucionador de campo 2D e um modelo térmico próprios; desde
a 1.7, estes resultados são diferentes de propósito:

| O quê | Saturn (e Titan até a 1.6) | Titan 1.7 |
|---|---|---|
| Microstrip | 1 a 3 % a mais | −1 a 0 % |
| Stripline (IPC-2141) | até −148 %: com trilha larga, impedância negativa | 0,5 % |
| Stripline assimétrica e dual | −31 % a +38 % (opções "IPC-2141" e "Wadell"), ou negativa | −1 a +3 % |
| Microstrip embutida | até −77 % | −5 a 0 % |
| Par pela borda, microstrip | até +34 % (placa de 1,6 mm e 2 camadas: 136 Ω onde são 101) | −7 a 0 % |
| Par pela borda, camada interna | −20 % a +30 %, ou negativa | −5 a +4 % |
| Par pela borda, embutido | até −39 % | −8 a +1 % |
| Par broadside | −44 % a +182 % | −4 a +1 % |
| Resistência da trilha e da via | temperatura corrigida duas vezes: +16 % a 42 °C, +24 % a 85 °C | uma vez |
| Condutores em paralelo com carga | temperatura com a corrente de um só: 28 °C onde são ~170 | corrente de cada um, somadas |
| Resposta ao degrau da via | usa o Z da própria via | Z da trilha (50 Ω), como em Johnson |
| Perda nas vias diferenciais | 40·log(1−\|Γ\|): 28 vezes a real nos valores padrão | pior caso exato do descasamento |
| Broca para pino quadrado | diagonal + 2 mil: com o plating, o pino não entra | diagonal + 0,15 mm + plating |
| Furo, plating, altura ou elevação fora da faixa | troca o número calado | avisa |

As faixas de erro das impedâncias são de ~260 geometrias sorteadas, com trilha não mais
estreita que o cobre e cobre até metade da altura até o plano; fora disso a tela avisa.
Uma amostra está em `tests/test_field_solver.py`, e os valores lidos do Saturn continuam
nos testes, com o fator exato que separa um do outro.

**Onde desconfiar:** os fatores de espessura da placa e de plano da IPC-2152 são os do
Saturn (a norma é paga e não foi conferida); num modelo térmico, placa acima de 80 mil
e plano pequeno ajudam menos do que eles dizem. A tela avisa.

## Crosstalk

O Saturn tem uma calculadora de crosstalk escondida ("Unsupported") que o
próprio fabricante diz não confiar. A do Titan foi feita do zero pela teoria de
linhas acopladas:

1. impedâncias e permissividades dos modos par e ímpar: Kirschning & Jansen
   (microstrip) e Cohn (stripline), com correção de espessura do cobre;
2. L, Lm, C, Cm exatos a partir dos modos;
3. tensão na vítima com qualquer impedância de driver e receptor (casado,
   aberto, ohms), além das estimativas clássicas Kb e Kf;
4. com perdas e dispersão (padrão): dispersão de Kirschning & Jansen, Dk/Df
   causais (Djordjevic-Sarkar, a partir de Er e tanδ a 1 GHz), cobre com DC,
   efeito pelicular por modo (regra de Wheeler), indutância interna e
   rugosidade (Hammerstad); cada modo vira uma linha com perdas resolvida no
   domínio da frequência e volta ao tempo por FFT. Mostra também o tempo de
   subida que chega na ponta distante.

Conferência (todas gravadas em `tests/test_crosstalk.py`):

| Peça | Contra | Resultado |
|---|---|---|
| Modos par/ímpar | solver de campo 2D atlc, 100 geometrias | Kb dentro de ~7 % com acoplamento forte (S/h ≤ 0,8); erro absoluto < 0,005 nos pares afastados |
| Tempo, sem perdas | ngspice (linhas acopladas discretizadas) | NEXT ≤ 1,5 %, FEXT ≤ 4 %, inclusive driver 25 Ω e receptor aberto |
| Dispersão | qucsator (Qucs) | idêntica (10⁻⁶) com a mesma fórmula; o Qucs tem um erro de digitação no termo p1 (o artigo e o KiCad usam a forma do Titan) |
| Perda no dielétrico | qucsator | ~1 % até 5 GHz |
| Perda no cobre | Pozar (stripline) e Pucel-Massé-Hartwig (microstrip) | ≤ 5 % e ~6 % (o modelo de Hammerstad do Qucs dá 10–20 % a mais) |
| Tempo, com perdas e reflexões | ngspice com R e G | NEXT ≤ 1,5 %, FEXT ≤ 4 % |

Limites: trilha muito estreita com cobre muito grosso (T/W > 0,25) pode errar
mais de 10 % em Z; as fórmulas de dispersão valem até f·h ≈ 25 GHz·mm;
retorno de corrente por plano ideal (sem ressonância de plano nem vias).

## Como o código é organizado

```
titan_pcb/            os cálculos (uma calculadora por módulo, só stdlib) + CLI
titan_pcb/forms.py    as páginas: campos, padrões e como mostrar o resultado
titan_pcb/figures*.py uma figura por página (drawing.py: primitivas, SVG e gráficos)
titan_pcb/i18n*.py    idioma: tr("texto em português") + catálogos em inglês e explicações
titan_pcb/gui.py      interface Tkinter (pip)
titan_pcb_app/        interface Toga: o mesmo app no Windows, Linux e Android
tests/                valores lidos do Saturn V8.48, de um solucionador de campo e de simulação
```

Um algoritmo existe num lugar só (`titan_pcb/`). As duas interfaces e todos os
instaladores leem o mesmo código, então corrigir uma fórmula corrige em todas
as plataformas.

## Desenvolver e lançar versão

```bash
pip install -e . pytest
python -m pytest -q          # o teste da GUI é pulado sem display
titan-pcb-gui                # Tkinter
pip install briefcase && briefcase dev   # app Toga a partir do código
```

Lançar uma versão:

```bash
python tools/bump.py 1.1.0   # troca a versão em todos os lugares
# anote no CHANGELOG.md, depois:
git commit -am "v1.1.0" && git tag v1.1.0 && git push --follow-tags
```

O GitHub Actions roda os testes em Linux, Windows e macOS (Python 3.10 e
3.13), gera o MSI, os .deb, o Flatpak e o APK assinado e **instala cada um
numa máquina limpa** (contêineres Ubuntu 24.04/26.04 e Debian 13, Windows,
Flatpak com runtime do Flathub, emulador Android). O app instalado roda o
autoteste: percorre todas as páginas em mil e em mm, troca o material e mede o
pior caso do crosstalk com perdas. A Release só sai se tudo passar. Uma tag que
não bate com a versão do código é recusada.

Autoteste à mão: `TITAN_PCB_SELFTEST=/tmp/st.txt titan-pcb-app` (desktop) ou
`adb shell setprop debug.titanpcb.selftest 1` antes de abrir o app (Android;
resultado no logcat).

## Licença

MIT. Veja [LICENSE](LICENSE).
