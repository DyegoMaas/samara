# Sâmara S1 · Projeto elétrico de bancada

O kit traz dois projetos editáveis de esquema para KiCad 9. Abra
`samara-rotor.kicad_pro` e `samara-modulo.kicad_pro` mantendo a biblioteca
`Samara.kicad_sym` e a tabela de símbolos ao lado dos esquemas. As duas folhas
em PDF permitem a conferência sem o KiCad.

## Domínios

| Função | Rotor | Módulo |
|---|---|---|
| Bateria | BT1, 3S 650 mAh, XT30 | BT2, 2S 450 mAh, JST-SYP |
| Proteção proposta | F1, 15 A, shunt R1 e desconexão X1 | F2, 3 A |
| Regulação | U8, 5 V, 3 A | U7, 5 V, 3 A |
| Lógica | U1, ESP32-S3-Zero | U5, ESP32-S3-Zero |
| Leitura | E1, E2, U3 | U6, U13 e divisor da bateria |
| Atuação | ESC1, S1 e U2 com M2 | S2, S3 e U12 com microSD |
| Comandos | Ligação por rádio a U5 | Receptor EP1 em U14 |

O eixo de rotação contínua fica livre de cabos. Mantenha G_R e G_C isolados.
O ESC tem BEC próprio. Isole o fio vermelho da tomada de sinal. Preserve o
retorno de sinal. Retirar X1 interrompe a alimentação de potência do ESC e
**deixa o restante do rotor energizado**. Desconecte as duas baterias e confira
a descarga antes de intervir na montagem.

## Sete placas adaptadoras

Abra o projeto com o mesmo código dentro de `placas/`. Mantenha
`placas/Samara.pretty` e `fp-lib-table` nos caminhos relativos originais.
O mapa interativo da seção **Placas** do manual permite seguir uma rede e abrir
o outro extremo de um fio. O ZIP da elétrica inclui também as tabelas planas.

| Placa | Dimensões em mm | Instalação de referência |
|---|---|---|
| R-A | 21 × 22 × 1,2 | Medição na reserva U3 da bandeja T4. A entrada positiva vem de F1 e a saída de tração vai a X1. |
| R-B | 29 × 28 × 0,8 | Condicionamento na reserva U4. O ESP32 U1 fica separado e recebe pontes curtas. |
| R-C | 16 × 20 × 1,0 | Ponte H na reserva U2. Face de componentes afastada de R-B. |
| E1 | 23 × 23 × 1,6 | Sensor de fase em E02. Componente voltado para o ímã E01. |
| E2 | 6,8 × 6 × 0,6 | Sensor de RPM na aba de P1, voltado à campana. |
| C-A | 28 × 12 × 0,8 | Interface G02. Dois furos de Ø2,2 com 17 mm entre centros. |
| C-B | 16 × 20 × 0,8 | Filtro e divisor no vão de 3 mm entre U5 e U6. |

- Em T4 use como referência local a face de baixo de R-B em Z = 1,7 e a de R-C em Z = 4,8. Há 2,3 mm entre elas. Isole as faces, use componentes de baixo perfil e confirme a passagem dos fios antes de travar as placas. Preserve a antena e a porta USB de U1 e U5.
- Em C-A, mantenha os componentes para o lado dos espaçadores. Compense a diferença até os 2 mm do envelope mecânico de G02 com 1,2 mm de arruelas isolantes do lado das cabeças. Meça a folga até a bateria inferior e a forquilha em todo o curso. Inspecione o sensor, a retenção e a saída de cabos antes de colar E1 ou E2.
- O desenho de E1 usa o [AS5600 SOIC-8](https://www.mouser.com/pdfdocs/AMS_AS5600_Datasheet_EN.PDF) avulso. Se usar o módulo comprado, substitua E1, C7 e C8 como um grupo. Confira a placa recebida, o nível lógico, DIR, polarização e o ímã. E2 usa o [QRE1113GR](https://www.onsemi.com/pdf/datasheet/qre1113-d.pdf#page=8) de superfície. O encapsulamento com terminais passantes requer outra placa.
- U2 exige o [PWP0016C](https://www.ti.com/lit/ds/symlink/drv8833.pdf#page=27), com contato térmico central ligado a G_R. O cobre tem 3,4 × 5 mm. As aberturas de máscara e pasta têm 2,46 × 2,31 mm para referência de estêncil de 0,125 mm. Verifique com a montadora a serigrafia de orientação, a cobertura das seis vias, a solda térmica e o perfil de refluxo.
- U3 usa [DGS de dez pinos](https://www.ti.com/lit/ds/symlink/ina226.pdf#page=39). R1 exige o padrão de terminais do PA2512 de 2 mΩ com vão de 1,27 mm. Verifique terminais e coeficiente térmico ao trocar o fornecedor. Os dois pontos do shunt vão separadamente a R4 e R5.
- U4 e U10 usam [SOIC-14 D](https://www.ti.com/lit/ds/symlink/sn74ahct125.pdf#page=21). U9 usa [DBV de cinco terminais](https://www.ti.com/lit/ds/symlink/sn74lvc1g14.pdf#page=40). Q1 usa [2N7002 SOT-23](https://www.nexperia.com/product/2N7002). Respeite o encapsulamento em `mounts.csv`, inclusive a potência de R16 e o dielétrico dos capacitores. Os códigos 0603, 0805 e 1206 são imperiais. Verifique capacitância efetiva sob tensão.
- D2 e C25 ficam no chicote da câmera. Ligue o ânodo de D2 a C-A.WP7. O cátodo e o positivo de C25 seguem para U12.5V. O negativo de C25 retorna com U12.G em C-A.WP8. Isole, fixe e confira a polaridade. Desconecte o pack antes de programar por USB.
- O pino 5V de U1 e U5 é o próprio VBUS do conector USB, sem diodo. Solte o fio MCU_R em R-B.WP3 antes de ligar o USB de U1 e o MCU_C em C-B.WP4 antes de ligar o de U5. Caso contrário, a porta alimenta S1 e a ponte da guinada, ou S2, S3, o rádio, o sensor de fluxo e a câmera. Um bloqueio em série na placa fica para a próxima revisão.
- Os terminais WP são ilhas de solda, numeradas por placa. Use alívio de tração independente do cobre. Os fios dos processadores são soldados a terminais nomeados. `solder.csv` inclui ligações diretas, inclusive as que não passam por adaptadores. O símbolo + entre referências indica uma união no mesmo ponto. Meça antes de cortar.

### Conferências digitais

Cada projeto passou no DRC do KiCad 9. O gerador compara a posição e a rede de
cada contato lido de volta com os pinos da lista elétrica ou a tabela de ilhas.
Os projetos de placa são recortes dos dois esquemas. Uma atualização automática
de toda a placa a partir do esquema global introduziria componentes alheios à
placa. Edite as fontes e regenere o conjunto.

A folga de `cards.csv` é planar, entre retângulos de contatos, componentes e a
reserva das cabeças em C-A. As duas últimas colunas estimam substrato e placa
com cobre preenchendo integralmente ambas as faces. Considere como hipóteses
[FR-4 de 1,90 g/cm³](https://www.micam.com/technical-data-sheet/MICAM.FR4.pdf)
e [35 µm por face](https://www.eurocircuits.com/technical-guidelines/understanding-manufacturing-tolerances-on-a-pcb/tolerances-on-copper-thickness-on-a-pcb/).
As reservas de eletrônica já entram na massa do CAD. Ao pesar o conjunto,
substitua a reserva do grupo uma única vez, incluindo os cabos locais.

## Lista de compras

A planilha `bom.csv` reúne 50 linhas para uma aeronave. São 25 códigos candidatos
para as 55 peças das placas e 25 linhas para os 30 componentes externos. A coluna
`refs` corresponde aos esquemas. `boards` identifica as placas ou o conjunto
externo. Procure pelo código na seção **Lista elétrica** do manual. Selecione uma
placa para ver somente as quantidades e referências daquele recorte.

Escolha um dos motores de tração. Se adotar o módulo comercial em E1, desconte
E1, C7 e C8. Não inclua de novo os componentes com preço já contabilizado.
Os links são para consulta. Confira estoques, encapsulamentos, polaridade e
especificações sob carga. Para os resistores RC0603FR, o link traz o sistema de
códigos da série. As ferragens, os condutores e os conectores do chicote ficam
nas listas de montagem.

## Leitura e bancada

- No ZIP da elétrica, `electrical.csv` lista 85 referências. `wires.csv` traz
  os 280 pinos. A rede `-` indica pino intencionalmente livre. A numeração dos
  circuitos integrados é a do encapsulamento indicado. Para cartões comerciais,
  identifique cada pino pelo nome e confirme a revisão.
- `locations.csv` identifica os pontos físicos. `looms.csv` propõe as 73 vias
  entre grupos, com comprimento instalado por via. Confirme a distância com
  gabarito flexível, inclusive nos batentes do gimbal. Os trechos dentro de um
  mesmo cartão estão no mapa de redes.
- Os relatórios `.rpt` cobrem as regras elétricas do esquema. A extração do
  KiCad é comparada às 61 redes calculadas a partir da pinagem. Atribuições de
  componentes comerciais e capacidade térmica precisam ser conferidas à parte.
- A pasta `spice/` contém 12 ensaios de degrau de carga. Para repetir, use
  `ngspice -b spice/rs_reference.cir`. `power.csv` reúne parâmetros e extremos.
  Os pulsos são hipóteses de carga. O circuito equivalente inclui impedâncias de
  fonte e de conexão e exclui as malhas internas do ESC e dos reguladores.
- O manual detalha as conexões Kelvin, os limites adotados e as fontes. Os
  identificadores mecânicos e elétricos são independentes. C1 é um capacitor
  no circuito e o núcleo de PETG no desenho mecânico.

Primeira conferência sem hélice, com os packs desconectados e X1 fora. Teste
continuidade e isolamento. Em bancada com fonte limitada, separe os atuadores
e comprove cada barramento antes de instalar os cartões. Verifique a faixa de
cada sensor e o retorno de tensão por USB, sinais e servos. Valide as proteções
com cargas artificiais e componentes dimensionados para as correntes de falta.

Ainda faltam a revisão de fabricação das placas, a implementação embarcada,
os ensaios de falha e a comprovação de um corte independente do piloto. O motor
de simulação executado no navegador não controla esta eletrônica.
