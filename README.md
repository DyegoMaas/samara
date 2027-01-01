# Sâmara · Monocóptero experimental

Um drone de **uma asa só**, que gira inteiro para voar, como a semente de bordo que dá nome ao projeto. Uma hélice pequena, projetada aqui, empurra a asa em círculos, o passo da asa muda a cada volta para dirigir o voo e uma junta de rotação contínua mantém a câmera parada embaixo de tudo isso.

**[▶ Voe no navegador](https://dyegomaas.github.io/samara-monocopter/)** · [Montagem 3D](https://dyegomaas.github.io/samara-monocopter/projeto.html) · [Manual de bancada](https://dyegomaas.github.io/samara-monocopter/manual.html) · [English](#in-english)

![Missão simulada do S1: decolagem, avanço com rajada, giro da câmera e pouso](docs/imagens/missao.gif)

> **Fase de projeto.** Tudo aqui foi simulado e nada voou. As massas são estimadas, as placas ainda não foram ensaiadas e não há firmware para o veículo. Leia [segurança](#segurança) antes de montar qualquer coisa.

## O que há aqui

- **Simulador de voo** em C++ compilado para WebAssembly, com piloto automático, vento, contato com o solo e gimbal. O mesmo motor roda no navegador e nos lotes de ensaio.
- **Projeto mecânico paramétrico** em Python e CadQuery, para impressão em PETG numa mesa de 220 × 220 mm, com tubos de carbono e uma hélice própria, a [S1-H1](docs/propulsao.md#hélice-s1-h1).
- **Eletrônica** com dois esquemas e sete placas em KiCad, testes de alimentação em ngspice e lista de compras.
- **Páginas offline** sem framework e sem dependências de rede. Cada uma é um único arquivo HTML.

As fontes se alimentam em cadeia: o CAD calcula massas e inércias, que entram no simulador, que valida o controle com a geometria que será impressa.

```mermaid
flowchart LR
  CAD["CAD em Python<br/>hardware/s1"] -->|massas, inércias, malhas| Motor["Motor de voo em C++<br/>lab"]
  CAD --> Mesas["Mesas de impressão<br/>e gabaritos"]
  KiCad["Esquemas e placas<br/>KiCad"] --> Manual["Manual"]
  Motor -->|nativo| Lotes["Campanhas de ensaio"]
  Motor -->|WebAssembly| Sim["Simulador"]
  CAD --> Vista["Montagem 3D"]
  Lotes --> Sim
```

![Montagem do S1 com asa parcialmente transparente, hélice S1-H1, junta de guinada, câmera e trem de carbono](docs/imagens/s1-cad.png)

## Resultados simulados

O S1 foi calculado com dois motores. Os ganhos do controle foram congelados antes da validação, que sorteia 1.024 aeronaves imperfeitas por motor. O controlador só conhece os valores nominais.

| Cálculo do S1 | RS2205S | MT2204 |
|---|---:|---:|
| Massa total estimada | 435,77 g | 432,42 g |
| Saída do chão | 1,94 s | 1,90 s |
| Rotação da asa em voo estacionário² | 448 rpm | 442 rpm |
| Consumo da bateria principal em voo estacionário² | 38,1 W | 38,6 W |
| Pico de aceleração horizontal¹ | 2,11 m/s² | 2,17 m/s² |
| Pico de frenagem¹ | 2,20 m/s² | 2,26 m/s² |
| Distância de parada | 0,74 m | 0,74 m |
| Erro máximo de mira na manobra | 1,48° | 1,47° |
| Missões completas na validação | 1.024 de 1.024 | 1.024 de 1.024 |
| Missões dentro de todas as metas | 1.024 de 1.024 | 1.024 de 1.024 |

¹ Missão de 20 s com velocidade pedida de 1,5 m/s e rajada lateral de 1 m/s. O método e as janelas de medida estão no [guia do S1](hardware/s1/README.md#como-interpretar-os-números) e em [tests.h](lab/tests.h).<br>
² Ensaio de 60 s parado no ar. O consumo não conta a bateria do módulo da câmera, que usa mais 3,7 W.

A diferença entre os motores é pequena demais para escolher um pela simulação. O MT custa menos.

### O que mudou

Esta versão tem hélice própria e uma estrutura com metade da massa, pela estimativa do projeto. Os valores são do RS2205S, nas mesmas missões simuladas.

| | S1 anterior | S1 atual |
|---|---:|---:|
| Estrutura³ | 338,8 g | 165,6 g (−51%) |
| Massa total | 607,2 g | 435,8 g (−28%) |
| Consumo da bateria principal em voo estacionário | 71,9 W | 38,1 W (−47%) |
| Tempo projetado até a reserva | 4,8 min | 9,1 min |
| Distância de parada | 1,10 m | 0,74 m |
| Missões dentro de todas as metas | 1.011 de 1.024 | 1.024 de 1.024 |

³ Estrutura é tudo o que sustenta, prende ou articula: peças impressas, tubos, filme, rolamentos, eixos, engrenagens, colares, fixadores e cola. Ficam fora motores, hélice, servos, eletrônica, baterias e fiação.

- **Tubos de carbono** de parede fina na longarina, no braço, nas lanças, no eixo e no trem de pouso, com nervuras e peças impressas mais leves.
- **Asa com 9° para cima e braço do motor com 4° para baixo**, fixos no núcleo. No pairado, a sustentação e as cargas da rotação se equilibram com o eixo quase vertical, sem o controle gastar curso para compensar uma inclinação permanente.
- **Hélice S1-H1**, sem dados nem geometria de fabricantes.
- **Ganhos do controle refeitos** para a nova massa.

A redução do consumo vem sobretudo da massa menor. Pelo mesmo cálculo, a S1-H1 e uma hélice comercial de tamanho equivalente diferem em cerca de 4% de potência, dentro do erro do modelo. Dos 173,2 g cortados da estrutura, cerca de 38 g vêm de itens pequenos com massa estimada, como parafusos, rolamentos, colares e cola. Só a pesagem das peças reais confirma o total.

## Como abrir

Abra o [simulador publicado](https://dyegomaas.github.io/samara-monocopter/) ou clone o repositório e abra `index.html`. Não é preciso servidor nem instalação.

```bash
git clone --depth 1 https://github.com/DyegoMaas/samara-monocopter.git
```

O `--depth 1` evita baixar o histórico, que guarda versões antigas de arquivos grandes. Toque em **Decolar** ou pressione **I**, voe com **WASD**, mire com as setas e pouse com **L**. O [guia de pilotagem](docs/pilotagem.md) cobre celular, câmeras e ensaios.

## Mapa do projeto

| Interesse | Onde começar |
|---|---|
| Física e controle | [Dinâmica](lab/plant.h), [contato do trem](lab/gear.h), [controle](lab/pilot.h) e [cenários](lab/tests.h). |
| Montagem e circuitos | [Guia de reprodução do S1](hardware/s1/README.md), [impressão](hardware/s1/IMPRESSAO.md), [gabaritos 1∶1](hardware/s1/gabaritos-s1.pdf), [elétrica](hardware/s1/ELETRICA.md), [arquivos KiCad](hardware/s1/eletrica/) e [lista de compras](hardware/s1/records/bom.csv). |
| Dados do S1 | [Campanha de 2.358 casos](hardware/s1/records/campaign.json), [430 variações de bancada](hardware/s1/records/bench.csv), [convergência](hardware/s1/records/time_steps.csv) e [validação pareada](hardware/s1/records/qualification.json). |
| Hélice e pesquisa inicial | [Projeto da S1-H1 e dados de propulsão](docs/propulsao.md), [monocópteros e controle](docs/voos.md), com fontes. |
| Projeto anterior | [Sâmara 02](docs/samara-02.md), de 150 a 209 g, com 37.233 ensaios. Continua disponível no simulador. |
| Rodadas antigas | [Histórico dos experimentos](https://github.com/DyegoMaas/samara-monocopter/tree/main/history), só no repositório. O kit para baixar não inclui essa pasta. |

A inspiração é o [Gyroptère de Papin e Rouilly](https://fr.wikipedia.org/wiki/Gyropt%C3%A8re), monocóptero francês testado sem sucesso em 1915 e também inspirado na queda das sâmaras.

## Reconstrução

Para refazer as páginas com os dados já calculados, basta Python 3.

```bash
python3 hardware/s1/viewer.py
python3 hardware/s1/handbook.py
python3 lab/site.py
```

Os dois primeiros comandos montam `projeto.html` e `manual.html`. O último monta `index.html` e `anterior.html`. Edite as fontes, pois a montagem substitui as páginas geradas. Para conferir o WebAssembly contra os casos de referência, rode `node check.cjs` em `lab/`.

Refazer CAD, placas e campanhas exige mais ferramentas. O roteiro está no [guia do S1](hardware/s1/README.md#reprodução-a-partir-da-raiz) e, para a campanha antiga, na [página do Sâmara 02](docs/samara-02.md#reprodução-da-campanha-do-sâmara-02).

## O que falta demonstrar

- Hélice S1-H1: empuxo, potência, resistência à fadiga e à rotação. As curvas são previsões de cálculo.
- Resistência da estrutura, sobretudo dos tubos de parede fina furados, balanceamento dinâmico e corrente real do conjunto motor e hélice.
- Estimativa de atitude com sensores brutos. O piloto simulado recebe estados derivados do próprio modelo.
- Resposta do servo de passo e do sensor de fase sob carga, a parte mais incerta do projeto.
- Placas montadas, rádio e firmware.

## Segurança

O S1 tem uma asa de 514 mm de raio girando a cerca de 450 rpm, uma hélice experimental e baterias LiPo. Comece por conferir dimensões **sem hélice nem baterias conectadas** e use contenção em qualquer ensaio rotativo. A S1-H1 nunca girou: ensaie a hélice sozinha, atrás de contenção, antes de montá-la na aeronave. Uma aprovação no simulador não garante a integridade da montagem. As placas têm restrições de alimentação por USB descritas no [manual](https://dyegomaas.github.io/samara-monocopter/manual.html#eletrica). Confira também as regras de voo do seu país.

## Licença e créditos

O material original está sob a [licença MIT](LICENSE). Medições de hélices do Sâmara 02, fontes tipográficas e marcas pertencem aos respectivos autores, conforme [TERCEIROS.md](TERCEIROS.md).

Projeto de [Dyego Maas](https://github.com/DyegoMaas), desenvolvido com agentes de IA, Claude Code e Codex.

## In English

**Sâmara is an experimental single-wing drone whose whole upper body spins to fly**, like a maple seed. A small propeller, designed in this repository, drives the wing around, cyclic pitch steers it, and a continuous-rotation joint keeps the camera still underneath.

This repository holds the browser flight simulator (C++ compiled to WebAssembly), the parametric CAD for 3D printing, the KiCad schematics and boards, and the simulation campaigns behind the design. [Fly it in your browser](https://dyegomaas.github.io/samara-monocopter/). The interface and documentation are in Portuguese, the code is in English.

It is a design study: nothing has flown, masses are estimates and there is no vehicle firmware yet. Original work is MIT licensed. See [TERCEIROS.md](TERCEIROS.md) for third-party data.
