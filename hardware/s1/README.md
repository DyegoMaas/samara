# Projeto de bancada · Sâmara S1

O [manual](https://dyegomaas.github.io/samara-monocopter/manual.html) reúne montagem, fornecedores, pesos, esquemas, critérios de ensaio e pontos em aberto. A [vista 3D](https://dyegomaas.github.io/samara-monocopter/projeto.html) permite abrir o conjunto, selecionar uma peça e mover a asa e o gimbal. O [simulador](https://dyegomaas.github.io/samara-monocopter/) compartilha a geometria e os perfis. As três páginas funcionam sem internet: no kit e no repositório, abra `manual.html`, `projeto.html` e `index.html` na raiz. Para obter arquivos grandes de fabricação, use o kit extraído ou gere a distribuição local.

## A primeira bancada

1. Confira os componentes comprados. As cotas de interfaces comerciais são provisórias. Confira os dois cupons da [mesa 00](IMPRESSAO.md) antes de fatiar as demais. A área útil considerada é de 220 × 220 mm.
2. Imprima os [gabaritos A4](gabaritos-s1.pdf) a 100%. Confira a régua de 100 mm. Registre as medidas e massas reais em uma cópia da [planilha de bancada](bancada-s1.csv).
3. Monte sem a hélice H1 e sem ligar as baterias. Confira pivôs, curso, retenções e folgas. Verifique o equilíbrio estático, em seguida o equilíbrio dinâmico em bancada com contenção adequada. A hélice S1-H1 é experimental e nunca girou em bancada. Encomende em PA12 por SLS ou MJF e ensaie a unidade sozinha, atrás de contenção, antes de montá-la na aeronave.
4. Revise a [elétrica](ELETRICA.md), a pinagem específica dos módulos recebidos e o desligamento de emergência. Os esquemas, as sete placas do KiCad e as tabelas de ligações são para revisão. Falta ensaiar as placas, o rádio e o firmware em bancada.
5. Confronte medições e hipóteses no modelo antes de qualquer teste rotativo. Um resultado aprovado no simulador não garante integridade estrutural ou estabilidade da montagem real.

## Onde mudar o projeto

| Tema | Entradas e arquivos derivados |
|---|---|
| Corpos e junta | `assembly.py`, `hub.py`, `payload.py`, `legs.py`. X aponta para a ponta, Y para o bordo de ataque e Z para cima. CAD em mm, massas em g. |
| Asa e propulsão | `wing.py`, `propulsion.py`, `balance.py`. A posição de equilíbrio muda com o motor. `foil.py` gera as polares, `bemt.py` calcula empuxo e torque, `blade.py` estima massa e tensões, `design_prop.py` busca a forma da S1-H1 e `h1.py` exporta seções e tabela. O método está em [propulsão](../../docs/propulsao.md#hélice-s1-h1). |
| Fabricação | `fabricate.py`, `weigh.py`, `plates.py`, `check_plates.py`, `plate_map.py`, `jigs.py` e `drawings.py`. O fatiamento por peça alimenta a massa. A soma das mesas inclui suporte. |
| Validação geométrica | `checks.py`, `sweeps.py`. Interseções estáticas e afastamento em ângulos discretos. `records/clearance-*.csv` informa o par e a posição. Não cobre todas as tolerâncias, cabos, flexão e movimento contínuo. |
| Pesagens | `travel.py` verifica o curso do motor no braço e da bateria na lança. `properties.py` exporta os grupos para `lab/dimensions.h`, lidos por `lab/balance.h`. O inspetor e o simulador compartilham `lab/weigh.js` e o mesmo binário WebAssembly. |
| Voo | `properties.py`, `meshes.py`, `airframe.py` e `profile.py` geram massas, dimensões em SI, malhas e perfis do laboratório. `lab/s1-tuning.json` é a fonte dos ganhos. |
| Elétrica | `wiring.py` define a pinagem. `schematics.py` compara o esquema extraído pelo KiCad às redes previstas. `harness.py` confere a conectividade dos grupos. `electrical_test.py` gera ensaios de alimentação. `lands.py`, `board.py` e `adapters.py` definem ilhas, posicionamento e trilhas. `cards.py` valida o conjunto. `bom.py` cruza códigos e padrões de solda da lista de compras com todas as referências. |
| Ensaios | `lab/s1_trials.py`, `lab/qualification.py`, `records/campaign.json`, `records/qualification.json` e `loads.py`. `legs.py` calcula a curva de carga do pé em `records/gear.csv`. Mudar o trem exige recalcular essa curva e atualizar `lab/gear.h`. |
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
python h1.py
python legs.py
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

`h1.py` refaz `records/h1.json` e `lab/h1.h` a partir da forma guardada em `records/h1-design.json`. As polares também já estão em `records/polars.npz`. Para projetar outra hélice, execute antes `python foil.py`, se mudar o perfil, e `python design_prop.py`. A busca usa todos os núcleos e semente fixa, e substitui `h1-design.json`. Uma hélice nova muda massa, inércia e empuxo, portanto exige repetir a sequência inteira.

O CAD fixa a asa 9° para cima (`CONE`) e o braço do motor 4° para baixo (`DROOP`) em `kit.py`. Com esses ângulos, a sustentação e as cargas da rotação se equilibram no pairado com o eixo quase vertical. No voo simulado de 60 s, a inclinação máxima fica em 1,9° no RS e 1,7° no MT. Mudar a massa ou a hélice pede reavaliar os dois ângulos.

## Pesos medidos e ajuste antes da furação

Abra [a balança](https://dyegomaas.github.io/samara-monocopter/projeto.html#calibrate) e selecione a versão. A ordem dos seis valores é M1 com campana, H1 sem porca, asa completa com eixo, BT1, ESC com seus cabos e S1. Em **Pilotar** e **Simular missão**, o parâmetro `balanca` registra centigramas inteiros separados por hífens. Cada campo mantido na leitura de referência usa a massa original sem arredondamento. A URL pode ser reaberta offline no mesmo diretório. As páginas não enviam pesagens para um serviço de análise.

O motor nativo recebe as substituições em kg em `massM1`, `massH1`, `massWing`, `massBT1`, `massESC` e `massS1`. Zero preserva a estimativa. O cálculo conserva a distribuição de massa interna de cada grupo. Resolve o deslocamento do motor no braço pelo primeiro momento em X e o da bateria na lança pelo momento em Y. Propaga o deslocamento e a variação de massa para o tensor de inércia, o eixo da hélice e o passo da asa. A forma, as características elétricas, os cabos e os furos do arquivo STEP permanecem os originais.

A faixa aceita é de ±20 mm para o motor, em torno da posição nominal no braço, e de 86 a 116 mm para o centro da bateria, a partir do eixo de guinada. As tabelas [RS](records/travel-rs.csv) e [MT](records/travel-mt.csv) registram 41 posições do motor, 31 da bateria e o giro do trem e do módulo nas extremidades. Coordenadas em mm para as translações e em graus para os giros. A menor distância entre o berço e o núcleo é de 26 mm. Confira a montagem com a peça física antes de marcar os furos. O cálculo desconsidera a pequena migração da massa removida pela broca.

### Gabarito sob medida

Na balança, abra **Gabarito A4 com as marcas desta montagem**. A página mostra o braço D01, em duas tiras, e a lança T01. **Imprimir A4** abre a impressão do navegador. **Salvar SVG** guarda o desenho vetorial em milímetros e as seis massas usadas. As marcas desaparecem se as medidas extrapolarem o curso. Use tamanho real, paisagem, sem cabeçalhos ou margens. Meça a régua de 100 mm.

- O braço D01 é medido a partir da ponta do núcleo, em X = −9 mm antes da inclinação de 4°. Os dois C02 ficam a 7 e 22 mm. D03 fica a 249,90 mm no RS e 269,24 mm no MT com as massas de referência.
- Cole uma bucha de madeira de Ø8,9 × 8 mm dentro do tubo em cada posição de parafuso antes de furar. Ela impede que o aperto esmague a parede de 0,5 mm.
- D01 sai do corte com 20 mm de sobra. Corte 13 mm além de D03, depois de fixar o parafuso.
- A lança T01 começa a 11 mm do eixo de guinada. T09 fica 22 mm antes do centro da bateria e atravessa o tubo na horizontal, de lado a lado.
- A folha 1 do PDF e os furos dos STEP usam as massas de referência. Marque D03 e T09 só depois de conferir o equilíbrio a seco. Retire baterias e eletrônica antes da furação.

## Como interpretar os números

O caso nominal começa no chão, avança a 1,5 m/s, recebe uma rajada de 1 m/s durante a varredura da câmera, freia e pousa. A velocidade tem média móvel e os picos de aceleração e frenagem usam diferenças em 250 ms. O passo do integrador é de 1 ms. Compare as séries de 0,5 e 0,25 ms em `records/trials.csv`.

A campanha de 2.358 casos inclui 1.024 sorteios por motor na semente 391617. A validação repete os dois controles com esses sorteios e outros 1.024 por motor, semente 105809. Os parâmetros são pareados. As 8.192 linhas de `records/qualification.csv` se sobrepõem à campanha. O controlador conhece apenas os valores nominais do projeto. Os desvios sorteados afetam a aeronave, e o piloto só os percebe pelos sensores. Os dois motores cumpriram todas as metas nos 1.024 sorteios das duas amostras. A semente de validação já tinha sido usada antes da última revisão da hélice e das fixações. Os ganhos ficaram congelados desde então, sem ajuste sobre ela.

Os 430 pontos de `bench.csv` variam o peso da asa, a massa de BT1, a rotação do N20, o torque do passo, a tensão e o atraso com ou sem previsão correta. As 69 posições fora do curso estão marcadas como `excluded`, sem voo. Em `time_steps.csv`, as 300 linhas incluem os mesmos 100 casos de atraso em três passos. Sem compensação adicional, os dois motores passam até 14 ms nos três passos. Com o atraso informado, passam até 18 ms nos três. Aos 19 ms, o RS falha nos três passos e o MT falha nos dois menores. O simulador do navegador mantém 1 ms para permitir interação.

Uma coluna vazia ou indicador negativo pode significar que uma etapa não ocorreu, por exemplo uma parada não observada. Confira `status`, `end` e as janelas da missão antes de comparar métricas. P95 considera apenas missões concluídas. Mostre as interrupções em separado.
