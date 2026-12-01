// EXPERIMENTO 3D (branch experimento/3d): a cena da capa acompanha o mouse de leve.
// Mexe só em duas variáveis CSS (--gira e --inclina-x); o CSS cuida da suavidade.
// Quem desliga animações no sistema, ou usa tela de toque, vê a cena parada.
document.addEventListener("DOMContentLoaded", () => {
  const cena = document.querySelector(".x3d-cena");
  const plano = cena && cena.querySelector(".x3d-plano");
  if (!plano) return;
  const semMovimento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const semMouse = window.matchMedia("(hover: none)").matches;
  if (semMovimento || semMouse) return;

  let quadro = null;
  const hero = cena.closest(".x3d-hero") || cena;
  hero.addEventListener("mousemove", (evento) => {
    if (quadro) return;
    quadro = requestAnimationFrame(() => {
      quadro = null;
      const caixa = hero.getBoundingClientRect();
      const x = (evento.clientX - caixa.left) / caixa.width - 0.5; // -0,5 a 0,5
      const y = (evento.clientY - caixa.top) / caixa.height - 0.5;
      plano.style.setProperty("--gira", `${(x * 10).toFixed(2)}deg`);
      plano.style.setProperty("--inclina-x", `${(-y * 8).toFixed(2)}deg`);
    });
  });
  hero.addEventListener("mouseleave", () => {
    plano.style.setProperty("--gira", "0deg");
    plano.style.setProperty("--inclina-x", "0deg");
  });
});
