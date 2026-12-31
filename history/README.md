# Histórico dos experimentos

Para pilotar, abra o [simulador atual](https://dyegomaas.github.io/samara-monocopter/). Para consultar seus resultados, use [lab/runs](../lab/runs/).

Esta pasta preserva as etapas de ajuste e as versões intermediárias do Sâmara. O [inventário](inventario.csv) identifica os 178 CSV, com número de registros e SHA-256 de cada arquivo original. Há 262.580 linhas de dados, incluindo repetições de manobras com versões diferentes do modelo. Elas ficam fora das contagens de validação da versão atual.

| Arquivo | Tabelas | Registros |
|---|---:|---:|
| [ajustes.zip](ajustes.zip) | 76 | 124.389 |
| [first.zip](first.zip) | 16 | 17.779 |
| [simple.zip](simple.zip) | 17 | 30.067 |
| [loadedOld.zip](loadedOld.zip) | 19 | 25.143 |
| [held42.zip](held42.zip) | 22 | 27.969 |
| [anterior.zip](anterior.zip) | 28 | 37.233 |

O [arquivo de fontes](fontes.zip) guarda a primeira página em `inicio/samara.html`, os estudos de geometria e controle, os gráficos e os estados intermediários da interface. Os nomes das pastas preservam as etapas de trabalho. Os scripts podem depender de estados intermediários do motor. Para reproduzir a campanha atual, siga o [roteiro do Sâmara 02](../docs/samara-02.md#reprodução-da-campanha-do-sâmara-02).

A [captura da queda](../docs/imagens/queda.png) mostra uma [versão anterior](../anterior.html) do simulador.

Extraia cada rodada em uma pasta separada. Há arquivos com o mesmo nome e colunas diferentes. Por exemplo, as tabelas de `anterior.zip` têm o mesmo número de registros da campanha atual, mas ainda não incluem o parâmetro `pitchDown`.
