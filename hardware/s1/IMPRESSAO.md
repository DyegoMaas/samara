# Sâmara S1 · Primeira impressão

Confira a escala em milímetros. Abra os 3MF como geometria e escolha o perfil real
da sua máquina. Cada mesa tem 220 × 220 mm. Os arquivos não trazem comandos
de aquecimento, deslocamento ou extrusão.

## Comece pela mesa 00

- **Q1** reproduz a placa de 4 mm do motor. Prove os quatro rasgos M3
  de 3,45 × 4,95 mm, a cruz de 16 × 19 e o vão de Ø8,4. Sem hélice ou bateria,
  confira o sentido da rosca, o avanço traseiro e o engate sem tocar as bobinas.
- **Q2** tem um canto recortado junto ao alojamento maior. Seguem os diâmetros
  de 19,24, 16,20, 10,28 e 8,15 mm, um quadrado de 10,4 e os furos de
  1,70, 2,12 e 2,35 mm. Meça nos dois eixos e compare aos componentes reais.
- Use a régua de 100 mm no rodapé de cada folha de `gabaritos-s1.pdf`.
  Imprima em A4 paisagem, tamanho real. Desative o ajuste à página.
- A folha 1 usa as massas nominais. Para peças já pesadas, gere o gabarito A4
  na balança de `projeto.html` no kit completo. T08 atravessa T01 nas estações
  +21,49 mm na face superior e +22,51 mm na inferior. Confira o equilíbrio antes de marcar.

## Mesas de montagem

| Mesa | Conteúdo | Suportes do estudo |
|---|---|---|
| 01 | Núcleo C1, suporte P1, mesa G1, estribo G2 e garfo G3 | Sim |
| 02 | Quatro hastes L2, quatro chavetas L3, luva L4 e anel L5 | Não |
| 03 | Nervuras W1 a W9, da menor à maior corda | Não |
| 04 | T1 a T5, J1 a J3, coroa L1, ponte C2, berço G4 e alavanca W10 | Não |
| 05 | Berços Q3, Q4 e Q5 para montagem da asa | Não |

Veja códigos, quantidades, posições e dimensões em `mesas/layout.csv`.
Os STL são uma alternativa às mesas. Use a quantidade de `STL/mesa.csv`.
As peças Q são ferramentas. As quatro mesas de voo somam 36 peças
e 171,13 g sem suportes.

O cálculo usa PETG Ø1,75 mm com densidade de 1,27 g/cm³, bico de 0,4 mm, camada
de 0,20 mm, largura de 0,45 mm, Arachne, 3 perímetros e preenchimento retilíneo
de 100%. O limiar de suporte foi de 50°. Ajuste temperaturas e velocidade com
um perfil validado para o seu filamento. Confira a primeira camada, as pontes,
os dentes, os furos e o contorno das nervuras antes de imprimir.

Apenas a mesa 01 exige suportes no perfil de referência. Para uma primeira
prova, fatie as peças dela separadamente. Se usar borda de adesão, saia ou
grampos, confira a área livre. A menor margem nominal na mesa 03 é 8 mm.

As hastes ficam deitadas. No núcleo, o rebaixo comum de J06 deixa 1,5 mm de
PETG sob as cabeças. Confira o giro do pinhão e o espaço para a ferramenta.
Prove em material separado a rosca radial de J07, a retenção da coroa, as
chavetas, os tubos e os pinos. Meça cada peça sem os suportes e registre
os valores em uma cópia de `bancada-s1.csv`.

A tripá H1 é comercial. A representação da hélice no STEP serve para medir
ocupação. Mantenha baterias, motor e hélice desconectados durante as provas
de montagem. O estudo ainda exige validação estrutural e elétrica em bancada
e contenção dimensionada antes de qualquer ensaio rotativo.
