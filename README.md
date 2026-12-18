# Titan PCB

Calculadoras de PCB **open source** para Windows, Linux e Android: impedância
(6 tipos de linha), par diferencial e crosstalk, corrente × temperatura
(IPC-2152 / IPC-2221), vias, padstack, espaçamento IPC-2221, fusão, PDN,
indutor planar e mais.

As fórmulas vêm de normas e artigos públicos (IPC-2141, IPC-2152, IPC-2221C,
IPC-2251, IPC-2316, IPC-7351, Hammerstad & Jensen, Kirschning & Jansen,
Wadell, Onderdonk, Mohan et al., Simonovich) e os resultados foram conferidos,
número a número, contra o Saturn PCB Toolkit V8.48 (freeware da Saturn PCB
Design, Inc.). Projeto independente: não contém código nem binários do Saturn.

## Instalar

Baixe na página de [Releases](https://github.com/gusTavPeres/titan-pcb/releases/latest):

| Sistema | Arquivo | Como instalar |
|---|---|---|
| Windows 10/11 | `Titan_PCB-X.Y.Z.msi` | dois cliques. Sem assinatura paga: o SmartScreen pede "Mais informações → Executar assim mesmo" |
| Ubuntu 24.04 / 26.04, Debian 13 | `titan-pcb-app_X.Y.Z-1~<distro>_amd64.deb` | `sudo apt install ./titan-pcb-app_*.deb` |
| Outras distros Linux | `Titan_PCB-X.Y.Z-x86_64.flatpak` | `flatpak install --user Titan_PCB-*.flatpak` |
| Android 8+ | `titan-pcb-app-X.Y.Z-signed.apk` | abra o arquivo no celular e permita "instalar apps desconhecidos" |
| Qualquer um com Python ≥ 3.10 | — | `pip install git+https://github.com/gusTavPeres/titan-pcb` e `titan-pcb-gui` |

**Atualizar:** instale o arquivo da versão nova por cima; as configurações e
o atalho continuam. O app mostra um botão quando sai versão nova no GitHub.

## Calculadoras

Todas recalculam a cada tecla. O painel **Opções** (cobre base e plating,
fator de etch, substrato com Er/Tg, ambiente, elevação de temperatura e norma
de corrente) vale para todas, como no Saturn.

| Página | O que calcula |
|---|---|
| Er Effective | permissividade efetiva da microstrip com espessura e dispersão |
| Impedância | Zo, Lo, Co, Tpd: microstrip, microstrip embutida, stripline, stripline assimétrica, dual stripline, coplanar |
| Par diferencial | Zdiff, Zodd, Zeven, NEXT (Kb, Kb'), 6 geometrias, protocolos (USB, PCIe, HDMI, DDR...) com tolerância |
| Crosstalk (não suportado) | a calculadora "Unsupported" do Saturn, reproduzida como é |
| Propriedades do condutor | corrente × elevação (IPC-2152 com/sem modificadores, IPC-2221), resolver largura, resistência, queda, pele |
| Via | C, L, Zo, ressonância, T10-90, resistência, corrente, resistência térmica, N vias |
| Vias diferenciais / stub | Zdiff da via e comprimento máximo de stub pela taxa |
| Banda / compr. máx. | IPC-2251 e domínio da frequência, por tempo de subida ou frequência |
| Fusão | corrente de fusão (Onderdonk) |
| Espaçamento | IPC-2221C, inclusive acima de 500 V |
| Indutor planar | Mohan (quadrado, hexagonal, octogonal, circular) |
| PDN | impedância alvo, capacitância e reatância entre planos |
| Cristal / PPM | capacitores de carga, PPM ↔ Hz |
| Térmico | junção do dispositivo e do dissipador |
| Reatância, comprimento de onda, resistor embutido | — |
| Lei de Ohm, associações / atenuadores | V/I/R, LED, série/paralelo com tensão, π e T com Zin ≠ Zout |
| Conversões | distância, temperatura, dB/dBm/volts, retangular ↔ polar, graus ↔ rad |
| Fios AWG | diâmetro, resistência, corrente, queda |
| Padstack (5 páginas) | pad passante (metalizado ou não, furos padrão), land BGA (IPC-7351), condutor(es) entre pads TH/BGA, canto a canto |
| Tabelas mecânicas | brocas e parafusos |

Onde o Saturn tem bug (resultado que depende da ordem dos cliques, unidade
misturada), o comportamento escolhido está comentado no código.

## Como o código é organizado

```
titan_pcb/            os cálculos (uma calculadora por módulo, só stdlib) + CLI
titan_pcb/forms.py    as páginas: campos, padrões e como mostrar o resultado
titan_pcb/gui.py      interface Tkinter (pip)
titan_pcb_app/        interface Toga: o mesmo app no Windows, Linux e Android
tests/                valores de referência lidos do Saturn V8.48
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
3.13). Só se tudo passar ele gera o MSI, os .deb, o Flatpak e o APK assinado
e publica a Release. Uma tag que não bate com a versão do código é recusada.

## Licença

MIT. Veja [LICENSE](LICENSE).
