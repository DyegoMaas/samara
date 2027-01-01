# Sâmara S1 · Primeira impressão

Confira a escala em milímetros. Abra os 3MF como geometria e escolha o perfil real
da sua máquina. Cada mesa tem 220 × 220 mm. Os arquivos não trazem comandos
de aquecimento, deslocamento ou extrusão.

## Comece pela mesa 00

- **Q1** reproduz a placa de 3 mm do motor. Prove os quatro rasgos M3
  de 3,45 × 4,95 mm, a cruz de 16 × 19 e o vão de Ø8,4. Sem hélice ou bateria,
  confira o sentido da rosca, o avanço traseiro e o engate sem tocar as bobinas.
- **Q2** tem um canto recortado junto ao alojamento maior. Seguem os diâmetros
  de 15,15, 12,15, 10,15 e 8,15 mm, um quadrado de 10,4 e os furos de
  1,70, 2,12 e 2,20 mm. Meça nos dois eixos e compare aos componentes reais.
- Use a régua de 100 mm no rodapé de cada folha de `gabaritos-s1.pdf`.
  Imprima em A4 paisagem, tamanho real. Desative o ajuste à página.
- A folha 1 usa as massas nominais. Para peças já pesadas, gere o gabarito A4
  na balança de `projeto.html` no kit completo. P1 desliza sobre D01, que leva
  20 mm de sobra. Equilibre a montagem a seco, marque D03 e T09, retire baterias,
  placas e cabos, cole as buchas de madeira e só então fure. Corte a sobra de D01 depois de fixar D03.

## Mesas de montagem

| Mesa | Conteúdo | Suportes do estudo |
|---|---|---|
| 01 | Núcleo C1, estribo G2, garfo G3, suporte P1, berço T3 e bandeja T4 | Sim |
| 02 | Aranha L1 e mesa G1 | Sim |
| 03 | Nervuras W1 a W9, da menor à maior corda | Não |
| 04 | J1 a J3, ponte C2, berço G4, alavanca W10, quatro sapatas L3 e tampa L5 | Não |
| 05 | Berços Q3, Q4 e Q5 para montagem da asa | Não |

Veja códigos, quantidades, posições e dimensões em `mesas/layout.csv`.
Os STL são uma alternativa às mesas. Use a quantidade de `STL/mesa.csv`.
As peças Q são ferramentas. As quatro mesas de voo somam 28 peças
e 88,69 g sem suportes.

O cálculo usa PETG Ø1,75 mm com densidade de 1,27 g/cm³, bico de 0,4 mm, camada
de 0,20 mm, largura de 0,45 mm, Arachne, 3 perímetros e preenchimento retilíneo
de 100%. O limiar de suporte foi de 50°. Ajuste temperaturas e velocidade com
um perfil validado para o seu filamento. Confira a primeira camada, as pontes,
os dentes, os furos e o contorno das nervuras antes de imprimir.

As mesas 01 e 02 exigem suportes no perfil de referência. Para uma primeira
prova, fatie as peças delas separadamente. Se usar borda de adesão, saia ou
grampos, confira a área livre. A menor margem nominal na mesa 03 é 8 mm.

As pernas são quatro tubos de carbono Ø3 × 2 (L2), colados na aranha L1 e nas
sapatas L3. Prove o encaixe antes da cola.

No núcleo, o rebaixo comum de J06 deixa 1,5 mm de PETG sob as cabeças. Confira
o giro do pinhão e o espaço para a ferramenta. Prove em material separado a
rosca radial de J07, a retenção da coroa, os tubos e os pinos. Meça cada peça
sem os suportes e registre os valores em uma cópia de `bancada-s1.csv`.

## Hélice H1

A S1-H1 é projeto próprio e fica fora das mesas. Encomende em PA12, por SLS ou
MJF, a um serviço de impressão, com o sólido em milímetros. Nunca a imprima em
PETG. O dimensionamento vem de cálculo: nenhuma unidade girou em bancada.

## Antes de girar

Mantenha baterias, motor e hélice desconectados durante as provas
de montagem. O estudo ainda exige validação estrutural e elétrica em bancada
e contenção dimensionada antes de qualquer ensaio rotativo.
