# Projeto de bancada · Sâmara S1

Montagem em CAD e arquivos de impressão do S1. As massas, dimensões e malhas geradas aqui também são gravadas em `lab/` para o simulador, que ainda usa a geometria do Sâmara 02. Gere os STEP, STL e 3MF localmente com o roteiro abaixo.

## A primeira bancada

1. Confira os componentes comprados. As cotas de interfaces comerciais são provisórias. Confira os dois cupons da [mesa 00](IMPRESSAO.md) antes de fatiar as demais. A área útil considerada é de 220 × 220 mm.
2. Imprima os [gabaritos A4](gabaritos-s1.pdf) a 100%. Confira a régua de 100 mm. Registre as medidas e massas reais.
3. Monte sem a hélice H1 e sem ligar as baterias. Confira pivôs, curso, retenções e folgas. Verifique o equilíbrio estático, em seguida o equilíbrio dinâmico em bancada com contenção adequada. A geometria da tripá no STEP serve para conferir o espaço ocupado pela hélice comercial.
4. Confronte medições e hipóteses no modelo antes de qualquer teste rotativo. O CAD não garante integridade estrutural ou estabilidade da montagem real.

## Onde mudar o projeto

| Tema | Entradas e arquivos derivados |
|---|---|
| Corpos e junta | `assembly.py`, `hub.py`, `payload.py`, `legs.py`. X aponta para a ponta, Y para o bordo de ataque e Z para cima. CAD em mm, massas em g. |
| Asa e propulsão | `wing.py`, `propulsion.py`, `balance.py`. A posição de equilíbrio muda com o motor. `apc.py` reduz as curvas e a geometria publicadas pela [APC](https://www.apcprop.com/performance-data-new/). |
| Fabricação | `fabricate.py`, `weigh.py`, `plates.py`, `check_plates.py`, `plate_map.py`, `jigs.py` e `drawings.py`. O fatiamento por peça alimenta a massa. A soma das mesas inclui suporte. |
| Validação geométrica | `checks.py`, `sweeps.py`. Interseções estáticas e afastamento em ângulos discretos. `records/clearance-*.csv` informa o par e a posição. Não cobre todas as tolerâncias, cabos, flexão e movimento contínuo. |
| Pesagens | `travel.py` verifica o curso da travessa e da bandeja. `properties.py` exporta os grupos para `lab/dimensions.h`. |
| Dados para o voo | `properties.py`, `meshes.py`, `airframe.py` e `profile.py` geram massas, dimensões em SI, malhas e perfis em `lab/`. `lab/s1-tuning.json` guarda os ganhos do controle. |

As bases em `records/` são de engenharia. As medições de cada protótipo físico devem ficar separadas. Distinguir a revisão de cada peça, a massa limpa, a quantidade e a origem da estimativa ajuda a recalcular o equilíbrio.

## Reprodução a partir da raiz

Use Python 3.12 em ambiente próprio e PrusaSlicer 2.9.4. A variável `SLICER` permite apontar para um executável fora do PATH.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r hardware/s1/requirements.txt
export OPENBLAS_NUM_THREADS=1
export S1_BOARD="$PWD/hardware/s1/build"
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
```

Os STEP, STL e 3MF ficam em `$S1_BOARD`. O roteiro atualiza as tabelas em `records/` e os dados em `lab/`. A folha A4 sai em `$S1_BOARD/output/pdf/`.

A geometria da APC e as tabelas reduzidas já estão incluídas. Somente para atualizar as referências, execute `python apc.py` dentro desta pasta antes da reconstrução. A operação acessa o fabricante. Verifique as fontes e hashes em `records/apc.json`.

## Ajuste antes da furação

A travessa pode ir de −72 a −52 mm em X e a estação da bateria de 67 a 103 mm. As tabelas [RS](records/travel-rs.csv) e [MT](records/travel-mt.csv) registram 21 posições de travessa, 777 combinações com a bateria e o giro do trem e do módulo nas extremidades. Coordenadas em mm para as translações e em graus para os giros. O ponto mais apertado é o da sela T1/T2 com C1, com 0,5 mm. Confira a montagem com a peça física antes de marcar os furos.

- O braço D01 começa em X = −200 mm. A distância de T08 à ponta do motor é 200 mm mais o X da travessa.
- A estação de T08 no interior de T01 é +22 mm. Nas faces, a inclinação desloca a marca em ±4 × tan(−7,25°). São +21,49 mm na superior e +22,51 mm na inferior. T09 é perpendicular à face. Mantenha a bateria do lado positivo ao virar o tubo.
- A folha 1 do PDF e os furos dos STEP usam as massas de referência. Marque os tubos só depois de conferir o equilíbrio a seco. Retire baterias e eletrônica antes da furação.
