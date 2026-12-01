# ⚠️ EXPERIMENTO 3D — não é o site oficial

Esta branch (`experimento/3d`) testa um visual novo, escuro e com uma cena 3D isométrica na
capa, inspirado numa referência escolhida pelo dono do projeto. **Não fazer merge na `main`**
sem decisão explícita dele. O site oficial continua na `main`, intacto.

## O que muda (só visual)

- Escuro por padrão (o botão de sol/lua ainda troca para o claro).
- Faixa vermelha no topo com o slogan; botões em pílula.
- **A Início é SÓ a interface, cobrindo 100% da tela** (sem rolagem no computador): a cena
  fica atrás da faixa e do topo (transparente), a grade do chão vai até as bordas e a escala
  acompanha a janela. Toda a navegação parte dela: clicar numa peça dá **zoom** e abre a
  página; a **estrela do centro leva a Quem somos**. Saíram da Início o "Nosso diferencial",
  a faixa de números, os tópicos e a chamada final; o rodapé vira uma linha discreta no canto
  (Privacidade, Instagram, Entrar, crédito). No celular a Início rola (cena em cima, texto
  embaixo). Os testes da Início oficial ficam **pulados** nesta branch (lista no `conftest.py`).
- **O site inteiro no mesmo estilo**:
  - cabeçalho de cada página escuro, com uma **peça isométrica** ao lado do título (com foto,
    a foto vira o topo da peça; sem foto, topo vinho com a estrela oficial);
  - cartões (temas, formas de participar, valores, pilares, snifim, tópicos…) **inclinam em 3D**
    com o mouse;
  - seções e cartões **entram com movimento** ao rolar;
  - **transição suave entre páginas** (Chrome/Edge; nos outros a troca é normal);
  - rodapé escuro com uma linha vermelha acesa.
- **Composição como a referência** (rodada 4): no meio da altura, à esquerda, a **logo 3D**
  (o arquivo oficial `semel-branco.png` empilhado em 10 camadas, girando devagar; nada
  redesenhado — se não agradar, a alternativa é um modelo 3D novo, que precisa do ok do
  movimento), "Habonim Dror Brasil", a descrição e **um botão** (Encontre seu snif). A cena
  fica centralizada na metade direita, com mais zoom. **Profundidade**: caixas e placas
  flutuam acima do chão com linhas pontilhadas descendo dos cantos; "portas" no topo das
  caixas; trilhas de circuito e pinos nas camadas da peça central.
- **3D de verdade (rodada 6)**: a cena da Início agora é **WebGL (Three.js 0.170.0)**, com
  sólidos, luz, sombras no chão e brilho (bloom). Arquivo: `static/js/cena-3d.js`. A Three.js
  fica **dentro do projeto** (`static/vendor/three/`, licença MIT), sem CDN (LGPD).
  - **Logo 3D**: o arquivo oficial `semel-branco.png` foi **vetorizado automaticamente**
    (potrace) em `static/experimento-3d/semel-vetor.svg` e **extrudado** (espessura + chanfro).
    Não foi redesenhado à mão. Aparece na peça central e ao lado do nome.
  - Passar o mouse levanta a peça e acende o contorno em vermelho; clicar dá zoom e abre a
    página; a cena segue o mouse de leve; arcos giram; peças caem e assentam ao abrir.
  - Sem WebGL (ou se algo falhar), fica a cena em CSS abaixo, como reserva.
  - Para ver erros na própria página: abrir com `?debug3d` no endereço (e `window.__x3dTempos`
    no console mostra quanto cada etapa levou).
  - **Desempenho e qualidade (rodada 8)**: a geometria da logo é calculada uma vez só e com
    malha leve (12 divisões por curva; antes 48, que travava a página); os arquivos 3D são
    pré-carregados em paralelo (`modulepreload`); a cena desenha em 1,5x (supersampling) com
    MSAA; contornos e tracejados são linhas grossas antisserrilhadas (`LineSegments2`);
    rótulos em 2x; tons `Neutral` (cores fiéis); brilho do chão com dithering (sem anéis).
    Em produção, o WhiteNoise comprime a Three.js (~4x menor que no servidor de testes).
  - **Letras em 3D** (rodada 9): os nomes das peças e os números das pílulas são texto
    extrudado (fonte Noto Sans Bold, OFL, só as letras usadas: `noto-sans-bold.typeface.json`).
  - **Leve para notebook** (rodada 10): 30 quadros/s com o mouse na cena, 10 quando ninguém
    mexe há 6 s, 60 só durante o zoom do clique; sombras recalculadas só quando algo se move;
    nos primeiros quadros a cena mede a máquina e, se ela não passa de ~40 quadros/s, desliga
    o brilho e a resolução extra (`window.__x3dQualidade` mostra a decisão).
  - **Enquadramento automático**: a cena é medida peça por peça e encaixada, com o maior zoom
    que couber, na área livre à direita do texto (entre o menu e o rodapé). Preenche o lado
    direito em qualquer tamanho de tela.
- **Capa — a cena em CSS (reserva)** (CSS 3D, sem biblioteca, sem imagem gerada):
  - no centro, a peça vinho com a **estrela oficial** (`semel-branco.png`);
  - caixas: Snifim, Processo educativo, Atividades;
  - placas: Kehilá HD, Participe, Glossário (todas levam à página);
  - pílulas com os números do banco (anos, snifim, chaverim);
  - a cena acompanha o mouse de leve; parada para quem desliga animações no sistema.
- Arquivos: `static/css/experimento-3d.css`, `static/js/experimento-3d.js` e a capa em
  `apps/core/templates/core/home.html`. **Banco, painel, textos e migrations são os mesmos.**
- Diferença conhecida: a capa nova não usa as fotos de fundo (`static/img/fundos/`).

## Como rodar no Windows (porta 8001, ao lado do site normal na 8000)

Uma vez só, no terminal, dentro da pasta do projeto original:

```bat
cd ...\projetos\habonim-dror-brasil
git fetch
git worktree add ..\habonim-dror-brasil-3d experimento/3d
```

Isso cria a pasta `habonim-dror-brasil-3d` ao lado da original, já nesta branch.
Depois, para rodar: dar dois cliques em **`rodar-experimento.bat`** (ou rodá-lo no terminal)
e abrir http://127.0.0.1:8001/ . Ele usa o `.venv` e o `.env` da pasta original.

Para comparar, rode o site normal na pasta original (`python manage.py runserver`, porta 8000).

Para atualizar o experimento depois: `git pull` dentro da pasta `habonim-dror-brasil-3d`.

## Para jogar fora

```bat
cd ...\projetos\habonim-dror-brasil
git worktree remove ..\habonim-dror-brasil-3d
git branch -D experimento/3d
```
