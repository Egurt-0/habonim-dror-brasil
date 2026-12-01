// EXPERIMENTO 3D (branch experimento/3d). Sem bibliotecas. Tudo aqui é enfeite: sem
// JavaScript o site funciona igual (links normais, conteúdo visível).
//  1. Capa: a cena ocupa a tela (escala pelo tamanho da janela) e acompanha o mouse.
//  2. Capa: clicar numa peça dá zoom nela e então abre a página.
//  3. Páginas: cartões inclinam em 3D com o mouse.
//  4. Páginas: seções e cartões entram com movimento ao rolar.
// Quem desliga animações no sistema vê tudo parado e os links abrem na hora.

document.addEventListener("DOMContentLoaded", () => {
  const semMovimento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const temMouse = window.matchMedia("(hover: hover) and (pointer: fine)").matches;

  // ---------- 1. Capa em tela cheia ----------
  const capa = document.querySelector(".x3d-capa");
  const cena = capa && capa.querySelector(".x3d-cena");
  const plano = cena && cena.querySelector(".x3d-plano");
  if (plano) {
    const ajustarEscala = () => {
      const largo = window.innerWidth > 1000;
      // A cena tem 600×600 "no chão"; desenhada em perspectiva ocupa ~900×620 na tela.
      // Na tela cheia ela cresce até ocupar a altura livre (abaixo do topo) e a largura à
      // direita do texto.
      const area = cena.getBoundingClientRect();
      const livreEmCima = largo ? 130 : 0; // faixa + topo por cima da cena
      const altura = area.height - livreEmCima;
      // Como a referência: a cena ocupa a metade direita (≈60% da largura), com mais zoom.
      const escala = largo
        ? Math.max(0.7, Math.min((area.width * 0.58) / 760, altura / 620, 2.4))
        : Math.max(0.5, Math.min(area.width / 620, area.height / 560, 1.2)); // celular: maior, bordas cortadas
      plano.style.setProperty("--escala", escala.toFixed(3));
      plano.style.setProperty("--desloca-x", `${Math.round(area.width * (largo ? 0.14 : -0.1))}px`);
      plano.style.setProperty("--desloca-y", largo ? `${Math.round(livreEmCima * 0.85)}px` : "0px");
    };
    ajustarEscala();
    window.addEventListener("resize", ajustarEscala);

    if (temMouse && !semMovimento) {
      let quadro = null;
      capa.addEventListener("mousemove", (evento) => {
        if (quadro) return;
        quadro = requestAnimationFrame(() => {
          quadro = null;
          const caixa = capa.getBoundingClientRect();
          const x = (evento.clientX - caixa.left) / caixa.width - 0.5;
          const y = (evento.clientY - caixa.top) / caixa.height - 0.5;
          plano.style.setProperty("--gira", `${(x * 10).toFixed(2)}deg`);
          plano.style.setProperty("--inclina-x", `${(-y * 8).toFixed(2)}deg`);
        });
      });
      capa.addEventListener("mouseleave", () => {
        plano.style.setProperty("--gira", "0deg");
        plano.style.setProperty("--inclina-x", "0deg");
      });
    }

    // ---------- 2. Clique numa peça: zoom e depois abre ----------
    if (!semMovimento) {
      plano.querySelectorAll("a[href]").forEach((peca) => {
        peca.addEventListener("click", (evento) => {
          // Ctrl/Cmd/Shift/botão do meio: deixa o navegador abrir em outra aba normalmente.
          if (evento.defaultPrevented || evento.button !== 0 || evento.metaKey || evento.ctrlKey || evento.shiftKey || evento.altKey) return;
          evento.preventDefault();
          peca.classList.add("x3d-alvo");
          plano.classList.add("x3d-indo");
          window.setTimeout(() => { window.location.href = peca.href; }, 480);
        });
      });
      // Voltar pelo navegador (página restaurada do cache): desfaz o zoom.
      window.addEventListener("pageshow", (evento) => {
        if (!evento.persisted) return;
        plano.classList.remove("x3d-indo");
        plano.querySelectorAll(".x3d-alvo").forEach((p) => p.classList.remove("x3d-alvo"));
      });
    }
  }

  // ---------- 3. Cartões que inclinam ----------
  if (temMouse && !semMovimento) {
    const cartoes = ".tema, .forma, .topico, .valor, .pilar, .grupo, .argumento, .snif-contato, .trajetoria__etapa";
    document.querySelectorAll(cartoes).forEach((cartao) => {
      cartao.classList.add("x3d-tilt");
      cartao.addEventListener("mousemove", (evento) => {
        const caixa = cartao.getBoundingClientRect();
        const x = (evento.clientX - caixa.left) / caixa.width - 0.5;
        const y = (evento.clientY - caixa.top) / caixa.height - 0.5;
        cartao.style.setProperty("--ry", `${(x * 8).toFixed(2)}deg`);
        cartao.style.setProperty("--rx", `${(-y * 8).toFixed(2)}deg`);
      });
      cartao.addEventListener("mouseleave", () => {
        cartao.style.setProperty("--ry", "0deg");
        cartao.style.setProperty("--rx", "0deg");
      });
    });
  }

  // ---------- 4. Entrada ao rolar ----------
  const revelar = ".secao, .argumento, .numero, .topico, .tema, .forma, .valor, .pilar, .trajetoria__etapa, .snif-contato, .glossario__item, .proximo, .chamada";
  const itens = [...document.querySelectorAll(revelar)].filter((el) => !el.closest(".x3d-capa"));
  if (semMovimento || !("IntersectionObserver" in window)) {
    itens.forEach((el) => el.classList.add("x3d-visivel"));
    return;
  }
  const observador = new IntersectionObserver((entradas) => {
    entradas.forEach((entrada) => {
      if (!entrada.isIntersecting) return;
      const el = entrada.target;
      el.classList.add("x3d-visivel");
      observador.unobserve(el);
      // Terminada a entrada, tira o atraso da cascata e deixa a inclinação responder rápido.
      window.setTimeout(() => {
        el.style.transitionDelay = "";
        el.classList.add("x3d-pronto");
      }, 1000 + parseInt(el.style.transitionDelay || "0", 10));
    });
  }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
  itens.forEach((el, i) => {
    el.classList.add("x3d-revela");
    // Irmãos lado a lado entram em cascata.
    const irmaos = el.parentElement ? [...el.parentElement.children].indexOf(el) : 0;
    el.style.transitionDelay = `${Math.min(irmaos, 5) * 70}ms`;
    observador.observe(el);
  });
});
