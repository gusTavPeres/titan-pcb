# Saturn PCB Open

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
| Planar Inductors (Mohan) | ✅ |
| PDN Calculator (impedância alvo + capacitância de plano) | ✅ |
| Ohm's Law (E-I-R, LED, R/C/L, PI/T) | ✅ (E-I-R validado) |
| Padstack Calculator (Thru-Hole Pad) | ✅ (básico) |
| Minimum Conductor Spacing (IPC-2221C) | ✅ tabela extraída |
| Mechanical Info (AWG, brocas, parafusos) | ✅ tabelas extraídas |
| Bandwidth & Max Conductor Length | ✅ (ambos os métodos) |
| Conductor Impedance | 🚧 em validação (er_eff ok; Zo/Lo/Co/Tpd ajustando) |
| Conductor Properties (IPC-2152/2221) | 🚧 próximo |
| Differential Pairs / Crosstalk | 🚧 próximo |
| Via Properties | 🚧 próximo |
| Padstack (BGA, condutor/pad, canto a canto) | 🚧 próximo |

## Uso

```bash
pip install -e .

saturn-pcb er-effective --w 17 --h 10 --er 4.6 --freq 500 --copper 2.1
saturn-pcb reactance --freq 1 --freq-unit MHz --cap 1 --cap-unit uF --ind 1 --ind-unit mH
saturn-pcb wavelength --value 10 --method Period --period-unit ns --er 4
saturn-pcb fusing --w 10 --time 1 --copper 2.1
saturn-pcb planar-inductor --turns 5 --width 10 --spacing 10 --outer 350
saturn-pcb pdn --rail 5 --current 2 --transient 50 --ripple 5 --area 5 --distance 2
saturn-pcb bandwidth --tr 1 --er 4.6
saturn-pcb spacing --voltage "> 500V" --device "B1 - Bare PCB"
saturn-pcb wire --awg "4/0" --load 5 --length 10
```

## Estrutura

- `saturn_pcb/` — pacote Python (uma calculadora por módulo)
- `saturn_pcb/data/` — tabelas extraídas/convertidas para JSON:
  - `wire_gauge.json` (44 bitolas AWG)
  - `materials.json` (45 substratos, Er e Tg)
  - `spacing_ipc2221c.json` (tabela de espaçamento mínimo)
  - `drill_chart.json`, `screws_imperial.json`, `screws_metric.json`
- `tests/` — testes com valores de referência do Saturn V8.48

## Testes

```bash
pytest -q
```

## Notas de implementação

- O Saturn usa `pi = 3.14159`, `1 oz = 1.4 mil`, `mu0 = 1.256e-6` e
  `c = 299792458 m/s`; essas constantes foram mantidas para casar a saída.
- O Er Effective reproduz inclusive a dependência da **espessura total de
  cobre** (base + plating) e a dispersão em frequência com
  `fn = f[GHz] * H[mm]` usada pelo Saturn.
- O PDN usa o coeficiente prático `C[pF] = 225 * Er * A[in²] / d[mil]`.
- Para `> 500V` em Minimum Conductor Spacing, a tabela foi extraída em 501 V;
  a extrapolação para outra tensão é proporcional (a confirmar).
