# Titan PCB

Implementação **open source em Python** das calculadoras do Saturn PCB Toolkit,
reimplementadas a partir de normas e fórmulas públicas (IPC-2152, IPC-2221C,
IPC-2251, IPC-2316, Hammerstad & Jensen, Kirschning & Jansen, Onderdonk,
Mohan et al. etc.) e validadas numericamente contra o software original.

> Projeto independente, sem código-fonte ou binários do Saturn PCB Toolkit.
> O Saturn PCB Toolkit é freeware de Saturn PCB Design, Inc.; este repositório
> não redistribui o binário nem seus recursos.

## Status

Validadas contra o Saturn PCB Toolkit V8.48 (arredondamento de 4–5 casas):

| Calculadora | Status |
|---|---|
| Er Effective (Hammerstad-Jensen + espessura + dispersão) | ✅ exato |
| Conversion Calculator | ✅ |
| XC-XL Reactance | ✅ |
| Wavelength Calculator | ✅ |
| Fusing Current (Onderdonk) | ✅ |
| Embedded Resistors | ✅ |
| PPM-XTAL Calculator | ✅ |
| Thermal Management | ✅ |
| Planar Inductors (Mohan) | ✅ (inclusive W ≠ S) |
| PDN Calculator (impedância alvo + capacitância de plano) | ✅ |
| Ohm's Law (E-I-R, LED, R/C/L, PI/T) | ✅ (E-I-R validado) |
| Padstack Calculator (Thru-Hole Pad) | ✅ (básico) |
| Minimum Conductor Spacing (IPC-2221C) | ✅ tabela + regra por volt acima de 500 V |
| Mechanical Info (AWG, brocas, parafusos) | ✅ tabelas extraídas |
| Bandwidth & Max Conductor Length | ✅ (ambos os métodos) |
| Conductor Impedance (microstrip) | ✅ Zo/Lo/Co/Tpd exatos, com dispersão |
| Conductor Properties (IPC-2152/2221) | 🚧 próximo |
| Differential Pairs / Crosstalk | 🚧 próximo |
| Via Properties | 🚧 próximo |
| Padstack (BGA, condutor/pad, canto a canto) | 🚧 próximo |

## Uso

```bash
pip install .            # ou pip install -e . para desenvolver

titan-pcb-gui            # interface gráfica (Tkinter, sem dependências)
titan-pcb gui            # idem

titan-pcb er-effective --w 17 --h 10 --er 4.6 --freq 500 --copper 2.1
titan-pcb reactance --freq 1 --freq-unit MHz --cap 1 --cap-unit uF --ind 1 --ind-unit mH
titan-pcb wavelength --value 10 --method Period --period-unit ns --er 4
titan-pcb fusing --w 10 --time 1 --copper 2.1
titan-pcb planar-inductor --turns 5 --width 10 --spacing 10 --outer 350
titan-pcb pdn --rail 5 --current 2 --transient 50 --ripple 5 --area 5 --distance 2
titan-pcb bandwidth --tr 1 --er 4.6
titan-pcb impedance --w 17 --h 10 --er 4.6 --freq 500 --copper 2.1
titan-pcb spacing --voltage 1000 --device "B1 - Bare PCB"
titan-pcb wire --awg "4/0" --load 5 --length 10
```

## Interface gráfica

Lista de calculadoras à esquerda, recálculo a cada tecla. O painel **Opções**
(cobre base, plating, fator de etch, substrato/Er e temperatura ambiente) vale
para todas as calculadoras, como no Saturn. Unidades em mil, com mm ao lado;
vírgula decimal é aceita. A aba *Tabelas mecânicas* mostra brocas e parafusos.

## Estrutura

- `titan_pcb/` — pacote Python (uma calculadora por módulo; `gui.py` é a interface)
- `titan_pcb/data/` — tabelas extraídas/convertidas para JSON:
  - `wire_gauge.json` (44 bitolas AWG)
  - `materials.json` (45 substratos, Er e Tg)
  - `spacing_ipc2221c.json` (tabela de espaçamento mínimo)
  - `drill_chart.json`, `screws_imperial.json`, `screws_metric.json`
- `tests/` — testes com valores de referência do Saturn V8.48

## Testes

```bash
pip install pytest
python -m pytest -q      # o teste da GUI é pulado se não houver display
```

## Notas de implementação

- O Saturn usa `pi = 3.14159`, `1 oz = 1.4 mil`, `mu0 = 1.256e-6` e
  `c = 299792458 m/s`; essas constantes foram mantidas para casar a saída.
- O Er Effective reproduz inclusive a dependência da **espessura total de
  cobre** (base + plating) e a dispersão em frequência com
  `fn = f[GHz] * H[mm]` usada pelo Saturn.
- O PDN usa o coeficiente prático `C[pF] = 225 * Er * A[in²] / d[mil]`.
- Acima de 500 V, o Minimum Conductor Spacing soma o valor por volt da
  IPC-2221 (B1 0,0025 mm/V, B2 0,005, B3 0,025, B4–A7 0,00305, A8 0,0061) a
  partir do valor tabelado em 501 V; confere com o Saturn em 1000 V e 2500 V.
- O Saturn (e portanto o Titan) usa `f(u) = 6.28318` fixo no Z01 de
  Hammerstad & Jensen, em vez de `6 + (2π−6)·exp(−(30.666/u)^0.7528)`. Isso
  dá Zo ~2% acima do H&J publicado em W/H ≈ 1,7. Mantido para casar com o
  original; está isolado em `er_effective.z01`.
- O Conductor Impedance usa c = 11,8 in/ns no Tpd e a dispersão de Zo
  `Zo(f) = Zo(0)·√(εeff0/εeff(f))·(εeff(f)−1)/(εeff0−1)`, como o Saturn.
- O IPC-2251 para microstrip usa `0.457·Er + 0.67` (valor do Saturn; a
  IPC-2141 cita 0,475).
