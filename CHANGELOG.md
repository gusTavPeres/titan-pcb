# Changelog

## 1.8.0 (2026-12-26)

Visual novo no PC (Linux, Windows e Mac). As contas são as mesmas da 1.7.

- **Páginas em grupos à esquerda:** sinal, corrente e isolação, alimentação e componentes,
  padstack e consulta.
- **Campos no meio, figura e resultado à direita,** com o resultado principal em destaque
  logo abaixo da figura. Em fusão, espaçamento, vias e resistor, a ordem mudou por isso.
- **Tema escuro,** que segue o do sistema.
- Legenda do crosstalk em inglês quando o programa está em inglês.

## 1.7.0 (2026-12-26)

Revisão independente de todas as contas. **Se você usou a 1.6 ou anterior para alta
tensão, para impedância de camada interna ou de par diferencial, ou para condutores em
paralelo, refaça a conta.**

- **Espaçamento:** a classe dizia só "B1 - Bare PCB", e era a de camada interna. Em
  trilha externa a 325 V saía 0,25 mm; são 2,5 mm. Agora cada classe tem o nome por
  extenso, e o padrão é a externa sem revestimento (B2).
- **"1,000" e "1.000"** viravam 1. Números assim, terminados em zero e com três casas,
  são recusados com a explicação ("escreva 1000 ou 1").
- **Condutores em paralelo:** toda corrente é a de cada condutor, e a temperatura sai da
  soma. Antes 4 trilhas de 5 A mostravam 28 °C.
- **Todas as impedâncias, menos a coplanar,** com fórmulas novas ou corrigidas, medidas contra
  um solucionador de campo (tabela no README): stripline, assimétrica, dual, microstrip,
  embutida e os seis pares diferenciais. As opções "IPC-2141" e
  "Wadell" da assimétrica saíram.
- **Resistência** de trilha e via sem a segunda correção de temperatura do Saturn.
- **Térmico** soma junção-cápsula, interface e dissipador. Antes mostrava a junção mais
  fria que o dissipador.
- **Fusão** em camada interna, sem o plating.
- **"Resolver largura"** nas IPC-2221 e 2152 sem modificadores dá a largura do layout, não
  só a média da seção.
- Avisos: Tg com a corrente de carga, placa grossa, plano pequeno, curva externa antiga da
  IPC-2221, geometria fora da faixa das fórmulas.
- Vias: T10-90 com o Z da trilha; perda por descasamento exata; valor fora da faixa vira erro.
- Broca para pino quadrado com espaço para o plating; retangular → polar no quadrante certo;
  parafusos 2-56, 2-64, 5-40 e M20 com erro de digitação; materiais sem Tg não quebram mais
  as páginas; número negativo onde não faz sentido é recusado; em inglês, a figura do condutor
  mostrava outra largura.

## 1.6.0 (2026-12-19)

- Interface em português ou inglês: seletor nas Opções, começa pelo idioma do
  sistema e fica gravado; trocar refaz a tela sem perder o que foi digitado.
  Tudo traduzido (rótulos, escolhas, resultados, avisos, erros, figuras).
- "Como ler os resultados" em todas as calculadoras: o que cada métrica é, de
  onde vem e quando importa.
- Testes: toda página roda em inglês (padrões + variações aleatórias) e falha se
  sobrar texto sem tradução; o autoteste do app instalado também passa em inglês.
- Correções: área do resistor embutido e broca do canto a canto em mm quando as
  unidades são mm; atenuação inválida não apaga mais as associações; erro de
  domínio matemático do Python 3.14 aparece traduzido; página "Er Effective"
  vira "Er efetivo"; escolhas do indutor planar e da lei de Ohm em português.

## 1.5.0 (2026-12-19)

- Figuras em todas as calculadoras, desenhadas com os valores digitados:
  cortes em escala com cotas, esquemas com os valores calculados e gráficos com
  o ponto de operação. Mesmo desenho no Tkinter, no app (Windows, Linux,
  Android) e em SVG (`titan_pcb.drawing`).
- Interface Tkinter: Opções viram a primeira página da lista, para caber a figura.
- Autoteste do app também confere o desenho das figuras.

## 1.4.0 (2026-12-18)

- Unidades mil ou mm (opção global); trocar converte o que já foi digitado.
- App: corrigida a troca de material no app Toga (Windows/Linux/Android), que
  não chegava ao cálculo (fator de material da IPC-2152 com modificadores).
- App: recálculo 0,25 s depois da última tecla (no celular o pior caso do
  crosstalk com perdas leva ~1 s).
- Validação de entrada: frequência e corrente negativas, geometria inválida no
  par diferencial, nan/inf; limite para o cálculo com perdas não travar.
- Teste de robustez (entradas aleatórias em todas as páginas) e autoteste do
  app instalado; o CI instala cada instalador numa máquina limpa e roda o
  autoteste antes de publicar.
- Flatpak no runtime GNOME 51 (o GNOME 48 saiu de suporte em março de 2026).

## 1.3.0 (2026-12-18)

- Crosstalk com perdas e dispersão (`crosstalk.crosstalk_lossy`, padrão na
  página): dispersão de Kirschning & Jansen para microstrip acoplada, Dk/Df
  causais (Djordjevic-Sarkar), perdas no cobre por modo (Wheeler: DC, efeito
  pelicular, indutância interna, rugosidade de Hammerstad) e no dielétrico,
  resolvido no domínio da frequência e por FFT, com driver/receptor reais.
- `crosstalk.coupled_sparams`: parâmetros S do par (passagem, NEXT, FEXT).
- Conferido contra qucsator, Pozar, Pucel e ngspice (testes).

## 1.2.0 (2026-12-18)

- Crosstalk novo (`titan_pcb.crosstalk`, página "Crosstalk (NEXT / FEXT)"):
  modos par/ímpar por Kirschning & Jansen e Cohn com espessura de cobre,
  picos exatos de NEXT/FEXT com qualquer driver/receptor, conferido contra
  solver de campo (atlc) e SPICE. Substitui a página que reproduzia a
  calculadora "Unsupported" do Saturn (a função antiga fica na biblioteca,
  marcada como não recomendada).

## 1.1.0 (2026-12-18)

- `conductor_properties.conductor_width_mod`: largura pela corrente com IPC-2152
  COM modificadores (plano, espessura da placa, paralelos, material), que o
  Saturn não oferece. Devolve a largura da base desenhada no layout e
  `limited=True` quando a trilha mínima já leva a corrente pedida.
- Propriedades do condutor: "resolver largura" agora funciona também com a
  norma padrão (IPC-2152 com modificadores).

## 1.0.0 (2026-12-18)

- Instaladores para Windows (.msi), Linux (.deb, Flatpak) e Android (.apk), app em Toga;
  aviso de versão nova dentro do app.
- Todas as calculadoras do Saturn V8.48: impedância de 6 tipos de linha, par
  diferencial + NEXT, crosstalk, Conductor Properties (IPC-2152 com/sem
  modificadores, IPC-2221), Via Properties e vias diferenciais/stub, padstack
  (BGA, condutor entre pads, canto a canto), dissipador, atenuadores com
  Zin ≠ Zout, conversões completas, banda por frequência.
- Interface Tkinter leve (`titan-pcb-gui`) para quem instala via pip.
- Conductor Impedance (microstrip) com Zo/Lo/Co/Tpd idênticos ao Saturn V8.48.
- Minimum Conductor Spacing acima de 500 V pela regra por volt da IPC-2221.
- Planar Inductors corrigido para largura ≠ espaçamento.

## 0.1.0

- Reimplementação inicial das calculadoras em Python.
