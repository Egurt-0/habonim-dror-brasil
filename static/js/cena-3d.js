// EXPERIMENTO 3D (branch experimento/3d): a cena da Início em WebGL (Three.js, hospedado no
// próprio site, sem CDN). Sólidos com luz, sombra e brilho de verdade. Se o WebGL não existir
// ou algo falhar, nada acontece: a cena em CSS (fallback) continua no lugar.
//
// A logo é o arquivo oficial semel-branco.png VETORIZADO automaticamente (potrace) e extrudado:
// static/experimento-3d/semel-vetor.svg. Não foi redesenhada à mão.
//
// Os links das peças vêm do próprio HTML (as peças da cena em CSS): o 3D só lê os href.

import * as THREE from "three";
import { SVGLoader } from "three/addons/loaders/SVGLoader.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { LineSegments2 } from "three/addons/lines/LineSegments2.js";
import { LineSegmentsGeometry } from "three/addons/lines/LineSegmentsGeometry.js";
import { LineMaterial } from "three/addons/lines/LineMaterial.js";
import { FontLoader } from "three/addons/loaders/FontLoader.js";
import { TextGeometry } from "three/addons/geometries/TextGeometry.js";

const COR = {
  fundo: 0x090707,
  peca: 0x110c0d,
  pecaLado: 0x0b0809,
  linha: 0xffffff,
  vermelho: 0xda221e,
  vinho: 0x5c0d12,
};
const semMovimento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const temMouse = window.matchMedia("(hover: hover) and (pointer: fine)").matches;

// Qualidade: filtragem máxima das texturas e todas as linhas grossas (precisam saber o tamanho
// da tela para manter a espessura em pixels).
let anisotropia = 8;
const materiaisLinha = [];
function materialLinha(opcoes) {
  const m = new LineMaterial({ linewidth: 1.3, transparent: true, ...opcoes });
  materiaisLinha.push(m);
  return m;
}
const naoClica = () => {}; // linhas não entram no clique/hover

function suportaWebGL() {
  try {
    const c = document.createElement("canvas");
    return !!(c.getContext("webgl2") || c.getContext("webgl"));
  } catch {
    return false;
  }
}

// ---------- utilidades de desenho ----------

function texturaTexto(texto, { largura = 1024, altura = 256, tamanho = 96, cor = "#f1ecec", peso = 800, espaco = 6 } = {}) {
  // Desenha em 2x: os rótulos ficam nítidos mesmo com zoom.
  const k = 2;
  largura *= k; altura *= k; tamanho *= k; espaco *= k;
  const canvas = document.createElement("canvas");
  canvas.width = largura;
  canvas.height = altura;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = cor;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.font = `${peso} ${tamanho}px system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif`;
  if ("letterSpacing" in ctx) ctx.letterSpacing = `${espaco}px`;
  const linhas = texto.toUpperCase().split("\n");
  const passo = tamanho * 1.1;
  linhas.forEach((linha, i) => {
    ctx.fillText(linha, largura / 2, altura / 2 + (i - (linhas.length - 1) / 2) * passo);
  });
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = anisotropia;
  return tex;
}

function rotulo(texto, largura, profundidade, opcoes) {
  // Plano deitado sobre o topo de uma peça, com o texto correndo ao longo do eixo -z
  // (a mesma direção da referência: o texto "sobe" em diagonal para a direita).
  const tex = texturaTexto(texto, opcoes);
  const geo = new THREE.PlaneGeometry(largura, profundidade);
  geo.rotateX(-Math.PI / 2);
  geo.rotateY(Math.PI / 2);
  const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false });
  return new THREE.Mesh(geo, mat);
}

// Texto em 3D de verdade (extrudado), deitado sobre a peça na mesma direção de leitura dos
// rótulos. Fonte: subconjunto da Noto Sans Bold (OFL) em static/experimento-3d/.
let fonte3d = null;
function texto3d(texto, larguraMax, alturaMax, { cor = 0xf1ecec, espessura = 0.035 } = {}) {
  if (!fonte3d) return null;
  const geo = new TextGeometry(texto.toUpperCase(), {
    font: fonte3d,
    size: 1,
    depth: 1,
    curveSegments: 6,
    bevelEnabled: true,
    bevelThickness: 0.02,
    bevelSize: 0.008,
    bevelSegments: 1,
  });
  geo.center();
  geo.computeBoundingBox();
  const caixa = geo.boundingBox;
  const escala = Math.min(larguraMax / (caixa.max.x - caixa.min.x), alturaMax / (caixa.max.y - caixa.min.y));
  geo.scale(escala, escala, espessura / (caixa.max.z - caixa.min.z));
  // Deitado (face para cima) e lendo ao longo de -z, como os rótulos da referência.
  geo.rotateX(-Math.PI / 2);
  geo.rotateY(Math.PI / 2);
  geo.translate(0, espessura / 2, 0);
  const malha = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: cor, roughness: 0.4, metalness: 0.1 }));
  malha.castShadow = true;
  malha.raycast = naoClica;
  return malha;
}

function contorno(geo, cor = COR.linha, opacidade = 0.3) {
  const linhas = new LineSegments2(
    new LineSegmentsGeometry().fromEdgesGeometry(new THREE.EdgesGeometry(geo, 35)),
    materialLinha({ color: cor, opacity: opacidade }),
  );
  linhas.userData.contorno = true;
  linhas.raycast = naoClica;
  return linhas;
}

function caixaSolida(lx, ly, lz, { raio = 0.03, cor = COR.peca } = {}) {
  const geo = new RoundedBoxGeometry(lx, ly, lz, 3, raio);
  const mat = new THREE.MeshStandardMaterial({ color: cor, roughness: 0.55, metalness: 0.25 });
  const malha = new THREE.Mesh(geo, mat);
  malha.castShadow = true;
  malha.receiveShadow = true;
  const grupo = new THREE.Group();
  grupo.add(malha, contorno(new THREE.BoxGeometry(lx, ly, lz)));
  return grupo;
}

function linhaTracejada(pontos, { cor = COR.linha, opacidade = 0.4, traco = 0.08, espaco = 0.07 } = {}) {
  const [a, b] = pontos;
  const geo = new LineSegmentsGeometry().setPositions([a.x, a.y, a.z, b.x, b.y, b.z]);
  const linha = new LineSegments2(
    geo,
    materialLinha({ color: cor, opacity: opacidade, dashed: true, dashSize: traco, gapSize: espaco, linewidth: 1.1 }),
  );
  linha.computeLineDistances();
  linha.raycast = naoClica;
  return linha;
}

function quedas(grupo, lx, lz, altura) {
  // Linhas pontilhadas verticais dos cantos de uma peça flutuante até o chão.
  [[-1, -1], [1, -1], [-1, 1], [1, 1]].forEach(([sx, sz]) => {
    const x = (sx * lx) / 2;
    const z = (sz * lz) / 2;
    grupo.add(linhaTracejada([new THREE.Vector3(x, 0, z), new THREE.Vector3(x, -altura, z)], { opacidade: 0.3 }));
  });
}

function grade(tamanho = 26, passo = 0.6) {
  // Grade do chão que some aos poucos longe do centro (alfa por vértice).
  const pos = [];
  const cores = [];
  const meio = tamanho / 2;
  const alfa = (x, z) => Math.max(0, 1 - Math.hypot(x, z) / (meio * 0.85)) ** 1.6 * 0.13;
  const seg = 0.3;
  for (let v = -meio; v <= meio + 1e-6; v += passo) {
    for (let t = -meio; t < meio; t += seg) {
      for (const [x1, z1, x2, z2] of [[v, t, v, t + seg], [t, v, t + seg, v]]) {
        pos.push(x1, 0, z1, x2, 0, z2);
        cores.push(1, 1, 1, alfa(x1, z1), 1, 1, 1, alfa(x2, z2));
      }
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("color", new THREE.Float32BufferAttribute(cores, 4));
  return new THREE.LineSegments(geo, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false }));
}

function brilhoNoChao(raio = 4.2) {
  // Degradê vermelho no chão em alta resolução e com um ruído quase invisível ("dithering"):
  // sem isso o degradê vira anéis (faixas de cor) depois do pós-processamento.
  const n = 1024;
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = n;
  const ctx = canvas.getContext("2d");
  const img = ctx.createImageData(n, n);
  for (let y = 0; y < n; y++) {
    for (let x = 0; x < n; x++) {
      const d = Math.hypot(x - n / 2, y - n / 2) / (n / 2);
      const forca = Math.max(0, 1 - d) ** 2.2 * 0.42;
      const ruido = (Math.random() - 0.5) * 0.012;
      const k = (y * n + x) * 4;
      img.data[k] = 218; img.data[k + 1] = 34; img.data[k + 2] = 30;
      img.data[k + 3] = Math.max(0, Math.min(255, Math.round((forca + ruido) * 255)));
    }
  }
  ctx.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(canvas);
  tex.colorSpace = THREE.SRGBColorSpace;
  const plano = new THREE.Mesh(
    new THREE.PlaneGeometry(raio * 2, raio * 2),
    new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false }),
  );
  plano.rotation.x = -Math.PI / 2;
  plano.position.y = 0.004;
  plano.raycast = () => {};
  return plano;
}

window.__x3dTempos = [];
const marcar = (nome) => window.__x3dTempos.push([nome, Math.round(performance.now())]);

// A geometria da logo é calculada UMA vez (é a parte mais pesada da cena) e reaproveitada
// pela peça central e pela logo ao lado do nome. Normalizada: 1 de largura, centrada, já
// desvirada (o SVG tem o y para baixo; girar 180° no X desvira sem espelhar as faces).
let geometriaLogo = null;
function obterGeometriaLogo(url) {
  if (!geometriaLogo) {
    geometriaLogo = (async () => {
      marcar("logo: baixar svg");
      const dados = await new SVGLoader().loadAsync(url);
      marcar("logo: svg baixado");
      const formas = dados.paths.flatMap((p) => SVGLoader.createShapes(p));
      // As curvas do potrace são curtas: 12 divisões por curva já ficam lisas. (Com 48 a malha
      // passava de centenas de milhares de pontos e travava a página por segundos.)
      const geo = new THREE.ExtrudeGeometry(formas, {
        depth: 20,
        bevelEnabled: true,
        bevelThickness: 1.6,
        bevelSize: 0.7,
        bevelSegments: 2,
        curveSegments: 12,
      });
      marcar("logo: extrusão pronta");
      geo.center();
      geo.rotateX(Math.PI);
      geo.computeBoundingBox();
      const largura = geo.boundingBox.max.x - geo.boundingBox.min.x;
      geo.scale(1 / largura, 1 / largura, 1 / largura);
      geo.computeBoundingBox();
      geo.computeBoundingSphere();
      marcar(`logo: pronta (${geo.attributes.position.count} vértices)`);
      return geo;
    })();
  }
  return geometriaLogo;
}

async function logoExtrudada(url, { largura = 1.3, profundidade = 0.12 } = {}) {
  const base = await obterGeometriaLogo(url);
  const malha = new THREE.Mesh(
    base,
    new THREE.MeshStandardMaterial({ color: 0xf2eded, emissive: 0xffffff, emissiveIntensity: 0.05, roughness: 0.5, metalness: 0.15 }),
  );
  // Espessura própria de cada uso: a geometria base tem 20 "unidades SVG" de profundidade.
  const espessuraBase = base.boundingBox.max.z - base.boundingBox.min.z;
  malha.scale.set(largura, largura, profundidade / espessuraBase);
  malha.castShadow = true;
  return malha;
}

// ---------- a cena da Início ----------

async function montarCapa(capa) {
  const cenaCss = capa.querySelector(".x3d-cena");
  const links = Object.fromEntries(
    [...capa.querySelectorAll(".x3d-plano a[href]")].map((a) => [a.getAttribute("aria-label") || a.textContent.trim(), a.href]),
  );
  const numeros = [...capa.querySelectorAll(".x3d-numero")].map((n) => n.textContent.trim());
  const urlLogo = capa.dataset.logoVetor;

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: depurar, powerPreference: "high-performance" });
  renderer.setClearColor(0x000000, 0);
  // Supersampling: desenha em 1,5x a resolução da tela e reduz (bordas e textos mais nítidos).
  renderer.setPixelRatio(Math.min(window.devicePixelRatio * 1.5, 2.5));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; // mantém as cores fiéis (o ACES lavava o vermelho)
  renderer.toneMappingExposure = 1.05;
  anisotropia = renderer.capabilities.getMaxAnisotropy();
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.autoUpdate = false; // recalculadas só quando algo se move (ver "ritmo")
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.domElement.className = "x3d-webgl__canvas";
  renderer.domElement.setAttribute("aria-hidden", "true");

  const cena = new THREE.Scene();
  cena.background = null; // transparente: o fundo e o brilho vermelho vêm do CSS

  // Câmera isométrica (ortográfica), como a referência.
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 100);
  camera.position.set(10, 9.2, 10);
  camera.lookAt(0, 0, 0);

  // Luzes: ambiente baixa, uma luz principal com sombras e o vermelho saindo da peça central.
  cena.add(new THREE.HemisphereLight(0xffffff, 0x220505, 0.55));
  const chave = new THREE.DirectionalLight(0xffffff, 2.2);
  chave.position.set(-4, 10, 6);
  chave.castShadow = true;
  chave.shadow.mapSize.set(2048, 2048);
  Object.assign(chave.shadow.camera, { left: -5.5, right: 5.5, top: 5.5, bottom: -5.5, near: 1, far: 30 });
  chave.shadow.radius = 6;
  chave.shadow.bias = -0.0005;
  cena.add(chave);
  const vermelha = new THREE.PointLight(COR.vermelho, 4.5, 5, 2);
  vermelha.position.set(0, 0.55, 0); // rente à peça: tinge as bordas sem estourar na estrela
  cena.add(vermelha);

  const mundo = new THREE.Group(); // gira de leve com o mouse
  cena.add(mundo);

  marcar("cena: inicio chao");
  // Chão: recebe sombra, grade que some nas bordas e brilho vermelho no meio.
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShadowMaterial({ opacity: 0.55 }));
  chao.rotation.x = -Math.PI / 2;
  chao.receiveShadow = true;
  // O brilho vermelho do chão é o degradê em CSS atrás do canvas transparente: desenhado no
  // WebGL ele formava "anéis" (faixas de cor).
  mundo.add(chao, grade(), brilhoNoChao());

  const clicaveis = []; // grupos com userData.href
  const animados = []; // { obj, yFinal, atraso }
  const adicionar = (obj, atraso) => {
    animados.push({ obj, yFinal: obj.position.y, atraso });
    mundo.add(obj);
  };

  try {
    if (capa.dataset.fonte3d) fonte3d = await new FontLoader().loadAsync(capa.dataset.fonte3d);
  } catch (erro) {
    console.warn("Fonte 3D não carregou; ficam os rótulos chapados.", erro);
  }
  marcar("pecas: inicio centro");
  // --- Peça central: três camadas, topo vinho, estrela extrudada ---
  const centro = new THREE.Group();
  centro.position.set(0, 0.35, 0);
  const base = caixaSolida(2.5, 0.14, 2.5, { cor: COR.pecaLado });
  base.position.y = 0;
  const meio = caixaSolida(2.15, 0.14, 2.15);
  meio.position.y = 0.2;
  // trilhas de circuito no meio: tiras finas brilhando de leve
  for (let i = -2; i <= 2; i++) {
    const tira = new THREE.Mesh(
      new THREE.BoxGeometry(2.05, 0.004, 0.02),
      new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.18 }),
    );
    tira.position.set(0, 0.275, i * 0.38);
    centro.add(tira);
  }
  const topoGeo = new RoundedBoxGeometry(1.85, 0.2, 1.85, 4, 0.04);
  const topoMat = new THREE.MeshStandardMaterial({ color: COR.vinho, emissive: 0x5a0b10, emissiveIntensity: 0.45, roughness: 0.4, metalness: 0.3 });
  const topo = new THREE.Mesh(topoGeo, topoMat);
  topo.castShadow = topo.receiveShadow = true;
  topo.position.y = 0.42;
  const topoContorno = contorno(new THREE.BoxGeometry(1.85, 0.2, 1.85), 0xffffff, 0.8);
  topoContorno.position.y = 0.42;
  centro.add(base, meio, topo, topoContorno);
  quedas(centro, 2.5, 2.5, 0.35);
  if (urlLogo) {
    try {
      const estrela = await logoExtrudada(urlLogo, { largura: 1.3, profundidade: 0.14 });
      // Deitada com a FACE DA FRENTE para cima (a de trás mostraria a logo espelhada).
      estrela.rotation.x = -Math.PI / 2;
      // O "para cima" da logo vira o "para cima" da tela: na câmera isométrica isso é girar
      // 45° em torno do eixo vertical.
      const giro = new THREE.Group();
      giro.rotation.y = Math.PI / 4;
      giro.position.y = 0.6;
      giro.add(estrela);
      centro.add(giro);
      centro.userData.estrela = giro;
    } catch (erro) {
      console.warn("Logo 3D não carregou:", erro);
    }
  }
  centro.userData.href = links["Quem somos"];
  centro.userData.alvo = topo;
  clicaveis.push(centro);
  adicionar(centro, 0);

  marcar("pecas: inicio caixas");
  // --- Caixas de servidor (flutuando, com quedas) ---
  const caixas = [
    { nome: "Snifim", x: -3.28, z: -0.6 },
    { nome: "Processo educativo", x: -2.08, z: -1.5 },
    { nome: "Atividades", x: -0.88, z: -2.4 },
  ];
  caixas.forEach(({ nome, x, z }, i) => {
    const g = new THREE.Group();
    g.position.set(x, 0.95, z);
    const lx = 0.84, lz = 1.2;
    // cinco "gavetas" empilhadas: a lateral fica com as frestas da referência
    for (let k = 0; k < 5; k++) {
      const gaveta = caixaSolida(lx, 0.09, lz, { raio: 0.015, cor: k === 4 ? COR.peca : COR.pecaLado });
      gaveta.position.y = k * 0.1;
      g.add(gaveta);
    }
    const etiqueta =
      // Uma palavra: limita pela altura; duas linhas ("Processo educativo"): usa mais espaço.
      texto3d(nome.replace(" ", "\n"), lz * 0.78, nome.includes(" ") ? lx * 0.66 : lx * 0.4) ||
      rotulo(nome.replace(" ", "\n"), lz * 0.86, lx * 0.6, { tamanho: nome.length > 10 ? 70 : 92 });
    etiqueta.position.y = 0.4 + 0.046;
    g.add(etiqueta);
    // portas no topo
    [0, 1].forEach((p) => {
      const porta = contorno(new THREE.BoxGeometry(0.1, 0.01, 0.16), 0xffffff, 0.55);
      porta.position.set(-lx / 2 + 0.12, 0.45, lz / 2 - 0.14 - p * 0.2);
      g.add(porta);
    });
    quedas(g, lx, lz, 0.95);
    g.userData.href = links[nome];
    clicaveis.push(g);
    adicionar(g, 0.15 + i * 0.1);
  });

  marcar("pecas: inicio placas");
  // --- Placas (flutuando baixo) ---
  const placas = [
    { nome: "Kehilá HD", x: 0.58, z: 2.75 },
    { nome: "Participe", x: 1.38, z: 2.25 },
    { nome: "Glossário", x: 2.18, z: 1.75 },
  ];
  placas.forEach(({ nome, x, z }, i) => {
    const g = new THREE.Group();
    g.position.set(x, 0.55, z);
    const lx = 0.56, lz = 1.95;
    const corpo = caixaSolida(lx, 0.08, lz);
    g.add(corpo);
    const sombraPlaca = caixaSolida(lx, 0.06, lz, { cor: COR.pecaLado });
    sombraPlaca.position.set(0.06, -0.12, 0.06);
    g.add(sombraPlaca);
    const icone = new THREE.Mesh(
      new RoundedBoxGeometry(0.26, 0.05, 0.26, 2, 0.02),
      new THREE.MeshStandardMaterial({ color: COR.vinho, emissive: 0x4a0a0e, emissiveIntensity: 0.8, roughness: 0.4 }),
    );
    icone.position.set(0, 0.06, lz / 2 - 0.26);
    g.add(icone);
    const etiqueta = texto3d(nome, lz * 0.58, lx * 0.42) || rotulo(nome, lz * 0.62, lx * 0.7, { tamanho: 100 });
    etiqueta.position.set(0, 0.045, -0.16);
    g.add(etiqueta);
    quedas(g, lx, lz, 0.55);
    g.userData.href = links[nome];
    clicaveis.push(g);
    adicionar(g, 0.45 + i * 0.08);
  });

  marcar("pecas: inicio pilulas");
  // --- Pílulas com os números (vêm do banco, pelo HTML) ---
  numeros.forEach((texto, i) => {
    const forma = new THREE.Shape();
    const c = 0.65, r = 0.17;
    forma.absarc(-c + r, 0, r, Math.PI / 2, (Math.PI * 3) / 2);
    forma.absarc(c - r, 0, r, -Math.PI / 2, Math.PI / 2);
    const geo = new THREE.ExtrudeGeometry(forma, { depth: 0.08, bevelEnabled: false, curveSegments: 16 });
    geo.rotateX(Math.PI / 2);
    geo.rotateY(Math.PI / 2);
    const pilula = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: COR.peca, roughness: 0.5, metalness: 0.2 }));
    pilula.castShadow = pilula.receiveShadow = true;
    const g = new THREE.Group();
    g.add(pilula, contorno(geo, 0xffffff, 0.5));
    const etiqueta = texto3d(texto, 1.12, 0.21, { cor: 0xd8d0d0, espessura: 0.025 }) || rotulo(texto, 1.15, 0.3, { tamanho: 90, cor: "#b8aeaf" });
    etiqueta.position.y = 0.002;
    g.add(etiqueta);
    g.position.set(3.05 - 0.62 * i, 0.2, -0.1 - 0.72 * i);
    adicionar(g, 0.6 + i * 0.06);
  });

  marcar("pecas: inicio nos");
  // --- Nós com o arco girando ---
  const arcos = [];
  [[-1.13, 1.33], [1.37, 0.83]].forEach(([x, z], i) => {
    const g = caixaSolida(0.36, 0.08, 0.36);
    g.position.set(x, 0.18, z);
    const arco = new THREE.Mesh(
      new THREE.TorusGeometry(0.1, 0.018, 8, 32, Math.PI * 1.3),
      new THREE.MeshBasicMaterial({ color: COR.vermelho }),
    );
    arco.rotation.x = -Math.PI / 2;
    arco.position.y = 0.05;
    g.add(arco);
    arcos.push(arco);
    adicionar(g, 0.7 + i * 0.05);
  });

  marcar("pecas: inicio fios");
  // --- Fios tracejados no chão, do centro até cada peça ---
  [...caixas, ...placas].forEach(({ x, z }) => {
    mundo.add(linhaTracejada([new THREE.Vector3(0, 0.01, 0), new THREE.Vector3(x, 0.01, z)], { opacidade: 0.35 }));
  });

  marcar("cena: peças montadas");
  // ---------- render, tamanho e enquadramento ----------
  // O pós-processamento (bloom) desliga o antisserrilhado do WebGL: o alvo de render com
  // "samples" (MSAA) devolve as bordas lisas.
  const alvo = new THREE.WebGLRenderTarget(1, 1, { samples: 4, type: THREE.HalfFloatType });
  const composer = new EffectComposer(renderer, alvo);
  composer.addPass(new RenderPass(cena, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), 0.28, 0.22, 0.96);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());

  const enquadrar = () => {
    const w = cenaCss.clientWidth || capa.clientWidth;
    const h = cenaCss.clientHeight || capa.clientHeight;
    renderer.setSize(w, h, false);
    composer.setPixelRatio(renderer.getPixelRatio());
    composer.setSize(w, h);
    materiaisLinha.forEach((m) => m.resolution.set(w, h));
    // Enquadramento automático: a cena (medida de verdade) é encaixada, com o maior zoom que
    // couber, na área livre — no computador, à direita do texto, entre o menu e o rodapé;
    // no celular, no espaço todo da cena. Vale para qualquer tamanho de tela.
    const largo = window.innerWidth > 1000;
    const caixaCapa = cenaCss.getBoundingClientRect();
    const texto = capa.querySelector(".x3d-capa__texto");
    const fimTexto = largo && texto ? texto.getBoundingClientRect().right - caixaCapa.left + 24 : 0;
    const area = largo
      ? { esq: fimTexto, dir: w - 16, topo: 120, base: h - 80 }
      : { esq: 8, dir: w - 8, topo: 12, base: h - 12 };
    const lw = area.dir - area.esq;
    const lh = area.base - area.topo;
    const k = Math.min(lw / extensao.largura, lh / extensao.altura); // pixels por unidade do mundo
    const cxTela = (area.esq + area.dir) / 2;
    const cyTela = (area.topo + area.base) / 2;
    camera.left = extensao.cx - cxTela / k;
    camera.right = camera.left + w / k;
    camera.top = extensao.cy + cyTela / k;
    camera.bottom = camera.top - h / k;
    camera.clearViewOffset();
    camera.updateProjectionMatrix();
  };

  // ---------- interação ----------
  const raio = new THREE.Raycaster();
  const ponteiro = new THREE.Vector2(9, 9);
  let sobre = null;
  let indo = false;
  const alvoMundo = { rx: 0, ry: 0 };

  const acharPeca = (obj) => {
    while (obj && !obj.userData.href) obj = obj.parent;
    return obj;
  };
  const atualizarPonteiro = (evento) => {
    const r = renderer.domElement.getBoundingClientRect();
    ponteiro.set(((evento.clientX - r.left) / r.width) * 2 - 1, -((evento.clientY - r.top) / r.height) * 2 + 1);
  };
  const pintarContorno = (grupo, cor) => {
    grupo.traverse((o) => {
      if (o.userData.contorno) {
        o.material.color.set(cor);
        o.material.opacity = cor === COR.linha ? 0.3 : 1;
        o.material.linewidth = cor === COR.linha ? 1.3 : 2;
      }
    });
  };

  renderer.domElement.addEventListener("pointermove", (evento) => {
    atualizarPonteiro(evento);
    if (temMouse && !semMovimento) {
      alvoMundo.ry = ponteiro.x * 0.06;
      alvoMundo.rx = -ponteiro.y * 0.03;
    }
  });
  renderer.domElement.addEventListener("pointerleave", () => {
    ponteiro.set(9, 9);
    alvoMundo.rx = alvoMundo.ry = 0;
  });
  renderer.domElement.addEventListener("click", (evento) => {
    if (indo) return;
    atualizarPonteiro(evento);
    raio.setFromCamera(ponteiro, camera);
    const acerto = raio.intersectObjects(clicaveis, true)[0];
    const peca = acerto && acharPeca(acerto.object);
    if (!peca || !peca.userData.href) return;
    if (semMovimento) {
      window.location.href = peca.userData.href;
      return;
    }
    indo = { peca, inicio: performance.now(), zoom0: camera.zoom };
    window.setTimeout(() => { window.location.href = peca.userData.href; }, 520);
  });
  window.addEventListener("pageshow", (evento) => {
    if (evento.persisted && indo) {
      indo = false;
      camera.zoom = 1;
      camera.updateProjectionMatrix();
    }
  });

  // ---------- animação ----------
  const relogio = new THREE.Clock();
  const inicio = performance.now();
  const suave = (t) => 1 - (1 - t) ** 3;

  const quadro = () => {
    const t = relogio.getElapsedTime();
    const desdeInicio = (performance.now() - inicio) / 1000;

    // Entrada: cada peça cai do alto e assenta.
    animados.forEach(({ obj, yFinal, atraso }) => {
      const p = semMovimento ? 1 : Math.min(1, Math.max(0, (desdeInicio - atraso) / 0.9));
      obj.position.y = yFinal + (1 - suave(p)) * 3;
      obj.visible = p > 0;
    });

    // Passar o mouse: a peça sobe e o contorno acende em vermelho.
    raio.setFromCamera(ponteiro, camera);
    const acerto = raio.intersectObjects(clicaveis, true)[0];
    const novaSobre = acerto ? acharPeca(acerto.object) : null;
    if (novaSobre !== sobre) {
      if (sobre) pintarContorno(sobre, COR.linha);
      if (novaSobre) pintarContorno(novaSobre, COR.vermelho);
      sobre = novaSobre;
      renderer.domElement.style.cursor = sobre ? "pointer" : "";
    }
    clicaveis.forEach((g) => {
      const anim = animados.find((a) => a.obj === g);
      const alvo = g === sobre ? 0.22 : 0;
      g.userData.sobe = THREE.MathUtils.lerp(g.userData.sobe || 0, alvo, 0.15);
      if (anim && desdeInicio > anim.atraso + 0.9) g.position.y = anim.yFinal + g.userData.sobe;
    });

    if (!semMovimento) {
      // Respiro: as caixas flutuam de leve; arcos giram; a estrela gira devagar.
      clicaveis.slice(1, 4).forEach((g, i) => { g.position.y += Math.sin(t * 1.2 + i) * 0.03; });
      arcos.forEach((a, i) => { a.rotation.z = -t * (2.4 + i * 0.4); });
      if (centro.userData.estrela) centro.userData.estrela.rotation.y = Math.PI / 4 + Math.sin(t * 0.5) * 0.12;
      mundo.rotation.y = THREE.MathUtils.lerp(mundo.rotation.y, alvoMundo.ry, 0.05);
      mundo.rotation.x = THREE.MathUtils.lerp(mundo.rotation.x, alvoMundo.rx, 0.05);
    }

    // Clique: zoom na peça antes de abrir a página.
    if (indo) {
      const p = Math.min(1, (performance.now() - indo.inicio) / 500);
      camera.zoom = indo.zoom0 * (1 + suave(p) * 1.4);
      camera.updateProjectionMatrix();
    }

    // Sombras: durante a entrada, no hover/clique e a cada 4 quadros (as caixas flutuam devagar).
    contadorQuadros++;
    if (desdeInicio < 2.2 || sobre || indo || contadorQuadros % 4 === 0) renderer.shadowMap.needsUpdate = true;
    composer.render();
  };
  let contadorQuadros = 0;

  // ---------- ritmo e qualidade adaptativa (para não pesar no computador) ----------
  // 30 quadros/s com o mouse na cena; 10 quando ninguém mexe há 6 s; 60 só durante o zoom do
  // clique. Nos primeiros quadros mede o intervalo real: se a máquina não passa de ~40 quadros/s,
  // desliga o brilho (bloom) e a resolução extra.
  let ultimoQuadro = 0;
  let ultimoMovimento = performance.now();
  renderer.domElement.addEventListener("pointermove", () => { ultimoMovimento = performance.now(); });
  const intervalos = [];
  let ultimoRaf = 0;
  let qualidadeMedida = semMovimento;
  const reduzirQualidade = () => {
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.25));
    bloom.enabled = false;
    enquadrar();
  };
  const ritmo = (agora) => {
    if (!qualidadeMedida) {
      if (ultimoRaf) intervalos.push(agora - ultimoRaf);
      ultimoRaf = agora;
      if (intervalos.length >= 40) {
        qualidadeMedida = true;
        const mediana = [...intervalos].sort((a, b) => a - b)[20];
        if (mediana > 25) reduzirQualidade();
        window.__x3dQualidade = { medianaMs: Math.round(mediana), reduzida: mediana > 25 };
      }
      quadro();
      return;
    }
    const ocioso = agora - ultimoMovimento > 6000;
    const fps = indo ? 60 : ocioso ? 10 : 30;
    if (agora - ultimoQuadro < 1000 / fps - 2) return;
    ultimoQuadro = agora;
    quadro();
  };

  // Extensão da cena vista pela câmera (só as peças; chão, grade e brilho ficam de fora).
  // Mede peça por peça (cada uma é pequena, então a caixa dela é justa). Uma caixa só em volta
  // de tudo exagerava ~40%: a cena é um losango na vista isométrica e os cantos dela ficam vazios.
  camera.updateMatrixWorld();
  const vista = new THREE.Box3();
  const canto = new THREE.Vector3();
  const caixaPeca = new THREE.Box3();
  mundo.updateMatrixWorld(true);
  animados.forEach(({ obj }) => {
    obj.traverse((o) => {
      if (!o.isMesh) return; // as malhas definem a silhueta (linhas pontilhadas ficam de fora)
      caixaPeca.setFromObject(o);
      for (const x of [caixaPeca.min.x, caixaPeca.max.x])
        for (const y of [caixaPeca.min.y, caixaPeca.max.y])
          for (const z of [caixaPeca.min.z, caixaPeca.max.z])
            vista.expandByPoint(canto.set(x, y, z).applyMatrix4(camera.matrixWorldInverse));
    });
  });
  const caixaCena = vista; // só para o registro de depuração abaixo
  const folga = 1.06; // um respiro para o "levantar" do hover e o movimento do mouse
  const extensao = {
    largura: (vista.max.x - vista.min.x) * folga,
    altura: (vista.max.y - vista.min.y) * folga,
    cx: (vista.max.x + vista.min.x) / 2,
    cy: (vista.max.y + vista.min.y) / 2,
  };

  window.__x3dExtensao = { ...extensao, caixa: [caixaCena.min.toArray().map((v) => +v.toFixed(2)), caixaCena.max.toArray().map((v) => +v.toFixed(2))] };
  enquadrar();
  cenaCss.appendChild(renderer.domElement);
  marcar("cena: antes do 1º quadro");
  quadro(); // primeiro quadro já, antes de esconder a versão em CSS (não pisca vazio)
  marcar("cena: 1º quadro desenhado");
  window.__x3dPronto = performance.now();
  capa.classList.add("x3d-webgl");
  window.addEventListener("resize", () => { enquadrar(); });
  renderer.setAnimationLoop(ritmo);
  document.addEventListener("visibilitychange", () => {
    renderer.setAnimationLoop(document.hidden ? null : ritmo);
  });
}

// ---------- logo 3D ao lado do nome ----------

async function montarMarca(conteiner) {
  const url = conteiner.dataset.logoVetor;
  const tamanho = conteiner.clientWidth || 72;
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.max(window.devicePixelRatio, 1) * 3); // canvas pequeno: 3x sai nítido
  renderer.setSize(tamanho, tamanho, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.domElement.className = "x3d-marca3d__canvas";
  renderer.domElement.setAttribute("aria-hidden", "true");

  const cena = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 20);
  camera.position.set(0, 0, 4.2);
  cena.add(new THREE.AmbientLight(0xffffff, 1.1));
  const luz = new THREE.DirectionalLight(0xffffff, 2.2);
  luz.position.set(2, 3, 4);
  cena.add(luz);
  const vermelha = new THREE.PointLight(COR.vermelho, 4, 6);
  vermelha.position.set(-2, -1.5, 1);
  cena.add(vermelha);

  const estrela = await logoExtrudada(url, { largura: 1.75, profundidade: 0.32 });
  estrela.material = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.25, metalness: 0.15 });
  cena.add(estrela);

  const relogio = new THREE.Clock();
  const desenhar = () => {
    const t = relogio.getElapsedTime();
    estrela.rotation.y = semMovimento ? -0.45 : Math.sin(t * 0.7) * 0.6;
    estrela.rotation.x = semMovimento ? 0.18 : Math.sin(t * 0.45) * 0.18;
    renderer.render(cena, camera);
  };
  desenhar();
  conteiner.replaceChildren(renderer.domElement);
  conteiner.classList.add("x3d-marca3d__logo--webgl");
  let ultimo = 0;
  renderer.setAnimationLoop((agora) => {
    if (agora - ultimo < 1000 / 30 - 2) return; // 30 quadros/s bastam para um giro lento
    ultimo = agora;
    desenhar();
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) renderer.setAnimationLoop(null);
    else renderer.setAnimationLoop((agora) => { if (agora - ultimo >= 1000 / 30 - 2) { ultimo = agora; desenhar(); } });
  });
}

// ---------- início ----------
// Com ?debug3d na URL, erros aparecem escritos na página (para testar sem abrir o console).
const depurar = new URLSearchParams(window.location.search).has("debug3d");
const avisar = (titulo, erro) => {
  console.warn(titulo, erro);
  if (!depurar) return;
  const caixa = document.createElement("pre");
  caixa.style.cssText = "position:fixed;left:8px;bottom:8px;z-index:99;max-width:90vw;white-space:pre-wrap;background:#300;color:#fff;padding:8px;font:12px monospace";
  caixa.textContent = `${titulo}\n${erro && (erro.stack || erro.message || erro)}`;
  document.body.appendChild(caixa);
};
if (depurar) avisar("debug3d: WebGL?", suportaWebGL());
if (suportaWebGL()) {
  const capa = document.querySelector(".x3d-capa[data-logo-vetor]");
  const marca = document.querySelector(".x3d-marca3d__logo[data-logo-vetor]");
  if (capa) montarCapa(capa).catch((erro) => avisar("Cena 3D: usando a versão em CSS.", erro));
  if (marca) montarMarca(marca).catch((erro) => avisar("Logo 3D: usando a imagem.", erro));
}
