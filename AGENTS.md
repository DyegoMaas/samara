# Sâmara

Simulador experimental de um monocóptero. O objetivo é comparar projetos e reproduzir manobras. Diferencie sempre as hipóteses do modelo, os resultados simulados e as medições de bancada.

## Onde trabalhar

- Edite as fontes em `lab/`. `plant.h` descreve a dinâmica, `pilot.h` o controle e `tests.h` os cenários.
- O lote nativo e o navegador compartilham o motor C++. Mantenha a ordem da telemetria em `web.cpp` e `engine.js` compatível.
- `protocol.py` e `longtest.py` geram os ensaios em `lab/runs/`. `robust.py` define os critérios de aprovação. Preserve parâmetros, unidades e sementes ao comparar versões.
- Escreva código e comentários em inglês. Interface, documentação e mensagens de PR em português.

## Fluxo de prototipagem

- Para atualizar o HTML, rode `python3 lab/site.py` na raiz. Abra `index.html` localmente e confira o comportamento alterado. Preserve a operação offline e os controles por toque e teclado.
- Ao mudar o motor, consulte a seção de reprodução do README. Em `lab/`, `bash wasm.sh` recompila o WebAssembly e `node check.cjs` compara o resultado com os casos de referência.
- Versione as saídas correspondentes às mudanças. A campanha completa substitui os CSV e só é necessária quando o experimento a exige. As rodadas anteriores ficam em `history/` no repositório.
- Mantenha as credenciais, ambientes virtuais e distribuições locais fora do Git. O projeto é privado. Publicação pública e merge dependem do responsável.
