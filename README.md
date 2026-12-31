# Sâmara · Monocóptero experimental

O **Sâmara S1** é um projeto de bancada de um monocóptero de passo cíclico. Uma tripá comercial empurra o braço de tração. A asa de 514 mm de raio gera sustentação. Abaixo dela, uma junta de rotação contínua liga a câmera ao corpo superior. Quatro hastes apoiam o conjunto no solo.

[Simulador](index.html) · [Montagem 3D](projeto.html) · [Manual e compras](manual.html) · [Fontes de fabricação](hardware/s1/)

![Montagem do S1 com asa parcialmente transparente, tripá, junta de guinada, câmera e pés de PETG](docs/imagens/s1-cad.png)

**Fase experimental.** A simulação usa massas estimadas, dados de catálogo e fatiamento de PETG. Não houve voo real. Comece por conferir dimensões sem hélice nem baterias conectadas. Falta validar a estrutura, a corrente, o balanceamento dinâmico e os atuadores. O código de voo executa no simulador. Ainda não há firmware para o veículo.

## Como abrir

Abra [index.html](index.html) no navegador após clonar o repositório ou extrair o ZIP. O simulador inclui os dados, o renderizador e o motor WebAssembly. Funciona sem servidor e não carrega bibliotecas pela rede. Os links de fontes levam aos sites dos autores. A versão anterior fica em `anterior.html`.

O simulador abre em **Voo livre · solo**, com a asa e a hélice paradas. Toque em **Decolar** ou pressione **I** e solte. O piloto procura manter o centro de massa a 1 m depois da partida. Pressione **L** ou toque em **Pousar** para descer e desacelerar a asa. Quando aparecer **No solo**, decole de novo. A posição, a orientação da câmera, o tempo e a energia consumida continuam do último pouso.

Para assistir sem pilotar, escolha **Dois pousos** e inicie. A linha do tempo permite rever o contato e a saída do solo. **Voo livre · no ar** inicia em equilíbrio a 1 m. A [manobra com rajada](docs/imagens/manobra.png) e os demais ensaios da campanha original mantêm suas condições de partida.

Para comparar a impressão real com o modelo, abra a [balança da montagem 3D](projeto.html#calibrate). Selecione primeiro o motor e informe os pesos que mediu. **Simular missão** repete o percurso com a nova distribuição de massa. **Pilotar** abre no chão. A vista 3D acompanha a travessa e a bateria. **Restaurar** no painel de ajustes recupera as estimativas de fábrica.

![Missão do S1 durante o giro da câmera](docs/imagens/s1.png)

## Qual montagem testar

A simulação não separa os dois motores com clareza. Ambos completam a missão nominal. Com os ganhos fixos, o RS2205S concluiu 1.018 das 1.024 missões de validação e o MT2204 concluiu 1.022. O MT custa menos e o RS acelera um pouco mais. O simulador abre no RS. Em **Ensaios**, o caso 417 reproduz um pouso em que o RS esgota o curso do trem e o MT completa a missão com as mesmas perturbações.

| Cálculo do S1 | RS2205S | MT2204 |
|---|---:|---:|
| Massa total estimada | 607,23 g | 603,43 g |
| Saída do chão | 2,32 s | 2,30 s |
| Rotação da asa em voo estacionário | 504 rpm | 479 rpm |
| Pico de aceleração horizontal¹ | 1,44 m/s² | 1,38 m/s² |
| Pico de frenagem¹ | 1,60 m/s² | 1,54 m/s² |
| Distância de parada | 1,10 m | 1,08 m |
| Erro máximo de mira na manobra | 2,19° | 2,17° |
| Validação independente dentro das metas | 1.011 de 1.024 | 1.017 de 1.024 |

¹ Missão de 20 s com velocidade pedida de 1,5 m/s e rajada lateral de 1 m/s. O método e as janelas de medida estão no [manual](manual.html#ensaios) e em [tests.h](lab/tests.h). Os números descrevem condições simuladas. A aprovação requer cumprir todas as metas, além de completar a missão.

A montagem usa PETG, bico de 0,4 mm e mesa de 220 × 220 mm. As [quatro mesas de voo](hardware/s1/IMPRESSAO.md) têm 36 peças, que somam 171,13 g sem suportes. Os cupons vêm primeiro. A hélice é uma APC 5 × 4E-3 comercial. O desenho de H1 serve para conferir folgas e não é distribuído para impressão.

A [lista elétrica](manual.html#lista) agrupa as 85 referências dos esquemas e permite separar os itens de cada placa. O [CSV consolidado](hardware/s1/records/bom.csv) inclui códigos para cotação. A estimativa de custo no manual cobre apenas os itens com preço em reais.

## Mapa do projeto

| Interesse | Onde começar |
|---|---|
| Origem do projeto | [Imagem do Gyroptère Papin-Rouilly](docs/imagens/papin-rouilly.png) e [queda observada na primeira versão](docs/imagens/queda.png). A publicação que inspirou o projeto serve como referência visual. |
| Pesquisa inicial | [Monocópteros e controle](docs/voos.md) e [propulsão](docs/propulsao.md). São notas anteriores à escolha do projeto atual. |
| Física e interface | [Fontes do laboratório](lab/), [dinâmica](lab/plant.h), [contato do trem](lab/gear.h), [controle](lab/pilot.h) e [cenários](lab/tests.h). |
| Montagem e circuitos | [Guia de reprodução S1](hardware/s1/README.md), [gabaritos 1∶1](hardware/s1/gabaritos-s1.pdf), [elétrica](hardware/s1/ELETRICA.md), [arquivos KiCad](hardware/s1/eletrica/) e [massas](hardware/s1/records/mass.csv). |
| Dados S1 | [Campanha de 2.358 casos](hardware/s1/records/campaign.json), [414 variações de bancada](hardware/s1/records/bench.csv), [convergência](hardware/s1/records/time_steps.csv), [validação pareada](hardware/s1/records/qualification.json) e [roteiro de pesagem](hardware/s1/bancada-s1.csv). |
| Solo do Sâmara 02 | [35 simulações](lab/ground.csv) e [roteiro de reprodução](lab/ground.py). |
| Dados do Sâmara 02 | [28 tabelas da campanha](lab/runs/), [resumo](lab/report.json) e [medições das hélices](lab/refs/). |
| Histórico | A pasta `history/` do repositório preserva fontes e tabelas das rodadas anteriores. O ZIP oferecido pelo simulador inclui apenas o laboratório atual e a documentação. |
| Desenvolvimento | [Guia para agentes](AGENTS.md) e [como reconstruir a interface](#reconstrução-da-interface). |

No S1, a elevação comandada vai de −60° a +40°. A junta de elevação aceita até ±82° para compensar a inclinação. A de rolagem aceita ±18°. O comando de guinada é contínuo. O ensaio “Comandos combinados” usa os sinais em `lab/controls.json`. No Sâmara 02, os batentes de elevação são −130° e +110° em relação ao suporte. A rolagem é limitada a ±65°. O botão de download funciona na versão servida com o ZIP. A cópia local já inclui os mesmos dados. Os arquivos em `lab/runs/` usam ponto como separador decimal e vírgula entre colunas. A exportação do navegador usa vírgula decimal e ponto e vírgula entre colunas.

## Como pilotar no celular

Arraste o [disco de voo](docs/imagens/s1-celular.png) para deslocar o drone e o disco de câmera para girar ou inclinar a câmera. Use os dois ao mesmo tempo. O primeiro décimo do curso é neutro. A partir daí, a velocidade pedida aumenta até o limite configurado. Segure **Subir** ou **Descer** para mudar de altura. Ao soltar os controles, a assistência de voo freia o drone e o gimbal mantém a mira.

No seletor de direção, **Câmera** faz o avanço acompanhar o rumo da mira. **Norte** mantém o avanço voltado para o norte. Toque no ícone de ampliar no canto da câmera para pilotar pela imagem. Na horizontal, os dois discos ficam nos cantos inferiores.

**3ª pessoa** acompanha o centro de massa por trás, com o horizonte nivelado. O azimute segue a mira comandada ou o norte, conforme a referência escolhida. **A bordo** usa a posição e a orientação da lente física, inclusive o atraso do gimbal. Em alguns ângulos, as hastes entram na imagem. **V** alterna entre essas vistas sem mudar a simulação.

Com teclado, use **WASD** para voar, **I/K** para subir e descer e as **setas** para mirar. **L** interrompe a partida, inicia o pouso ou comanda a arremetida durante a aproximação. **Espaço** inicia ou pausa e **R** reinicia. O controle **Rastro** mostra o percurso e o sentido do giro da ponta.

Na descida manual com **K** ou **Descer**, o piloto assistido começa a frear o avanço quando a folga do trem cai abaixo de 35 cm. Enquanto a velocidade horizontal estimada passa de 0,35 m/s, o piloto pede velocidade vertical zero. Ao soltar o comando de descida, você retoma o controle horizontal. Com **L**, a frenagem começa assim que você pede o pouso.

Durante um ensaio, tocar em um disco assume o voo manual. O controle da câmera também reativa a estabilização da guinada. Pausar, mudar a orientação da tela ou sair do simulador solta os comandos ativos.

## O que testar primeiro

1. Selecione “Missão · ida e pouso” no S1 ou “Manobra completa” no Sâmara 02. Observe a lente girar enquanto o piloto segue para norte, enfrenta vento e freia. Selecione o gráfico de erro da câmera.
2. Rode “Guinada livre em manobra”. O motor de guinada fica sem torque de 1 a 4 s. A junta ainda tem atrito e transmite reação. Elevação, rolagem e controle de voo continuam ativos. O tempo de recuperação exige mira e horizonte dentro de 1° por 0,5 s consecutivo.
3. Em “Arrancada e freada”, compare os perfis na aba Ensaios com a mesma velocidade. Em “Inversão de rumo”, o comando muda diretamente para o sentido contrário aos 4 s. O tempo até cruzar zero difere do tempo até permanecer parado.
4. No voo livre, use WASD, I/K e as setas. Na referência Câmera, W segue o azimute comandado com a guinada ativa e o azimute real com a guinada livre. No modo Norte, W segue +Y e D segue +X. O botão Campo mostra o percurso visto de cima. Ao assumir um ensaio, o piloto cancela as forças programadas e preserva o movimento que a aeronave já adquiriu.
5. Consulte as células de velocidade e de geometria. Em “Onde o controle falhou”, reproduza a falta de torque no passo, a falta de velocidade na junta e o maior desvio lateral em um caso extremo.

## Arquivo do Sâmara 02

Os resultados a seguir descrevem a geometria anterior com aro, em 150 g e 209 g. Seus perfis continuam disponíveis no seletor de aeronave. Para refazer a campanha do S1, use o [guia de bancada](hardware/s1/README.md).

![Sâmara 02 durante a decolagem com o aro](docs/imagens/decolagem.png)

## Decolagem e pouso no solo

O contrapeso das baterias compensa o primeiro momento da asa e do motor. Para manter o conjunto de pé, um colar de giro livre apoia quatro hastes e um aro abaixo do gimbal. Reservei 4 g dos 26 g do núcleo para o trem. Metade fica no aro e metade nas hastes e no colar. O modelo recalcula o centro de massa, a inércia transversal e o arrasto. O colar tem rotação axial idealizada, sem um terceiro corpo com dinâmica independente.

Em **Ajustar projeto → Trem e partida**, varie o diâmetro de 12 a 22 cm e a rampa da hélice de 0,8 a 3 s. O comando cresce conforme `3u² − 2u³`, com `u` igual à fração do tempo de rampa já decorrida, até 122% da rotação de equilíbrio da hélice. O teto elétrico limita a resposta. A rotação da asa resulta do torque, do arrasto e da inércia. A transição para o controle de altura exige ascensão e 1 mm de folga do aro. O contato permanece ativo durante todo o voo.

O aro fica 65 mm abaixo do centro do módulo e tem 16 pontos de contato, rigidez total de 420 N/m, amortecimento de 10 N·s/m e atrito de 0,48. Em 209 g, o apoio cede 4,9 mm em repouso. A folga do aro é zero e o centro de massa fica a 8,2 cm do chão. No pouso assistido, o piloto freia o deslocamento e reduz a velocidade vertical perto do chão. Ao tocar, corta o motor e usa o atrito disponível para frear o rotor. O contador registra o pouso só depois da desaceleração.

| Massa | Primeira saída do solo | Desvio horizontal máximo | Maior velocidade de descida no toque | Compressão máxima |
|---|---:|---:|---:|---:|
| 209 g | 2,168 s | 3,83 cm | 0,155 m/s | 11,19 mm |
| 150 g | 2,291 s | 4,00 cm | 0,164 m/s | 8,78 mm |

As duas linhas usam o perfil Normal, aro de 17 cm e rampa de 1,8 s. Em 26 s, há partidas nos instantes 0 e 13 s, comandos de pouso aos 6 e 19 s e giro de câmera em cada voo. Na aba **Ensaios**, toque em uma das nove combinações por massa para reproduzi-la. Em ambas as massas, o aro de 12 cm com rampa de 0,8 s permitiu que a estrutura tocasse o piso durante a partida. Sem módulo, com 100 g, o ajuste de 17 cm e 1,8 s perdeu estabilidade. O aro de 22 cm com rampa de 3 s completou os dois ciclos nessa massa.

Os 35 casos adicionais cobrem três massas, três diâmetros e três rampas, mais oito variações de passo do integrador e desalinhamento. Compartilham a mesma semente. A geometria sem trem continua nos 37.233 registros originais, inclusive nos dois ensaios com guia a 18 cm. O piso simulado é plano e rígido. Faltam ensaios físicos de massa, rigidez, freio e atrito. O modelo não contempla água, flutuação, irregularidades do piso nem efeito solo aerodinâmico.

Ao sair de uma reprodução da tabela pelo seletor de voo, o diâmetro e a rampa voltam ao padrão da massa escolhida. Alterações aplicadas em **Ajustar projeto** continuam ativas ao trocar de voo.

## Candidato selecionado

| Parte | Hipótese de projeto |
|---|---|
| Massa | 100 g superiores e 109 g inferiores. A versão leve usa 50 g inferiores. O módulo inclui estrutura, alimentação, sensores e atuadores. |
| Asa | Raio 395 mm, raiz a 50 mm, comprimento 345 mm, corda média 82 mm, área 282,9 cm². Raiz de 57,4 mm e ponta de 106,6 mm. |
| Incidência | 11,3° a 70% da extensão útil, torção de 3° da raiz para a ponta, passo coletivo e cíclico somados limitados a ±8°. |
| Equilíbrio | 13,18 g de asa, 26 g de núcleo e servo, 12 g de motor e hélice, 48,82 g de baterias e contrapesos. Centros em −116,2 e ±90 mm no plano superior. Margem dimensional por confirmar. |
| Propulsão | Um motor tangencial a 0,53 do raio. Curva da GWS DD 3×3 de diâmetro efetivo 3,2 pol. Teto elétrico de 52 W e eficiência de 78%. |
| Atuador da asa | Hipóteses de 90 mN·m de bloqueio, 600°/s sem carga, resposta de 9 ms, movimento de toda a asa e braço de pressão de 4% da corda. Torque disponível cai com a velocidade. |
| Junta | Centros separados por 50 mm, guinada contínua, atrito de 3 µN·m·s, raio de giração de 17 mm, torque de 38 mN·m em bloqueio e 1.900 rpm em vazio. |
| Gimbal | Guinada, rolagem e elevação nessa ordem. Lente balanceada com inércia esférica, limites de 2,5 mN·m nos dois eixos internos. Comando vertical de −78° a +55°. |
| Piloto | Passo do integrador de 1 ms, controle a 500 Hz, posição a 50 Hz. Altura de referência inicial de 1 m no centro de massa. |

O melhor compromisso nesta simulação foi uma asa de passo ativo com uma hélice tangencial. O modo de passo fixo, com modulação apenas do motor, falhou em altura nas 256 manobras perturbadas por massa. Dois motores com o mesmo comando e o mesmo teto por aeronave acrescentaram 12 g. Não houve benefício de estabilidade sobre os 256 casos já aprovados com um motor na massa de referência. Esses testes não esgotam projetos de asa fixa ou comandos diferenciais de dois motores.

## Resultados em 209 g

| Controle e condição | Entrada (m/s) | Aceleração (m/s²) | Freada (m/s²) | Parada (s) | Deslocamento (m) | Desvio vertical máximo (cm) |
|---|---:|---:|---:|---:|---:|---:|
| Normal, pedido de 2,5 m/s | 2,50 | 4,38 | 4,00 | 0,95 | 1,14 | 1,75 |
| Rápido, pedido de 3,5 m/s | 3,46 | 5,90 | 5,21 | 0,99 | 1,76 | 7,24 |
| Limite, pedido de 3,5 m/s | 3,41 | 7,14 | 6,69 | 1,06 | 1,65 | 10,77 |

A tabela usa ar calmo e comando de três segundos para norte. Nos testes de 1 a 7 m/s em quatro rumos e duas fases iniciais, a maior meta aprovada nos oito casos do modo Rápido foi 5,75 m/s. A máxima aceleração de 7,30 m/s² e a máxima freada de 7,80 m/s² ocorreram em voos distintos no modo Limite, considerando só as metas aprovadas nas oito condições. São extremos da busca discreta. Nenhum deles é um limite físico demonstrado da aeronave.

Com câmera e rajada simultâneas, o perfil Rápido completou os 512 casos perturbados dentro das tolerâncias em 209 g. O Limite completou os 512, mas só 417 passaram. Em 150 g, foram 510 e 482 aprovações. A primeira opção para explorar é Normal. A segunda é Rápido a 209 g.

A faixa de 140 a 240 g cobre os pontos de massa a cada 5 g com 64 de 64 aprovações na manobra a 2,5 m/s. Significa de 40 a 140 g no módulo inferior, incluindo a própria câmera. A faixa tem menos evidência que os dois pontos de referência. A carga útil adicional depende de quanto pesa o módulo pronto.

## Como ler a campanha

A campanha final contém 37.233 registros, incluindo configurações inviáveis, repetições, controles negativos e conferência de integração. Os ensaios de ajuste anteriores ficaram fora dessas contagens.

- `eval_validation.csv` contém 2.048 combinações de parâmetros repetidas em duas massas e três missões, total de 12.288 casos. Todos passaram. A velocidade de referência na translação é 2,5 m/s. O cenário de pairado não comanda avanço.
- `eval_rapid.csv` contém 512 combinações da mesma sequência por par de massa e perfil, em manobra completa a 3,5 m/s.
- `eval_wing.csv`, `eval_geometry.csv` e `eval_payload.csv` exploram dimensões, outros parâmetros isolados e 64 variações por massa. Cada célula de asa usa três missões nominais. A massa da asa e o balanceamento mudam com a geometria.
- `eval_power.csv`, `eval_propulsion.csv`, `eval_dual.csv` e `eval_corners.csv` permitem separar potência, tipo de controle, hélice e tolerâncias. Nos 512 cantos de nove parâmetros a 209 g, o maior consumo de equilíbrio foi 42,96 W. Restaram 17,4% no teto de 52 W. Aumentar potência além de aproximadamente 36 W não melhorou a arrancada nominal a 3,5 m/s com o mesmo conjunto. Em 65 W a massa do motor aumenta 5 g no modelo.
- `eval_speed.csv`, `eval_profiles.csv` e `eval_reversal.csv` medem aceleração, parada e reversão. `eval_camera.csv`, `eval_long_camera.csv`, `eval_relock.csv` e `eval_chase.csv` separam ordem dos eixos, recuperação e seguimento da mira. O limite de curva aplica v ≤ 2,7 / |ω| com ω em rad/s, respeitando também o comando e a inclinação disponíveis.
- Fora da contagem dos CSV, `controls.cjs` repete uma sequência manual de 11,9 s em duas orientações de controle, nos três perfis e nas duas massas, com dois batentes. O curso inferior de 110° interrompeu três casos. Com 130°, todas as 12 combinações terminaram. A câmera chegou a usar 117,1° de curso para baixo. O suporte aberto é uma hipótese que requer teste mecânico.
- Como verificação adicional, `lab/clearance.json` registra 768 manobras com referência na câmera. Para cada massa, `controls.cjs` usa as primeiras 128 configurações do perfil Rápido em `eval_rapid.csv` com cada batente e as 128 equivalentes do perfil Normal em `eval_validation.csv` com o suporte aberto. O campo `source` indica o ID do ensaio de origem. Os comandos de giro e elevação são fixos a 90°/s e 45°/s. A aprovação de mira exige voo completo e erros de até 2° de pico e 0,5° RMS. Esses casos ficam fora da contagem dos CSV.
- `delay.json` repete os 128 comandos combinados de 209 g no Rápido, com curso de 130° e atraso fixado em 2 ms. Todos terminaram com velocidade horizontal até 0,10 m/s e dentro das tolerâncias de mira.
- `eval_view.csv` acrescenta a varredura entre +55° e −78° com reversão da guinada. Foram seis velocidades em duas massas, uma condição nominal e 128 perturbações por ponto. Até 120°/s, todas passaram. A 180°/s, apenas 49 de 128 cumpriram os critérios em 209 g. A 360°/s, os 128 violaram a tolerância de mira nas duas massas. Todos completaram o voo.
- `eval_minutes.csv` e `eval_endurance.csv` medem perturbações repetidas. Nos cinco minutos nominais em 209 g, o maior afastamento horizontal foi 6,64 cm e o desvio máximo de altura foi 3,17 cm. O erro RMS da linha de visada foi 0,111°. O posicionamento de alta precisão é uma hipótese importante.
- `eval_build.csv` acrescenta tolerâncias dimensionais e de massa medidas pelo controlador. `eval_depart.csv` compara a guia ideal inclinada com partida fixa ou em rampa e a guia nivelada. `eval_depart_valid.csv` usa 1.024 novos casos com rampa e guia inclinada. Todos se soltaram e estabilizaram. A guia é uma condição de contorno idealizada.
- `eval_checks.csv` compara passos de 0,25 a 1 ms e 12 a 64 faixas. `audit.log`, `reference.log` e `parity.log` registram balanço mecânico, caso publicado e reprodução no mesmo binário WebAssembly da interface.

A aprovação exige fim normal, margem elétrica no equilíbrio ≥ 15%, inclinação do eixo da junta ≤ 45°, erro de mira ≤ 0,5° RMS e ≤ 2° de pico e velocidade no último segundo ≤ 0,10 m/s. No pairado perturbado, posição horizontal até 25 cm de pico, 5 cm ao final e altura até 10 cm. No avanço, média nos últimos 0,5 s de comando e velocidade ao soltar dentro de 10% do pedido, desvio lateral até 25 cm, altura até 15 cm e parada até 1,6 s. A partida na guia e as curvas têm critérios próprios descritos na interface. As contagens são resultados numéricos nas condições amostradas. As sequências não são amostras independentes de uma população real.

Os sinais de velocidade usam média móvel de 100 ms. Os picos de aceleração são diferenças sobre 250 ms. A parada mede o tempo até o início de uma janela de 0,5 s com norma da velocidade média abaixo de 0,15 m/s. A distância é o módulo do deslocamento tridimensional desde a soltura até esse instante. Na inversão, mede-se a primeira passagem por zero na direção pedida. Erros de posição e mira ignoram os primeiros 0,2 s. A potência de propulsão é elétrica. A potência total inclui estimativas de consumo do passo, eletrônica e câmera.

## Reconstrução da interface

Para atualizar a interface com o motor e os dados já disponíveis, execute na raiz do projeto.

```bash
python3 hardware/s1/viewer.py
python3 hardware/s1/handbook.py
python3 lab/site.py
```

Os dois primeiros comandos montam `projeto.html` e `manual.html`. O último atualiza `index.html` e `anterior.html` na raiz e grava uma cópia do simulador em `lab/index.html`. Edite as fontes em `lab/`, pois a montagem substitui as páginas geradas. Para montar a distribuição com os pacotes, siga antes o [roteiro completo de fabricação](hardware/s1/README.md#reprodução-a-partir-da-raiz), que gera os STEP e as mesas. Depois `python3 lab/package.py` grava as páginas e os ZIP em `hardware/s1/build/site/`. A opção `--output` muda o destino.

## Reprodução da campanha do Sâmara 02

A pasta `lab/` contém os dados e as fontes para reconstruir a simulação. Versões usadas em Linux foram Python 3.12, NumPy 2.6.0, SciPy 1.18.1, Zig 0.14.1, Node.js 22 e g++ 15.2. O visor usa JavaScript puro. Abra o HTML diretamente ou rode os comandos abaixo a partir da pasta que contém este arquivo. A instalação de dependências é necessária só para recalcular ou recompilar. A reprodução substitui os CSV da sua cópia.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r lab/requirements.txt
cd lab
export OPENBLAS_NUM_THREADS=1
python3 fields.py
g++ -O3 -ffp-contract=off -fopenmp -Wall -std=c++17 batch.cpp -o batch
python3 ground.py
../.venv/bin/python protocol.py
../.venv/bin/python longtest.py
../.venv/bin/python dashboard.py
bash wasm.sh
node check.cjs
node controls.cjs
node delay.cjs
python3 site.py
```

O último comando atualiza as páginas na raiz e em `lab/`. As duas verificações abaixo usam a mesma pasta `lab/` e conferem a mecânica e o ponto publicado.

```bash
g++ -O3 -ffp-contract=off -Wall -std=c++17 audit.cpp -o audit
./audit
g++ -O3 -ffp-contract=off -Wall -std=c++17 reference.cpp -o reference
./reference
```

O comando abaixo calcula uma manobra completa a 209 g.

```bash
printf '%s\n' 'load=0.109 scenario=9 angle=90 goal=2.5 watts=52' | ./batch
```

Para repetir apenas os dois pousos, use o cenário 20. O lote recebe o **raio** do aro em metros e a rampa em segundos. Na interface, o ajuste usa o diâmetro em milímetros.

```bash
printf '%s\n' 'load=0.109 scenario=20 skid=0.085 ramp=1.8' | ./batch
```

Os valores padrão vêm de `fields.json`. As variantes Rápido e Limite acrescentam os parâmetros em `presets.json`. O identificador `id` é local a cada CSV. As entradas são os campos de `Params` e `Trial`. As saídas são os de `Metrics`. As tabelas de geometria usam metros e quilogramas. `weight` é a massa total em gramas. Abaixo estão as principais saídas.

| Campo | Interpretação |
|---|---|
| end | 0 para execução completa, 1 para colisão da estrutura com o solo, 2 para atitude, 3 para estado fora do domínio, 4 para batente, 5 para rotação insuficiente, 6 para falta de decolagem, 7 para compressão acima de 18 mm e 8 para circuito incompleto. De 11 a 15 indicam configuração inicial rejeitada. |
| rpm, propMean, rpmProp | Rotação de equilíbrio da asa, rotação média e máxima da hélice. |
| hoverW, peakW, meanW, energy | Propulsão em equilíbrio e no pico, potência total média e energia em Wh. |
| acc, brake, vExit, stop, dist | Picos em m/s², velocidade ao soltar em m/s, parada em s e deslocamento em m. |
| dr, dz, cross, finalDr | Maior raio horizontal, erro de altura, afastamento lateral e maior raio no último segundo, em metros. |
| camRms, camMax, rollRms, recovery | Desvio óptico RMS, pico de mira, rolagem RMS em graus e recuperação em segundos. |
| maxHinge, yawPeak, spinMax | Picos de torque do servo e do motor de guinada em mN·m e rotação relativa máxima em rpm. |
| revZero, revDist, rev90 | Tempo até cruzar zero, distância projetada e tempo até 90% do pedido oposto. |
| liftOff | Instante da primeira decolagem ou da soltura da guia, em segundos. |
| landings, maxImpact, peakLoad, maxCompression | Número de pousos, maior velocidade vertical descendente do centro de massa no toque em m/s, pico de força normal em N e compressão máxima em m. |

Algumas métricas não se aplicam a todos os cenários. Tempos e distâncias sentinela de −1 significam que o evento não foi registrado. Consulte `tests.h` para o cronograma exato e `robust.py` para os critérios.

## O que falta demonstrar

O caso publicado de [Cai e colaboradores](https://rasevents.org/uploads/documents/pdfviewer/64/09/216383-0105.pdf) é uma conferência de sustentação em um ponto de outro veículo. A aproximação de 23,25 rad/s ficou 7% abaixo dos 25 rad/s medidos. Isso não calibra os transientes do Sâmara. O [F-SAM](https://iopscience.iop.org/article/10.1088/1748-3190/ac253a) é outra referência de voo real.

As curvas de hélice em `curves.h` foram ajustadas aos ensaios da [UIUC Propeller Database, volume 2](https://m-selig.ae.illinois.edu/props/volume-2/propDB-volume-2.html), de Deters, Ananda e Selig. Os 12 arquivos usados estão em `lab/refs/`. [props.json](lab/props.json) registra as URLs de origem e os resíduos. Para repetir o ajuste, execute `../.venv/bin/python curves.py` em `lab/`. O restante da reprodução usa os coeficientes já incluídos. A rotação prevista de cerca de 20.800 rpm em 209 g extrapola o ensaio da GWS DD 3×3 em torno de 15.060 rpm. A inércia da hélice é uma estimativa.

O módulo inferior é axialmente simétrico. A inércia da câmera interna é esférica e a asa é rígida. O modelo simplifica a mudança do tensor com o passo. O piloto tem estimativas de estado a partir da simulação, sem reconstrução da atitude por sensores brutos. A geometria é conhecida e o início em voo parte do equilíbrio da planta com perturbações iniciais. A simulação não prova qualidade de filmagem, estabilidade comercial, tempo de bateria, resistência estrutural ou segurança de uso. A parte que mais precisa de bancada é o conjunto hélice, servo de passo e sensor de fase sob carga.
