# Sâmara · Monocóptero experimental

Um drone de **uma asa só**, que gira inteiro para voar, como a semente de bordo que dá nome ao projeto. Uma hélice pequena empurra a asa em círculos, o passo da asa muda a cada volta para dirigir o voo e uma junta de rotação contínua mantém a câmera parada embaixo de tudo isso.

**[▶ Voe no navegador](https://dyegomaas.github.io/samara-monocopter/)** · [Montagem 3D](https://dyegomaas.github.io/samara-monocopter/projeto.html) · [Manual de bancada](https://dyegomaas.github.io/samara-monocopter/manual.html) · [English](#in-english)

![Missão simulada do S1: decolagem, avanço com rajada, giro da câmera e pouso](docs/imagens/missao.gif)

> **Fase de projeto.** Tudo aqui foi simulado e nada voou. As massas são estimadas, as placas ainda não foram ensaiadas e não há firmware para o veículo. Leia [segurança](#segurança) antes de montar qualquer coisa.

## O que há aqui

- **Simulador de voo** em C++ compilado para WebAssembly, com piloto automático, vento, contato com o solo e gimbal. O mesmo motor roda no navegador e nos lotes de ensaio.
- **Projeto mecânico paramétrico** em Python e CadQuery, para impressão em PETG numa mesa de 220 × 220 mm.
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

![Montagem do S1 com asa parcialmente transparente, tripá, junta de guinada, câmera e pés de PETG](docs/imagens/s1-cad.png)

## Resultados simulados

O S1 foi calculado com dois motores. Os ganhos do controle foram congelados antes da validação, que sorteia 1.024 aeronaves imperfeitas por motor. O controlador só conhece os valores nominais.

| Cálculo do S1 | RS2205S | MT2204 |
|---|---:|---:|
| Massa total estimada | 607,23 g | 603,43 g |
| Saída do chão | 2,32 s | 2,30 s |
| Rotação da asa em voo estacionário | 504 rpm | 479 rpm |
| Pico de aceleração horizontal¹ | 1,44 m/s² | 1,38 m/s² |
| Pico de frenagem¹ | 1,60 m/s² | 1,54 m/s² |
| Distância de parada | 1,10 m | 1,08 m |
| Erro máximo de mira na manobra | 2,19° | 2,17° |
| Missões completas na validação | 1.018 de 1.024 | 1.022 de 1.024 |
| Missões dentro de todas as metas | 1.011 de 1.024 | 1.017 de 1.024 |

¹ Missão de 20 s com velocidade pedida de 1,5 m/s e rajada lateral de 1 m/s. O método e as janelas de medida estão no [guia do S1](hardware/s1/README.md#como-interpretar-os-números) e em [tests.h](lab/tests.h).

A diferença entre os motores é pequena demais para escolher um pela simulação. O MT custa menos e o RS acelera um pouco mais. Em **Ensaios**, o caso 417 reproduz um pouso em que o RS esgota o curso do trem e o MT completa a missão com as mesmas perturbações.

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
| Dados do S1 | [Campanha de 2.358 casos](hardware/s1/records/campaign.json), [414 variações de bancada](hardware/s1/records/bench.csv), [convergência](hardware/s1/records/time_steps.csv) e [validação pareada](hardware/s1/records/qualification.json). |
| Pesquisa inicial | [Monocópteros e controle](docs/voos.md) e [propulsão](docs/propulsao.md), com fontes. |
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

- Resistência da estrutura, balanceamento dinâmico e corrente real do conjunto motor e hélice.
- Estimativa de atitude com sensores brutos. O piloto simulado recebe estados derivados do próprio modelo.
- Resposta do servo de passo e do sensor de fase sob carga, a parte mais incerta do projeto.
- Placas montadas, rádio e firmware.

## Segurança

O S1 tem uma asa de 514 mm de raio girando a cerca de 500 rpm, uma hélice e baterias LiPo. Comece por conferir dimensões **sem hélice nem baterias conectadas** e use contenção em qualquer ensaio rotativo. Uma aprovação no simulador não garante a integridade da montagem. As placas têm restrições de alimentação por USB descritas no [manual](https://dyegomaas.github.io/samara-monocopter/manual.html#eletrica). Confira também as regras de voo do seu país.

## Licença e créditos

O material original está sob a [licença MIT](LICENSE). Dados de hélices, fontes tipográficas e marcas pertencem aos respectivos autores, conforme [TERCEIROS.md](TERCEIROS.md).

Projeto de [Dyego Maas](https://github.com/DyegoMaas), desenvolvido com agentes de IA, Claude Code e Codex.

## In English

**Sâmara is an experimental single-wing drone whose whole upper body spins to fly**, like a maple seed. A small propeller drives the wing around, cyclic pitch steers it, and a continuous-rotation joint keeps the camera still underneath.

This repository holds the browser flight simulator (C++ compiled to WebAssembly), the parametric CAD for 3D printing, the KiCad schematics and boards, and the simulation campaigns behind the design. [Fly it in your browser](https://dyegomaas.github.io/samara-monocopter/). The interface and documentation are in Portuguese, the code is in English.

It is a design study: nothing has flown, masses are estimates and there is no vehicle firmware yet. Original work is MIT licensed. See [TERCEIROS.md](TERCEIROS.md) for third-party data.
