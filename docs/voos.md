# Evidência de voo: monocópteros SAM/F-SAM

Pesquisa em fontes primárias, 30/12/2026. Escopo: hélice tangencial elétrica, asa única e comparação civil de 150–209 g. Nenhum ensaio executado nesta pesquisa.

## Veredito para o simulador

Há dados suficientes para um **teste independente de equilíbrio aerodinâmico**, especialmente F-SAM (2021) e SAM ultraleve (2025). Faltam parâmetros para afirmar reprodução fiel da estabilidade e do controle de uma variante nova de 150–209 g com gimbal. Reproduzir primeiro um ponto publicado; depois variar massa/geometria. Ajustar polares até caber no resultado esperado produziria calibração circular.

## F-SAM: referência mais completa

Fonte primária: [Win et al., 2021, DOI 10.1088/1748-3190/ac253a](https://iopscience.iop.org/article/10.1088/1748-3190/ac253a), tabelas 3, 5 e 6; seções 2.5 e 5.4–5.5. Texto integral recuperado pelo Perplexity Context.

| Grandeza | Publicado |
|---|---|
| Massa; asa; área | 69 g; 32 cm; 229 cm² |
| Rotação pairada; potência; corrente | 5,3 Hz; 9,78 W; 1,3 A |
| Autonomia | 16 min |
| Velocidade lateral máxima, média±DP | 2,37±0,29 m/s |
| Subida máxima | 1,20±0,04 m/s |
| Rotação em ensaio cinemático | 33,85±0,49 rad/s |
| Aceleração linear | 1,93±0,07 m/s² |
| Autorrotação: descida; rotação | −3,56±0,34 m/s; 27,93±0,28 rad/s |

Geometria segmentada, raiz→ponta (mm):

| Segmento | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Corda |40|40|45,1|51,7|60,7|72,1|85,9|101,7|119,6|139,5|
| Largura |38|38|36,38|34,76|33,14|31,52|29,90|28,28|26,66|25,04|

Motor no segmento 7; CG entre segmentos 1–2, excluídos aerodinamicamente no modelo. Bateria: 26 g/38%; asa: 12%. Empuxo otimizado **simulado**: 0,34 N. Flexibilidade e giroscopia da hélice entram no modelo.

Dois erros editoriais: corda média publicada “71,3 cm” deveria ser aproximadamente **71,3 mm**, conforme área/comprimento; introdução confunde 27,93 rad/s com descida. Usar tabela 6. Autorrotação testada a apenas 2,1 m, velocidade estacionária momentânea.

## Controle e estabilidade

[Explicação primária de Xinyu Cai, SUTD, no Bitcraze (2022)](https://www.bitcraze.io/2022/08/single-actuator-monocopters-sams/): massas concentradas na “semente”, asa leve, motor na borda de ataque paralelo à asa. Sustentação e estabilidade decorrem da geometria, distribuição de massa e rotação. A hélice acrescenta empuxo, torque de reação e torque de precessão. O M-SAM usa Crazyflie Bolt, feedback externo de posição/atitude e estação terrestre.

**Interpretação para implementação:** o comando médio mantém energia rotacional e altitude; sua modulação azimutal muda momentos e inclina o plano de trajetória da ponta. Para testar manobrabilidade, o simulador precisa resolver rotação, forças e momentos ao longo do ciclo. Um comando direto de inclinação ou força lateral contorna justamente a dinâmica a verificar.

O artigo F-SAM usa onda quadrada com fase corrigida, estabilização proporcional às velocidades angulares e controle de posição. A interpretação física relevante é que a atitude emerge do equilíbrio completo: impor incidência de 12° e supor estabilidade passiva não demonstra que aquela incidência se sustenta.

## SAM original: configuração e diferença de massas

[Artigo AIM 2020, DOI 10.1109/AIM43001.2020.9159008](https://doi.org/10.1109/AIM43001.2020.9159008), [registro SUTD](https://repository.sutd.edu.sg/esploro/outputs/conferenceProceeding/Achieving-Efficient-Controlled-Flight-with-A/9911680509846). Texto integral consultado em [cópia disponibilizada no ResearchGate](https://www.researchgate.net/publication/343466332_Achieving_Efficient_Controlled_Flight_with_A_Single_Actuator).

Protótipo: 102,56 g; dimensões 503×160×82 mm; bateria 3S 360 mAh; pairado a 38% de comando, equivalente estático a 73 gf. Autonomia medida: 610 s com 340 mAh, corrente estimada 2 A, potência estimada 25 W. Outra bateria 3S 900 mAh permitiu mais de 20 min, modificando CG e rotação. A tabela retrospectiva do F-SAM informa SAM 148 g/20 min; não combinar esse peso com autonomia/potência do protótipo menor.

Modelo: elementos de pá, arrasto multiplicado por 2 e empuxo efetivo reduzido a 60% para compatibilizar hardware. O alvo de otimização de 37,7 rad/s (6 Hz) vem de observação preliminar; não confundir com medição detalhada do exemplar otimizado. Controle cíclico quadrado e rastreamento em oito foram demonstrados com OptiTrack.

[Patente dos próprios inventores, US20230312142A1](https://patents.google.com/patent/US20230312142A1/en) corrobora massa, comando pairado e empuxo estático. Serve como fonte primária complementar; não fornece conjunto público completo de identificação dinâmica.

## SAM ultraleve 2025: teste de modelo→hardware

[Cai et al., RA-L 2025, DOI 10.1109/LRA.2025.3575316](https://doi.org/10.1109/LRA.2025.3575316), [PDF primário hospedado pelo evento IEEE RAS](https://rasevents.org/uploads/documents/pdfviewer/64/09/216383-0105.pdf), figuras 6 e 8, seção V.

Asa otimizada: 361 mm; cordas 101, 153, 102 mm a 25%, 50%, 80% do comprimento. Previsão: massa aproximadamente 28–29 g, incidência 13,6°, cone 9°, rotação 24 rad/s, empuxo motor 7,2 gf, potência 2,2 W. Medido: massa 32 g, incidência 14,4°, cone 5,1°, rotação 25 rad/s, potência **indireta** 3,5 W, 26 min pairado. Eletrônica consome 0,4 W. Bateria 1S350mAh/9 g; Bolt 7 g; motor 4 g; hélice 2,5 pol./1 g.

Ensaios internos com captura de movimento e processamento externo. O artigo adverte que carga altera massa/inércia e pode comprometer estabilidade. Diferença de potência atribuída a massa maior, correções de posição e eletrônica. É um ponto particularmente útil: exige comparar atitude/rotação e reconhecer diferença entre potência aerodinâmica prevista e elétrica total.

## Controle mais recente: não prometer agilidade sem margem de atuador

[Tang et al., T-RO 2026, DOI 10.1109/TRO.2026.3731495](https://ieeexplore.ieee.org/document/11682802/). Texto pesquisável recuperado pelo Perplexity Search; tabelas II–IV são mencionadas, mas seus valores completos não foram recuperados. [Comunicado primário SUTD](https://www.sutd.edu.sg/technical-release-listing/sutd-researchers-improve-one-motor-flying-robots-accuracy-on-complex-paths).

Modelo híbrido conserva interação entre rotação do corpo e do disco; NMPC+INDI foi ensaiado em asas curta, longa e ultraleve. Melhorias de RMSE posicional até 39,5%/37,2% nas asas longa/curta. Referências anteriores usavam velocidade média de aproximadamente 0,5–0,7 m/s; novas referências dobram velocidades para exceder limites do atuador em trechos. Isso significa rastrear com erro uma referência inviável, sem eliminar seus limites físicos.

Reserva de comando explícita: 10.000 unidades PWM para cíclico, 55.535 para coletivo, máximo 65.535. Ultraleve ficou em trajetória viável a 0,4 m/s; carga de 5 g estreitou margem. Testes internos, OptiTrack e computação externa. Não obtive fonte primária que sustente velocidade/aceleração máxima de 150–209 g com gimbal.

## Gimbal desacoplado: evidência e implicações

Nos protótipos SAM/F-SAM consultados, o corpo completo gira. Não encontrei demonstração de câmera inercialmente fixa em gimbal leve com massa total de 150–209 g.

Existe arquitetura com carga separada: [tese primária da University of Canterbury, “A high tip-speed monocopter utilising payload weight-shift for control”](https://ir.canterbury.ac.nz/items/44a8c5de-3b84-46c2-80a7-af498da385f7/full), [PDF](https://ir.canterbury.ac.nz/server/api/core/bitstreams/c63262aa-68a9-4e55-ae8b-7745fdea2999/content). Usa cabeça basculante e inclinação da carga para controle; escala de quilogramas. Houve voo, seguido de colisão do rotor com estrutura durante comando agressivo. A arquitetura comprova possibilidade de desacoplamento mecânico em outra escala; não valida sua miniaturização.

**Análise própria:** um rolamento livre em guinada pode reduzir transmissão de torque, mas atrito, cabos e arrasto ainda aceleram a câmera. Sustentar apontamento exige dinâmica separada do suporte e possivelmente ação motorizada. Massa, deslocamento do CG, tensor de inércia, atrito, limites de curso e potência precisam entrar no modelo. Somar massa ao corpo rígido girante não representa um gimbal desacoplado.

## Como testar a baseline de 150–209 g

Baseline informada: raio 0,30 m, raiz 0,05 m, corda 0,04→0,12 m, incidência 12°, 150 g, 752 rpm. Polares idealizadas e tensor hipotético.

Cálculos próprios:

- 752 rpm = 78,75 rad/s; período 79,8 ms; ponta a 23,62 m/s.
- F-SAM: 5,3 Hz = 318 rpm; cinemática 33,85 rad/s ≈323 rpm. A proxy de velocidade de ponta Ω×0,32 é 10,83 m/s, antes da correção da posição do CG.
- A tabela segmentada F-SAM soma 321,68 mm e 228,88 cm², conferindo aproximadamente com 32 cm/229 cm². Permite discretização sem redesenhar sua planta.
- Escala puramente ilustrativa, mesma geometria/CL e sustentação proporcional a massa: 318×√(150/69)=469 rpm; para 209 g, 553 rpm. Isso **não é previsão** da nova asa: perfil, raio ao CG, incidência efetiva, cone e influxo diferem. Mostra apenas que peso sozinho não explica 752 rpm.

Sequência recomendada:

1. Adicionar cenário separado F-SAM 69 g/segmentos publicados; usar 33–34 rad/s como teste externo de sustentação e torque. Não chamar de reprodução fiel sem CG/inércia/polares identificados.
2. Validar um segundo equilíbrio: SAM 2025, 32 g/25 rad/s/14,4°/cone 5,1°. Preservar diferença entre referência teórica e hardware.
3. Para 150–209 g, publicar varredura e sensibilidade a polares, CG, inércia e arrasto. Separar sustentação suficiente, equilíbrio angular, estabilidade e autoridade de controle.
4. Introduzir potência elétrica via mapa motor/hélice em escoamento axial/tangencial; não estimar autonomia só de potência induzida ideal.
5. Antes de atribuir velocidade/aceleração de voo, exigir trajetória integrada, saturação e atraso do motor, fase cíclica, perturbação e recuperação. Adicionar gimbal como segundo corpo.

Limite de confiança: documentos públicos sustentam a plausibilidade da classe e alguns pontos estacionários. Não fecham por si sós a validação de uma geometria nova, sobretudo com inércia hipotética e carga desacoplada.
