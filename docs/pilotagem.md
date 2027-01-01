# Como pilotar o simulador

## Abrir e decolar

Abra o [simulador publicado](https://dyegomaas.github.io/samara-monocopter/) ou o arquivo `index.html` após clonar o repositório ou extrair o ZIP. O simulador inclui os dados, o renderizador e o motor WebAssembly. Funciona sem servidor e não carrega bibliotecas pela rede. Os links de fontes levam aos sites dos autores. A versão anterior fica em `anterior.html`.

O simulador abre em **Voo livre · solo**, com a asa e a hélice paradas. Toque em **Decolar** ou pressione **I** e solte. O piloto procura manter o centro de massa a 1 m depois da partida. Pressione **L** ou toque em **Pousar** para descer e desacelerar a asa. Quando aparecer **No solo**, decole de novo. A posição, a orientação da câmera, o tempo e a energia consumida continuam do último pouso.

Para assistir sem pilotar, escolha **Dois pousos** e inicie. A linha do tempo permite rever o contato e a saída do solo. **Voo livre · no ar** inicia em equilíbrio a 1 m. A [manobra com rajada](imagens/manobra.png) e os demais ensaios da campanha original mantêm suas condições de partida.

Para comparar a impressão real com o modelo, abra a [balança da montagem 3D](https://dyegomaas.github.io/samara-monocopter/projeto.html#calibrate). Selecione primeiro o motor e informe os pesos que mediu. **Simular missão** repete o percurso com a nova distribuição de massa. **Pilotar** abre no chão. A vista 3D acompanha o suporte do motor e a bateria. **Restaurar** no painel de ajustes recupera as estimativas de fábrica.

![Missão do S1 durante o giro da câmera](imagens/s1.png)

## Controles

Arraste o [disco de voo](imagens/s1-celular.png) para deslocar o drone e o disco de câmera para girar ou inclinar a câmera. Use os dois ao mesmo tempo. O primeiro décimo do curso é neutro. A partir daí, a velocidade pedida aumenta até o limite configurado. Segure **Subir** ou **Descer** para mudar de altura. Ao soltar os controles, a assistência de voo freia o drone e o gimbal mantém a mira.

No seletor de direção, **Câmera** faz o avanço acompanhar o rumo da mira. **Norte** mantém o avanço voltado para o norte. Toque no ícone de ampliar no canto da câmera para pilotar pela imagem. Na horizontal, os dois discos ficam nos cantos inferiores.

**3ª pessoa** acompanha o centro de massa por trás, com o horizonte nivelado. O azimute segue a mira comandada ou o norte, conforme a referência escolhida. **A bordo** usa a posição e a orientação da lente física, inclusive o atraso do gimbal. Em alguns ângulos, as hastes entram na imagem. **V** alterna entre essas vistas sem mudar a simulação.

Com teclado, use **WASD** para voar, **I/K** para subir e descer e as **setas** para mirar. **L** interrompe a partida, inicia o pouso ou comanda a arremetida durante a aproximação. **Espaço** inicia ou pausa e **R** reinicia. O controle **Rastro** mostra o percurso e o sentido do giro da ponta.

Na descida manual com **K** ou **Descer**, o piloto assistido começa a frear o avanço quando a folga do trem cai abaixo de 35 cm. Enquanto a velocidade horizontal estimada passa de 0,35 m/s, o piloto pede velocidade vertical zero. Ao soltar o comando de descida, você retoma o controle horizontal. Com **L**, a frenagem começa assim que você pede o pouso.

Durante um ensaio, tocar em um disco assume o voo manual. O controle da câmera também reativa a estabilização da guinada. Pausar, mudar a orientação da tela ou sair do simulador solta os comandos ativos.

## Limites da câmera e exportação

No S1, a elevação comandada vai de −60° a +40°. A junta de elevação aceita até ±82° para compensar a inclinação. A de rolagem aceita ±18°. O comando de guinada é contínuo. O ensaio “Comandos combinados” usa os sinais em `lab/controls.json`. No Sâmara 02, os batentes de elevação são −130° e +110° em relação ao suporte. A rolagem é limitada a ±65°. O botão de download funciona na versão servida com o ZIP. A cópia local já inclui os mesmos dados. Os arquivos em `lab/runs/` usam ponto como separador decimal e vírgula entre colunas. A exportação do navegador usa vírgula decimal e ponto e vírgula entre colunas.

## O que testar primeiro

1. Selecione “Missão · ida e pouso” no S1 ou “Manobra completa” no Sâmara 02. Observe a lente girar enquanto o piloto segue para norte, enfrenta vento e freia. Selecione o gráfico de erro da câmera.
2. Rode “Guinada livre em manobra”. O motor de guinada fica sem torque de 1 a 4 s. A junta ainda tem atrito e transmite reação. Elevação, rolagem e controle de voo continuam ativos. O tempo de recuperação exige mira e horizonte dentro de 1° por 0,5 s consecutivo.
3. Em “Arrancada e freada”, compare os perfis na aba Ensaios com a mesma velocidade. Em “Inversão de rumo”, o comando muda diretamente para o sentido contrário aos 4 s. O tempo até cruzar zero difere do tempo até permanecer parado.
4. No voo livre, use WASD, I/K e as setas. Na referência Câmera, W segue o azimute comandado com a guinada ativa e o azimute real com a guinada livre. No modo Norte, W segue +Y e D segue +X. O botão Campo mostra o percurso visto de cima. Ao assumir um ensaio, o piloto cancela as forças programadas e preserva o movimento que a aeronave já adquiriu.
5. Consulte as células de velocidade e de geometria. Em “Onde o controle falhou”, reproduza a falta de torque no passo, a falta de velocidade na junta e o maior desvio lateral em um caso extremo.
