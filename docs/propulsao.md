# Propulsão do Sâmara

A primeira parte descreve a **S1-H1**, hélice própria do S1. A segunda preserva a [pesquisa de propulsão](#evidência-pública-e-limites) que orientou o Sâmara 02.

## Hélice S1-H1

> Tudo nesta seção é cálculo. Nenhuma S1-H1 foi impressa, pesada ou girada.

A S1-H1 tem três pás, diâmetro de 127 mm, cubo de 12,7 × 6,86 mm e furo de 5,05 mm. A massa calculada das pás e do cubo é de 3,94 g, com inércia de 2,94 × 10⁻⁶ kg·m². O sólido do CAD dá 4,14 g, valor que entra nas massas do S1. A forma, as polares e as tabelas foram geradas neste repositório, sob a licença MIT.

### Como foi projetada

1. [`foil.py`](../hardware/s1/foil.py) define uma família de perfis com arqueamento de 5% a 42% da corda e calcula sustentação e arrasto com o [NeuralFoil](https://github.com/peterdsharpe/NeuralFoil) 0.4.10, entre Reynolds de 6 mil e 180 mil. O resultado fica em `records/polars.npz`.
2. [`bemt.py`](../hardware/s1/bemt.py) divide a pá em elementos e iguala a força do perfil à variação de quantidade de movimento do ar (BEMT), com perdas de ponta e de raiz de Prandtl.
3. [`blade.py`](../hardware/s1/blade.py) descreve corda, torção e espessura por seis estações e estima massa, inércia e tensões.
4. [`design_prop.py`](../hardware/s1/design_prop.py) procura, por evolução diferencial, a forma com menor potência elétrica no pairado. Empuxo, rotação, espessura e tensões entram como penalidades.
5. [`h1.py`](../hardware/s1/h1.py) exporta as seções para o CAD e a tabela [`lab/h1.h`](../lab/h1.h), de 2.000 a 18.000 rpm e avanço J de 0 a 0,90, usada pelo simulador.

### Pontos de projeto e previsão

A hélice trabalha na ponta de um braço que gira, portanto recebe cerca de 12,5 m/s de ar de frente mesmo no pairado, e perto de 14 m/s quando a asa acelera.

| Condição | Meta | Previsão |
|---|---:|---:|
| Pairado, avanço de 12,5 m/s | 1,25 N | 1,25 N a 9.920 rpm |
| Partida, parada no ar, 14.500 rpm | ≥ 3,2 N | 4,63 N |
| Subida, avanço de 14 m/s, 14.500 rpm | ≥ 2,3 N | 3,70 N |

No ponto de pairado, a previsão é de 35,0 W elétricos e eficiência propulsiva de 0,636. A potência inclui um modelo simples do motor de 2.300 KV e 94% de rendimento no ESC. Os resultados estão em [`records/h1.json`](../hardware/s1/records/h1.json).

### Quanto confiar

Para testar o método, aplicamos a mesma BEMT à geometria de uma hélice comercial de três pás, 5 × 4, e comparamos com a previsão publicada pelo fabricante. A 10.000 rpm e J = 0,5, nosso cálculo ficou **7% abaixo no empuxo e 5% abaixo na potência**. A comparação é entre dois cálculos, sem medição. Os dados do fabricante não acompanham os arquivos atuais.

| Mesmo cálculo, 1,25 N a 12,5 m/s | Hélice comercial | S1-H1 |
|---|---:|---:|
| Potência elétrica | 36,5 W | 35,0 W |
| Eficiência propulsiva | 0,604 | 0,636 |
| Inércia | 3,28 × 10⁻⁶ kg·m² | 2,94 × 10⁻⁶ kg·m² |
| Tensão alternada máxima, em PA12 | 20,4 MPa | 4,8 MPa |
| Tensão de pico na partida, em PA12 | 53,4 MPa | 15,7 MPa |

A partida é o ponto menos confiável. Com a aeronave parada, a raiz trabalha a até 28° de ângulo de ataque, em estol, e a confiança declarada pelo NeuralFoil cai a 0,36 nesse trecho. No pairado, ela fica em 0,98 ou mais e, na subida, em 0,87 ou mais.

A diferença de potência, de 4%, é menor que o erro do modelo. Os ganhos que se sustentam são a licença própria, a inércia menor e a tensão alternada abaixo de um quarto para o mesmo material. A hélice comercial é feita de outro plástico, mais resistente.

### Material e tensões

O material previsto é PA12 por sinterização a laser (SLS) ou MJF, com densidade de 1.010 kg/m³ e módulo de 1,7 GPa. A pá tem 0,8 mm de espessura perto da ponta. A impressão por filamento em PETG está descartada.

Como o eixo da hélice gira junto com a aeronave, cada pá recebe uma carga giroscópica que se inverte a cada volta. Ela define a vida em fadiga. A triagem usa 9 MPa como limite de resistência à fadiga. A tensão alternada equivalente, já corrigida pela tração média da rotação (Goodman, com 48 MPa de resistência), fica em 5,0 MPa no pairado, abaixo dos 72% pedidos. A busca exige também no máximo 9 MPa com a hélice a 14.000 rpm e a aeronave a 56 rad/s, e a forma escolhida fica em 8,98 MPa nesse ponto, sem reserva. Os voos completos da campanha chegam no máximo a 13.040 rpm e 55,98 rad/s, o que daria 8,2 MPa. O simulador deixa o RS chegar a 15.100 rpm. Nessa rotação, com 56 rad/s, seriam 10,0 MPa, acima do limite: trate 14.000 rpm como o teto em voo até o ensaio de fadiga. O pico na partida é limitado a 19 MPa. A rotação de pairado fica entre 9.500 e 11.500 rpm: uma pá mais lenta gastaria menos, mas voaria perto do avanço J de 0,9, sem margem para reduzir o empuxo. O valor de 9 MPa é uma **hipótese de triagem**: porosidade, umidade, temperatura, orientação e acabamento mudam a resistência do PA12. O cálculo trata a pá como viga e não cobre concentração de tensão na raiz, vibração, torção ou impacto.

### Antes de usar

1. Peça as peças e corpos de prova do mesmo lote. Confira diâmetro, furo, massa e defeitos nas raízes e bordas.
2. Faça o balanceamento estático.
3. Gire a hélice sozinha, atrás de contenção e com comando remoto, em degraus até acima da maior rotação prevista. Nas missões simuladas, o pico é de 13.040 rpm e o teto do modelo é de 15.100 rpm.
4. Meça empuxo, torque e rotação, parada e com vento de frente. Substitua a tabela do simulador pelos valores medidos.
5. Ensaie a fadiga com a carga giroscópica alternada. Uma prova curta de rotação não demonstra vida útil.

## Evidência pública e limites

Consulta: 30/12/2026. Escopo: monocóptero civil de 150–209 g; corpo/asa a 600–900 rpm; motor tangencial a 0,12–0,18 m. Pesquisa documental; nenhum ensaio do Sâmara realizado.

### Resultado principal

Há curvas experimentais públicas de hélices pequenas em avanço axial na **UIUC Propeller Database, volume 2**. Elas permitem substituir um empuxo constante por `CT(J, rpm)` e `CP(J, rpm)`. Os dados mostram perda muito grande de empuxo entre 8 e 15 m/s. Uma curva estática de fabricante, sozinha, superestima a força tangencial disponível.

A GWS DD 3×3 a aproximadamente 15 mil rpm produz cerca de **0,48 N a 8 m/s e 0,20 N a 15 m/s**, calculados a partir das medições. A GWS DD 4×2,5 a aproximadamente 14 mil rpm já apresenta **empuxo negativo a 15 m/s**. Para obter 0,5–1 N a 10–15 m/s, uma 4×4 com rotação maior é candidata documental mais interessante. A projeção da curva medida para **16 mil rpm** dá **0,89 N e 21,1 W no eixo a 15 m/s**; essa projeção extrapola rotação/Reynolds e precisa de ensaio.

Fonte principal: [UIUC volume 2](https://m-selig.web.engr.illinois.edu/props/volume-2/propDB-volume-2.html). Referência experimental: Deters, Ananda e Selig, *Reynolds Number Effects on the Performance of Small-Scale Propellers*, AIAA 2014-2151; e tese de Deters, 2014, ligadas nessa página. São medidas de empuxo e torque, com potência calculada do torque e rotação. Os coeficientes usam o **diâmetro real**.

### Convenções e cálculos reproduzíveis

`n` é a rotação da **hélice de propulsão**, em revoluções por segundo. É diferente dos 600–900 rpm do corpo. `D` é o diâmetro real da hélice; `Va` é a componente axial da velocidade relativa do ar no centro da hélice.

```text
J = Va / (n D)
T = CT ρ n² D⁴
Pshaft = CP ρ n³ D⁵
ηprop = J CT / CP = T Va / Pshaft
Qshaft = Pshaft / (2πn)
```

[Definições UIUC](https://m-selig.ae.illinois.edu/props/propDB.html). As conversões abaixo adotam `ρ = 1,225 kg/m³`, interpolação linear entre pontos medidos e as rotações identificadas nos nomes dos arquivos. Valores em newtons e watts são **cálculos sobre medições**, não leituras diretas de uma bancada nessa densidade. Os algarismos adicionais nos coeficientes servem para reprodução, sem pretensão de igual precisão física.

O regime geométrico dado produz `Vt = Ωbody r = 7,54–16,96 m/s`. Portanto, 8–15 m/s é representativo, mas a combinação 900 rpm/0,18 m alcança quase 17 m/s. No voo, usar a velocidade relativa local projetada no eixo, incluindo translação, vento e movimento angular; não somar os módulos indiscriminadamente.

### Hélice 1: GWS Direct Drive 3×3

O [gráfico de geometria UIUC](https://m-selig.web.engr.illinois.edu/props/volume-2/plots/gwsdd_3x3_geom.png) informa **diâmetro real de 3,2 pol**, aproximadamente 81 mm. Para conversão foi usado `D = 0,08128 m`. Usar 3 pol no simulador mudaria significativamente os resultados por causa de `D⁴` e `D⁵`.

Arquivos medidos:

- [15.063 rpm, trecho de menor avanço](https://m-selig.web.engr.illinois.edu/props/volume-2/data/gwsdd_3x3_0407rd_15063.txt)
- [15.060 rpm, trecho de maior avanço](https://m-selig.web.engr.illinois.edu/props/volume-2/data/gwsdd_3x3_0408rd_15060.txt)
- [Varredura estática](https://m-selig.web.engr.illinois.edu/props/volume-2/data/gwsdd_3x3_static_0401rd.txt)

Seleção de pontos **medidos**, para mostrar a forma da curva:

| rpm | J | CT | CP |
|---:|---:|---:|---:|
| 15063 | 0,057476 | 0,191764 | 0,141388 |
| 15063 | 0,294259 | 0,160877 | 0,120464 |
| 15063 | 0,409444 | 0,138637 | 0,107986 |
| 15063 | 0,499495 | 0,120544 | 0,098846 |
| 15060 | 0,588160 | 0,099705 | 0,087752 |
| 15060 | 0,734275 | 0,060191 | 0,067045 |
| 15060 | 0,880591 | 0,018599 | 0,042128 |
| 15060 | 0,941030 | 0,000305 | 0,031559 |
| 15060 | 0,968062 | −0,007619 | 0,026737 |

Resultados **interpolados dentro da faixa medida de avanço**:

| Va (m/s) | rpm do arquivo | J | CT | CP | T (N) | Pshaft (W) |
|---:|---:|---:|---:|---:|---:|---:|
| 8 | 15063 | 0,392054 | 0,141949 | 0,109572 | 0,478 | 7,53 |
| 10 | 15063 | 0,490068 | 0,122360 | 0,099705 | 0,412 | 6,86 |
| 12 | 15060 | 0,588198 | 0,099695 | 0,087747 | 0,336 | 6,03 |
| 15 | 15060 | 0,735248 | 0,059947 | 0,066912 | 0,202 | 4,60 |

Na última linha estática disponível, a **14.920 rpm**, `CT0 = 0,194753` e `CP0 = 0,143404`. A ~15.060 rpm, conservar esses coeficientes fornece referência estática aproximada de 0,66 N/9,9 W. Assim, os empuxos dinâmicos equivalem a aproximadamente 73%, 63%, 51% e 31% da referência estática. Há pequena extrapolação de rpm somente nessa referência estática; os resultados dinâmicos da tabela usam as rotações dos ensaios.

### Hélice 2: GWS Direct Drive 4×2,5

Diâmetro real de 4 pol no [gráfico UIUC](https://m-selig.web.engr.illinois.edu/props/volume-2/plots/gwsdd_4x2.5_geom.png); adotado `D = 0,1016 m`.

Arquivos medidos: [14.059 rpm](https://m-selig.web.engr.illinois.edu/props/volume-2/data/gwsdd_4x2.5_0378rd_14059.txt), [14.071 rpm](https://m-selig.web.engr.illinois.edu/props/volume-2/data/gwsdd_4x2.5_0379rd_14071.txt), [estática](https://m-selig.web.engr.illinois.edu/props/volume-2/data/gwsdd_4x2.5_static_0374rd.txt).

| rpm | J medido | CT medido | CP medido |
|---:|---:|---:|---:|
| 14059 | 0,049604 | 0,123096 | 0,057663 |
| 14059 | 0,200479 | 0,097222 | 0,050236 |
| 14059 | 0,351241 | 0,066033 | 0,040942 |
| 14059 | 0,426219 | 0,048296 | 0,035463 |
| 14071 | 0,502251 | 0,029059 | 0,028905 |
| 14071 | 0,580812 | 0,008231 | 0,021221 |
| 14071 | 0,605653 | 0,001675 | 0,018642 |
| 14071 | 0,629285 | −0,005953 | 0,015523 |

| Va (m/s) | rpm do arquivo | T calculado (N) | Pshaft calculada (W) |
|---:|---:|---:|---:|
| 8 | 14059 | 0,499 | 7,19 |
| 10 | 14059 | 0,357 | 6,14 |
| 12 | 14071 | 0,206 | 4,92 |
| 15 | 14071 | −0,043 | 2,65 |

Referência estática aproximada a ~14.060 rpm: 0,92 N/10,1 W, usando a última linha estática de 13.956,667 rpm (`CT0 = 0,128118`; `CP0 = 0,058964`). A 15 m/s, a hélice fornece arrasto axial mesmo ainda absorvendo potência do eixo. Não limitar `CT` artificialmente a valores positivos se o objetivo for reproduzir esse regime físico.

### Hélices de maior passo: 4×4 e 5×4,3

#### GWS DD 4×4: opção prioritária para investigação

Diâmetro real de 4 pol: [geometria](https://m-selig.web.engr.illinois.edu/props/volume-2/plots/gwsdd_4x4_geom.png). Ensaios: [10.060 rpm](https://m-selig.web.engr.illinois.edu/props/volume-2/data/gwsdd_4x4_0442rd_10060.txt), [10.068 rpm](https://m-selig.web.engr.illinois.edu/props/volume-2/data/gwsdd_4x4_0443rd_10068.txt), [estática](https://m-selig.web.engr.illinois.edu/props/volume-2/data/gwsdd_4x4_static_0437rd.txt).

| rpm | J medido | CT medido | CP medido |
|---:|---:|---:|---:|
| 10060 | 0,070150 | 0,168788 | 0,127044 |
| 10060 | 0,210388 | 0,155023 | 0,117808 |
| 10060 | 0,352133 | 0,135085 | 0,104859 |
| 10060 | 0,490533 | 0,109922 | 0,091025 |
| 10060 | 0,596910 | 0,086757 | 0,079497 |
| 10068 | 0,697216 | 0,061597 | 0,065141 |
| 10068 | 0,809619 | 0,033250 | 0,048145 |
| 10068 | 0,877076 | 0,015516 | 0,037583 |
| 10068 | 0,910748 | 0,005530 | 0,031324 |
| 10068 | 0,949701 | −0,005079 | 0,024517 |

Com interpolação dentro dos ensaios, a 8/10/12/15 m/s: **T = 0,419/0,326/0,220/0,054 N** e **Pshaft = 5,83/5,03/4,01/2,32 W**. Esses pontos medidos não atingem a meta de 0,5–1 N em toda a faixa.

**Estimativas por semelhança**, mantendo os coeficientes medidos a ~10 mil rpm e aumentando `n` nas equações:

| Hélice | rpm estimada | Va (m/s) | J | T estimado (N) | Pshaft estimada (W) |
|---|---:|---:|---:|---:|---:|
| 4×4 | 16000 | 10 | 0,3691 | 1,225 | 25,91 |
| 4×4 | 16000 | 15 | 0,5536 | 0,893 | 21,14 |
| 4×4 | 18000 | 10 | 0,3281 | 1,640 | 38,51 |
| 4×4 | 18000 | 15 | 0,4921 | 1,287 | 32,53 |

Os valores de `J` estão cobertos pelo ensaio, mas **16–18 mil rpm estão fora das rotações medidas dessa hélice**. Reynolds, flexão e perdas podem mudar os coeficientes. Essas linhas são cenários de dimensionamento, sem garantia experimental ou de limite mecânico. Para 0,893 N/15 m/s, a potência útil `T Va` seria 13,4 W e a eficiência propulsiva estimada 0,63.

#### GWS DD 5×4,3: alternativa maior

[Geometria, diâmetro real 5 pol](https://m-selig.web.engr.illinois.edu/props/volume-2/plots/gwsdd_5x4.3_geom.png); [dados a 8.044 rpm](https://m-selig.web.engr.illinois.edu/props/volume-2/data/gwsdd_5x4.3_0513rd_8044.txt), [8.078 rpm](https://m-selig.web.engr.illinois.edu/props/volume-2/data/gwsdd_5x4.3_0514rd_8078.txt), [estática](https://m-selig.web.engr.illinois.edu/props/volume-2/data/gwsdd_5x4.3_static_0493rd.txt).

Pontos medidos do primeiro arquivo: `(J, CT, CP) = (0,318291; 0,109105; 0,067658)`, `(0,501461; 0,070671; 0,054619)`, `(0,604444; 0,046032; 0,043380)`. No segundo: `(0,783875; 0,000662; 0,020235)` e `(0,823749; −0,010646; 0,014457)`.

A ~8 mil rpm, resulta T = 0,439/0,287/0,128 N a 8/10/12 m/s. **15 m/s fica fora da faixa medida de J dessa série**. Projetar a curva de 8.044 rpm para **12 mil rpm**, sem alterar coeficientes, daria **0,630 N/14,56 W a 15 m/s** e **1,181 N/20,24 W a 10 m/s**. Novamente: extrapolação em rpm/Reynolds, não ensaio. A hélice maior exige verificar envelope geométrico, massa e inércia.

### Motores leves: medições de fabricante e massa

#### BETAFPV 1103 10500KV + GF 2218-3, 2S

[Página do fabricante](https://betafpv.com/products/1103-brushless-motors-aquila20); [tabela original em imagem](https://cdn.shopify.com/s/files/1/1778/6615/files/1103_Brushless_Motors_load_performance.jpg?v=1775702611). Massa declarada do motor: **3,5 ± 0,1 g**. A tabela identifica o conjunto C23 P1103-10500KV/GF 2218-3 e fornece:

| Comando | V | A | Empuxo publicado (gf) | Entrada publicada (W) | rpm |
|---:|---:|---:|---:|---:|---:|
| 20% | 7,94 | 0,29 | 11 | 2,26 | 11191 |
| 40% | 7,92 | 1,62 | 42 | 12,80 | 21901 |
| 50% | 7,91 | 2,66 | 60 | 21,04 | 26154 |
| 60% | 7,90 | 3,85 | 80 | 30,43 | 30416 |
| 70% | 7,88 | 5,16 | 97 | 40,63 | 33674 |
| 100% | 7,82 | 9,90 | 142 | 77,47 | 41219 |

Esses são dados publicados de bancada, sem avanço informado; tratá-los como referência estática. A linha de 20% contém pequena inconsistência: `7,94 × 0,29 = 2,30 W`, enquanto a tabela imprime 2,26 W. Preservei o valor original. 60–97 gf correspondem a 0,59–0,95 N estáticos; não demonstram esse empuxo a 15 m/s.

A [hélice GF 2218-3](https://betafpv.com/products/gemfan-2218-3-blade-propellers-1-5mm-shaft) tem 55,9 mm e massa declarada **2,32 g por conjunto**, vendido também como quatro peças: aproximadamente **0,58 g por hélice**, se o conjunto se referir às quatro. Motor+hélice ficam próximos de 4,1 g; faltam ESC, cabos, fixação e montagem. Não há curva dinâmica axial dessa hélice nas fontes verificadas.

#### Happymodel EX1404: opção de classe maior

[Fonte primária com especificação e tabela HTML de bancada](https://www.happymodel.cn/index.php/2021/01/07/happymodel-ex1404-kv2750-kv3500-kv4800-brushless-motor/). Massa declarada: **8,7 g**; KV3500 para 3–4S. No ensaio a 14,8 V com Gemfan 4024 bipá:

| A | Empuxo publicado (gf) | Entrada publicada (W) |
|---:|---:|---:|
| 1 | 84,2 | 14,8 |
| 2 | 136,9 | 29,6 |
| 3 | 178,8 | 44,4 |
| 4 | 213,3 | 59,2 |
| 8,5 | 338,3 | 125,8 |

O fabricante também publica KV2750/Gemfan 4024: 88,7 gf a 14,8 W e 256,5 gf a 76,96 W, ambos a 14,8 V. São possibilidades de massa e potência; a Gemfan 4024 **não é** a GWS 4×4. Não combinar os coeficientes aerodinâmicos de uma com a tabela elétrica da outra como se houvesse validação do conjunto.

### Tempo de resposta: evidência e implicação para controle cíclico

O artigo primário [*How to Model Your Crazyflie Brushless*, 2026](https://arxiv.org/pdf/2603.05944), seção IV-B e tabela II, identifica **T = 50 ms** para a dinâmica comando→velocidade do motor, com ganho de 2900 rad/s. Os autores medem rpm em voo com sensor infravermelho. A aeronave tem 40 g sem protetores, 44 g com protetores. É uma evidência de conjunto brushless pequeno, sem equivalência direta com 1103/1404 e outras hélices. O próprio modelo limita sua demonstração aerodinâmica a velocidades baixas, até 3 m/s.

Em [*Data-Driven System Identification of Quadrotors Subject to Motor Delays*, 2024](https://arxiv.org/html/2404.07837v2), seção IV-A, os autores obtêm **72 ms** para o Crazyflie 2.1 de 27 g. A comparação com degrau do fabricante fornece aproximadamente 73 ms. Esse veículo tem propulsão diferente e serve como comparação de escala, sem transferência direta de parâmetro.

**Estimativa para o Sâmara:** a rotação do corpo impõe modulação fundamental de 10–15 Hz e período de 100–66,7 ms. Para um sistema de primeira ordem de 50 ms, `|G| = 1 / sqrt(1 + (2πfT)²)` dá **0,303 a 10 Hz** e **0,208 a 15 Hz**, com atraso de fase de aproximadamente **72° e 78°**. Portanto, motores pequenos não justificam resposta instantânea nem modulação integral por revolução. Esses números são análise de um modelo com T importado, não medidas do Sâmara.

Modelar inicialmente a dinâmica da **rotação da hélice** e calcular o empuxo a partir dela. Uma constante de tempo de rpm não equivale automaticamente a uma constante de tempo do empuxo para degraus grandes. Medir subida e descida separadamente, porque o ESC e a frenagem alteram a resposta. Não foi encontrada uma medição primária pública de resposta transitória para os conjuntos exatos sugeridos aqui.

### Limites e recomendação para o simulador

1. Adotar curvas UIUC tabuladas com sua proveniência e domínio em `J`/rpm; sinalizar cada extrapolação. Para explorar a faixa 0,5–1 N em avanço, comparar uma 4×4 a 16 mil rpm com a 3×3 medida a 15 mil rpm; apresentar a primeira como hipótese estimada.
2. Separar **potência no eixo** da **potência elétrica**. Usar `Pelec = Pshaft / ηmotor+ESC` só com eficiência identificada ou assumida explicitamente. Ensaios citados não permitem determinar uma eficiência única para todos os conjuntos.
3. Incorporar a força tangencial no torque do corpo: `τbody = r T`. A potência mecânica entregue à rotação do corpo é `T Vt`; a potência no eixo da pequena hélice é maior em regime propulsivo devido às perdas.
4. Tratar massa do conjunto como item independente. As curvas UIUC verificadas não fornecem massa/inércia confiável dessas GWS; pesar hélice, motor, ESC e suporte escolhidos. Potência máxima publicada não demonstra capacidade térmica contínua.
5. Manter `Tmotor` ajustável com 50 ms como comparação documental, jamais valor calibrado do Sâmara. Para conclusão sobre controle, ensaiar o conjunto real, com rpm e força sincronizadas, incluindo modulação de 10–15 Hz e defasagem.
6. A UIUC fornece avanço **axial uniforme**. O Sâmara adiciona movimento circular, velocidade variável sobre o disco, fluxo da asa, inflow oblíquo e transientes. A aplicação direta é aproximação quase estacionária; não há evidência aqui de validação para o conjunto integrado.

**APC: distinção importante.** Os arquivos `PER3_*.dat` do [site oficial APC](https://www.apcprop.com/performance-data-new/) são gerados por software proprietário baseado em teoria de vórtices e geometria real. São previsões do fabricante, úteis para ampliar hipóteses; a própria página aponta a UIUC para dados experimentais. Não rotular APC PER3 como ensaio de túnel.
