# Projeto de bancada · Sâmara S1

O [manual](https://dyegomaas.github.io/samara-monocopter/manual.html) reúne montagem, fornecedores, pesos, esquemas, critérios de ensaio e pontos em aberto. A [vista 3D](https://dyegomaas.github.io/samara-monocopter/projeto.html) permite abrir o conjunto, selecionar uma peça e mover a asa e o gimbal. O [simulador](https://dyegomaas.github.io/samara-monocopter/) compartilha a geometria e os perfis. As três páginas funcionam sem internet: no kit e no repositório, abra `manual.html`, `projeto.html` e `index.html` na raiz. Para obter arquivos grandes de fabricação, use o kit extraído ou gere a distribuição local.

## A primeira bancada

1. Confira os componentes comprados. As cotas de interfaces comerciais são provisórias. Confira os dois cupons da [mesa 00](IMPRESSAO.md) antes de fatiar as demais. A área útil considerada é de 220 × 220 mm.
2. Imprima os [gabaritos A4](gabaritos-s1.pdf) a 100%. Confira a régua de 100 mm. Registre as medidas e massas reais em uma cópia da [planilha de bancada](bancada-s1.csv).
3. Monte sem a hélice H1 e sem ligar as baterias. Confira pivôs, curso, retenções e folgas. Verifique o equilíbrio estático, em seguida o equilíbrio dinâmico em bancada com contenção adequada. A geometria da tripá no STEP serve para conferir o espaço ocupado pela hélice comercial.
4. Revise a [elétrica](ELETRICA.md), a pinagem específica dos módulos recebidos e o desligamento de emergência. Os esquemas, as sete placas do KiCad e as tabelas de ligações são para revisão. Falta ensaiar as placas, o rádio e o firmware em bancada.
5. Confronte medições e hipóteses no modelo antes de qualquer teste rotativo. Um resultado aprovado no simulador não garante integridade estrutural ou estabilidade da montagem real.

## Onde mudar o projeto

| Tema | Entradas e arquivos derivados |
|---|---|
| Corpos e junta | `assembly.py`, `hub.py`, `payload.py`, `legs.py`. X aponta para a ponta, Y para o bordo de ataque e Z para cima. CAD em mm, massas em g. |
| Asa e propulsão | `wing.py`, `propulsion.py`, `balance.py`. A posição de equilíbrio muda com o motor. `apc.py` reduz as curvas e a geometria publicadas pela [APC](https://www.apcprop.com/performance-data-new/). |
| Fabricação | `fabricate.py`, `weigh.py`, `plates.py`, `check_plates.py`, `plate_map.py`, `jigs.py` e `drawings.py`. O fatiamento por peça alimenta a massa. A soma das mesas inclui suporte. |
| Validação geométrica | `checks.py`, `sweeps.py`. Interseções estáticas e afastamento em ângulos discretos. `records/clearance-*.csv` informa o par e a posição. Não cobre todas as tolerâncias, cabos, flexão e movimento contínuo. |
| Pesagens | `travel.py` verifica a travessa e a bandeja. `properties.py` exporta os grupos para `lab/dimensions.h`, lidos por `lab/balance.h`. O inspetor e o simulador compartilham `lab/weigh.js` e o mesmo binário WebAssembly. |
| Voo | `properties.py`, `meshes.py`, `airframe.py` e `profile.py` geram massas, dimensões em SI, malhas e perfis do laboratório. `lab/s1-tuning.json` é a fonte dos ganhos. |
| Elétrica | `wiring.py` define a pinagem. `schematics.py` compara o esquema extraído pelo KiCad às redes previstas. `harness.py` confere a conectividade dos grupos. `electrical_test.py` gera ensaios de alimentação. `lands.py`, `board.py` e `adapters.py` definem ilhas, posicionamento e trilhas. `cards.py` valida o conjunto. `bom.py` cruza códigos e padrões de solda da lista de compras com todas as referências. |
| Ensaios | `lab/s1_trials.py`, `lab/qualification.py`, `records/campaign.json`, `records/qualification.json` e `loads.py`. O CSV de D11 preserva a curva de uma haste do estudo original. Trocar o pé exige recalcular essa curva e atualizar `lab/gear.h`. |
| Interface | Edite os modelos, estilos e scripts locais. `viewer.py` e `handbook.py` geram as páginas independentes na raiz. A busca elétrica entende códigos de peça, rede, pino e referência completa. |

As bases em `records/` são de engenharia e simulação. As medições de cada protótipo físico devem ficar separadas. Distinguir a revisão de cada peça, a massa limpa, a quantidade e a origem da estimativa ajuda a recalcular o equilíbrio.

## Reprodução a partir da raiz

Para refazer só o HTML, basta Python 3. O repositório já contém os dados calculados e o WebAssembly.

```bash
python3 hardware/s1/viewer.py
python3 hardware/s1/handbook.py
python3 lab/site.py
```

Para reconstruir os arquivos de fabricação e os ensaios, use Python 3.12 em ambiente próprio. A referência usa PrusaSlicer 2.9.4, KiCad CLI 9.0.8, ngspice 45.2, g++ com OpenMP e Node.js. As variáveis `SLICER`, `KICAD_CLI` e `NGSPICE` permitem apontar para executáveis fora do PATH. Para preencher os planos de cobre, `fill.py` usa o módulo `pcbnew` do KiCad 9 no Python do sistema. Configure `KICAD_PYTHON` se o interpretador que tem esse módulo não for `/usr/bin/python3`. O ambiente da campanha antiga do Sâmara 02 tem suas próprias versões. Use outro diretório para ele.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r hardware/s1/requirements.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=8
export S1_BOARD="$PWD/hardware/s1/build"
export ZIG_PYTHON="$VIRTUAL_ENV/bin/python"
cd hardware/s1
python fabricate.py
python weigh.py
python plates.py
python check_plates.py
cp "$S1_BOARD/mesas/fatiamento.csv" records/plates.csv
python plate_map.py
python model.py
python travel.py
python drawings.py
python wiring.py
python schematics.py
python harness.py
python cards.py

cd ../../lab
python fields.py
g++ -std=c++17 -O3 -ffp-contract=off -fopenmp -o batch batch.cpp
python s1_trials.py
python bench.py
python qualification.py
bash wasm.sh
node check.cjs

cd ../hardware/s1
python loads.py
python electrical_test.py
python viewer.py
python handbook.py
cd ../..
python lab/site.py
python lab/package.py --sync-drawings
```

O último comando sincroniza as folhas e os circuitos, monta `$S1_BOARD/site/` e gera os pacotes com manifesto SHA-256. Use somente o diretório de distribuição para servir a página. O pacote completo inclui STEP dos dois motores, mesas 3MF, STL, PDF, KiCad, CSV, código e páginas offline. A opção `--output` muda o destino. Sem `--sync-drawings`, o pacote reutiliza o PDF e os projetos elétricos já guardados no repositório.

A geometria da APC e as tabelas reduzidas já estão incluídas. Somente para atualizar as referências, execute `python apc.py` dentro desta pasta antes da reconstrução. A operação acessa o fabricante. Verifique as fontes e hashes em `records/apc.json`.

## Pesos medidos e ajuste antes da furação

Abra [a balança](https://dyegomaas.github.io/samara-monocopter/projeto.html#calibrate) e selecione a versão. A ordem dos seis valores é M1 com campana, H1 sem porca, asa completa com eixo, BT1, ESC com seus cabos e S1. Em **Pilotar** e **Simular missão**, o parâmetro `balanca` registra centigramas inteiros separados por hífens. Cada campo mantido na leitura de referência usa a massa original sem arredondamento. A URL pode ser reaberta offline no mesmo diretório. As páginas não enviam pesagens para um serviço de análise.

O motor nativo recebe as substituições em kg em `massM1`, `massH1`, `massWing`, `massBT1`, `massESC` e `massS1`. Zero preserva a estimativa. O cálculo conserva a distribuição de massa interna de cada grupo. Resolve o deslocamento da travessa pelo primeiro momento em X e o da bateria pelo momento em Y, incluindo o movimento em Z sobre a travessa inclinada. Propaga o deslocamento e a variação de massa para o tensor de inércia, o eixo da tripá e o passo da asa. A forma, as características elétricas, os cabos e os furos do arquivo STEP permanecem os originais.

A faixa aceita é de −72 a −52 mm em X e de 67 a 103 mm na estação da bateria. As tabelas [RS](records/travel-rs.csv) e [MT](records/travel-mt.csv) registram 21 posições de travessa, 777 combinações com a bateria e o giro do trem e do módulo nas extremidades. Coordenadas em mm para as translações e em graus para os giros. O ponto mais apertado é o da sela T1/T2 com C1, com 0,5 mm. Confira a montagem com a peça física antes de marcar os furos. O cálculo desconsidera a pequena migração da massa removida pela broca.

### Gabarito sob medida

Na balança, abra **Gabarito A4 com as marcas desta montagem**. A página mostra os dois lados de T01 e as distâncias no braço D01. **Imprimir A4** abre a impressão do navegador. **Salvar SVG** guarda o desenho vetorial em milímetros e as seis massas usadas. As marcas desaparecem se as medidas extrapolarem o curso. Use tamanho real, paisagem, sem cabeçalhos ou margens. Meça a régua de 100 mm.

- O braço D01 começa em X = −200 mm. A distância de T08 à ponta do motor é 200 mm mais o X da travessa.
- A estação de T08 no interior de T01 é +22 mm. Nas faces, a inclinação desloca a marca em ±4 × tan(−7,25°). São +21,49 mm na superior e +22,51 mm na inferior. T09 é perpendicular à face. Mantenha a bateria do lado positivo ao virar o tubo.
- A folha 1 do PDF e os furos dos STEP usam as massas de referência. Marque os tubos só depois de conferir o equilíbrio a seco. Retire baterias e eletrônica antes da furação.

## Como interpretar os números

O caso nominal começa no chão, avança a 1,5 m/s, recebe uma rajada de 1 m/s durante a varredura da câmera, freia e pousa. A velocidade tem média móvel e os picos de aceleração e frenagem usam diferenças em 250 ms. O passo do integrador é de 1 ms. Compare as séries de 0,5 e 0,25 ms em `records/trials.csv`.

A campanha de 2.358 casos inclui 1.024 sorteios por motor na semente 391617. A validação repete os dois controles com esses sorteios e outros 1.024 por motor, semente 105809. Os parâmetros são pareados. As 8.192 linhas de `records/qualification.csv` se sobrepõem à campanha. O controlador conhece apenas os valores nominais do projeto. Os desvios sorteados afetam a aeronave, e o piloto só os percebe pelos sensores. O caso 417 usa o índice a partir de zero. O RS esgotou o curso aos 15,14 s, durante o pouso. A reprodução no navegador recalcula o movimento com a mesma semente.

Os 414 pontos de `bench.csv` variam o peso da asa, a massa de BT1, a rotação do N20, o torque do passo, a tensão e o atraso com ou sem previsão correta. As 43 posições fora do curso estão marcadas como `excluded`, sem voo. Em `time_steps.csv`, as 300 linhas incluem os mesmos 100 casos de atraso em três passos. O RS em 11 e 12 ms sem compensação adicional passa só no passo de 1 ms. Nos atrasos de 19 e 20 ms, a causa da falha desse motor varia, mas a missão falha em todos os passos. O simulador do navegador mantém 1 ms para permitir interação. Na repetição do caso instável do RS a 24 ms sem compensação adicional, o erro máximo de mira da manobra diferiu em cerca de 0,00011° entre Chromium e o lote nativo. Nos dois, a missão termina sem pouso válido.

Uma coluna vazia ou indicador negativo pode significar que uma etapa não ocorreu, por exemplo uma parada não observada. Confira `status`, `end` e as janelas da missão antes de comparar métricas. P95 considera apenas missões concluídas. Mostre as interrupções em separado.
