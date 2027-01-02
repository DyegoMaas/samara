# Sâmara

Simulador experimental de um monocóptero. O objetivo é comparar projetos e reproduzir manobras. Diferencie sempre as hipóteses do modelo, os resultados simulados e as medições de bancada.

## Onde trabalhar

- Edite as fontes em `lab/`. `plant.h` descreve a dinâmica, `pilot.h` o controle e `tests.h` os cenários.
- O S1 usa a montagem em `hardware/s1/`. Siga o README dessa pasta para recalcular pesos, perfis, esquemas e ensaios. O mesmo conjunto alimenta a página 3D e o motor. Preserve as unidades de cada tabela.
- A hélice S1-H1 nasce em `hardware/s1/design_prop.py`. `h1.py` exporta as seções para o CAD e a tabela `lab/h1.h` para o motor. Trocar a hélice exige refazer massas, ganhos e campanhas. Os coeficientes são previsões, sem ensaio.
- A campanha S1 usa `lab/s1_trials.py`. A comparação pareada em `lab/qualification.py` mantém o ajuste congelado na amostra independente. Se usar essa amostra para decidir novos ganhos, declare-a como seleção e reserve outra semente.
- O lote nativo e o navegador compartilham o motor C++. Mantenha a ordem da telemetria em `web.cpp` e `engine.js` compatível.
- No Sâmara 02, `protocol.py` e `longtest.py` geram os ensaios em `lab/runs/`. `robust.py` define os critérios de aprovação. Preserve parâmetros, unidades e sementes ao comparar versões.
- Escreva código e comentários em inglês. Interface, documentação e mensagens de PR em português.

## Fluxo de prototipagem

- Para atualizar o HTML, rode `python3 lab/site.py` na raiz. Abra `index.html` localmente e confira o comportamento alterado. Preserve a operação offline e os controles por toque e teclado.
- Ao verificar o HTML local com Playwright, o Chromium aceita o contexto offline. No WebKit, abra o arquivo com a configuração padrão e monitore requisições HTTP e HTTPS. Ativar o modo offline antes da navegação pode impedir até a leitura do disco.
- `lab/surface.js` desenha as vistas 3D em WebGL 2. Sem GPU, usa o rasterizador de `paint.cpp`. Ao mudar o desenho, confira os dois caminhos. `index.html?cpu` força o segundo.
- Ao mudar o motor, consulte a reprodução em `docs/samara-02.md`. Em `lab/`, `bash wasm.sh` recompila o WebAssembly e `node check.cjs` compara o resultado com os casos de referência.
- Para ensaios com o trem de pouso, veja `gear.h`. Após recompilar `batch`, `python3 ground.py` atualiza somente `ground.csv`. A campanha original continua com a geometria sem trem.
- Versione as saídas correspondentes às mudanças. A campanha completa substitui os CSV e só é necessária quando o experimento a exige. As rodadas anteriores ficam em `history/` no repositório.
- Mantenha as credenciais, ambientes virtuais e distribuições locais fora do Git. O repositório é público: nada de credenciais, caminhos locais ou imagens de terceiros sem licença. Credite dados externos em `TERCEIROS.md`. Publicação do site e merge dependem do responsável.

## Publicação do site

O GitHub Pages serve a branch `gh-pages`, que contém apenas a saída de `python3 lab/package.py`, com as páginas e os arquivos para baixar. O comando exige o CAD já gerado em `hardware/s1/build/`. Sem esses arquivos, os botões de download das páginas ficam quebrados.
