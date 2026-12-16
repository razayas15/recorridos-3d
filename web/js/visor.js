// Visor 3D de la unidad: maqueta dimensional con tres capas
//   "hoy"   → como está la obra (ladrillo, carpeta de cemento, elementos de obra)
//   "plano" → estructura y medidas (líneas sobre fondo noche, estilo plano técnico)
//   "fin"   → cómo va a quedar (revoque, piso de madera, muebles a escala)
// y, opcionalmente, el escaneo real (Gaussian Splatting con Spark).
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { CSS2DRenderer, CSS2DObject } from "three/addons/renderers/CSS2DRenderer.js";
import { depto, fmt } from "./depto-data.js";

const rnd = (a, b) => a + Math.random() * (b - a);
const ease = (t) => 1 - Math.pow(1 - t, 3);

// ---------- Texturas procedurales (sin descargar imágenes) ----------
function canvasTex(w, h, draw, rx = 1, ry = 1) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rx, ry);
  t.anisotropy = 4;
  return t;
}
function texturas() {
  return {
    ladrillo: canvasTex(512, 512, (g, w, h) => {
      g.fillStyle = "#cfc4b4"; g.fillRect(0, 0, w, h);
      const bw = 128, bh = 42;
      for (let row = 0, y = 0; y < h; row++, y += bh) {
        const off = row % 2 ? bw / 2 : 0;
        for (let x = -off; x < w; x += bw) {
          g.fillStyle = `hsl(${rnd(12, 20)}, ${rnd(48, 60)}%, ${46 + rnd(-10, 10)}%)`;
          g.fillRect(x + 4, y + 4, bw - 8, bh - 8);
        }
      }
      for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(230,220,205,${rnd(0, 0.18)})`; g.fillRect(rnd(0, w), rnd(0, h), rnd(1, 4), rnd(1, 4)); }
    }, 1, 1),
    cemento: canvasTex(512, 512, (g, w, h) => {
      g.fillStyle = "#8f8b85"; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 9000; i++) { const v = rnd(110, 170); g.fillStyle = `rgba(${v},${v - 4},${v - 8},0.25)`; g.fillRect(rnd(0, w), rnd(0, h), rnd(1, 3), rnd(1, 3)); }
    }, 1, 1),
    revoque: canvasTex(256, 256, (g, w, h) => {
      g.fillStyle = "#f1ede6"; g.fillRect(0, 0, w, h);
      for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(200,192,180,${rnd(0, 0.12)})`; g.fillRect(rnd(0, w), rnd(0, h), 2, 2); }
    }, 1, 1),
    madera: canvasTex(512, 512, (g, w, h) => {
      const pw = 64;
      for (let x = 0; x < w; x += pw) {
        g.fillStyle = `hsl(${rnd(28, 34)}, ${rnd(40, 50)}%, ${rnd(58, 66)}%)`; g.fillRect(x, 0, pw, h);
        for (let k = 0; k < 40; k++) { g.strokeStyle = `rgba(110,70,40,${rnd(0.04, 0.12)})`; g.beginPath(); const xx = x + rnd(0, pw); g.moveTo(xx, 0); g.bezierCurveTo(xx + rnd(-6, 6), h / 3, xx + rnd(-6, 6), (2 * h) / 3, xx, h); g.stroke(); }
        g.fillStyle = "rgba(60,40,25,0.35)"; g.fillRect(x, 0, 2, h); g.fillRect(x, rnd(0, h), pw, 2);
      }
    }, 1, 1),
    azulejo: canvasTex(256, 256, (g, w, h) => {
      g.fillStyle = "#c9ccd0"; g.fillRect(0, 0, w, h);
      const s = 64; for (let y = 0; y < h; y += s) for (let x = 0; x < w; x += s) { g.fillStyle = `hsl(210, 6%, ${rnd(88, 94)}%)`; g.fillRect(x + 1.5, y + 1.5, s - 3, s - 3); }
    }, 1, 1),
    grilla: canvasTex(256, 256, (g, w, h) => {
      g.fillStyle = "#1a2230"; g.fillRect(0, 0, w, h);
      g.strokeStyle = "rgba(160,190,230,0.18)"; g.lineWidth = 1;
      for (let i = 0; i <= w; i += 64) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); }
    }, 1, 1),
  };
}

/**
 * Crea el visor dentro de `root`.
 * opciones: { interactivo: bool, autoRotar: bool, capa: "hoy"|"plano"|"fin", etiquetas: bool }
 */
export function crearVisor(root, opciones = {}) {
  const opt = { interactivo: true, autoRotar: false, capa: "hoy", etiquetas: true, ...opciones };
  const host = root.querySelector(".canvas-host") || root;

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  host.appendChild(renderer.domElement);

  const labels = new CSS2DRenderer();
  Object.assign(labels.domElement.style, { position: "absolute", inset: "0", pointerEvents: "none" });
  host.appendChild(labels.domElement);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(42, 1, 0.05, 200);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.maxPolarAngle = Math.PI * 0.49;
  controls.minDistance = 1.5;
  controls.maxDistance = 22;
  controls.enabled = opt.interactivo;
  controls.enableZoom = opt.interactivo;
  controls.autoRotate = opt.autoRotar;
  controls.autoRotateSpeed = 0.6;

  const W = Math.max(...depto.muros.flatMap((m) => [m.a[0], m.b[0]]));
  const D = Math.max(...depto.muros.flatMap((m) => [m.a[1], m.b[1]]));
  const center = new THREE.Vector3(W / 2, 0, D / 2);
  const H = depto.alturaMuro, R = depto.alturaCumbrera, CZ = depto.cumbreraZ;

  // Luces
  const hemi = new THREE.HemisphereLight(0xdfe8ff, 0x3a3027, 0.9);
  const sun = new THREE.DirectionalLight(0xfff1dd, 2.2);
  sun.position.set(center.x - 6, 10, center.z - 8);
  sun.target.position.copy(center);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 30 });
  const warm = new THREE.PointLight(0xffd29a, 0, 9, 1.6);
  warm.position.set(1.5, 2.3, 2.5);
  scene.add(hemi, sun, sun.target, warm);

  const T = texturas();
  const mat = {
    muro: { hoy: new THREE.MeshStandardMaterial({ map: T.ladrillo, roughness: 0.95 }), fin: new THREE.MeshStandardMaterial({ map: T.revoque, roughness: 0.9 }), plano: new THREE.MeshBasicMaterial({ color: 0x6f8fbf, transparent: true, opacity: 0.12, depthWrite: false }) },
    piso: { hoy: new THREE.MeshStandardMaterial({ map: T.cemento, roughness: 1 }), fin: new THREE.MeshStandardMaterial({ map: T.madera, roughness: 0.6 }), finBano: new THREE.MeshStandardMaterial({ map: T.azulejo, roughness: 0.4 }), plano: new THREE.MeshBasicMaterial({ map: T.grilla }) },
    tirante: new THREE.MeshStandardMaterial({ color: 0xa8643a, roughness: 0.8 }),
    vidrio: new THREE.MeshStandardMaterial({ color: 0xbfd8ea, transparent: true, opacity: 0.35, roughness: 0.05 }),
    base: new THREE.MeshStandardMaterial({ color: 0x1b222d, roughness: 1 }),
    linea: new THREE.LineBasicMaterial({ color: 0xdbe6f5, transparent: true, opacity: 0.9 }),
    lineaRoja: new THREE.LineBasicMaterial({ color: 0xc4001a }),
  };

  const model = new THREE.Group();
  const hoyGroup = new THREE.Group();
  const finGroup = new THREE.Group();
  model.add(hoyGroup, finGroup);
  scene.add(model);
  const muros = [], pisos = [], bordes = [], solidos = [], puertas = [];

  // UV en metros: la textura (1 m × 1 m) no se estira en muros largos
  function uvMetros(geo, w, h, d) {
    const uv = geo.attributes.uv;
    const dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
    for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) {
      const i = f * 4 + k;
      uv.setXY(i, uv.getX(i) * dims[f][0], uv.getY(i) * dims[f][1]);
    }
    uv.needsUpdate = true;
    return geo;
  }
  function box(w, h, d, material, x, y, z, parent = model, metros = false) {
    const geo = new THREE.BoxGeometry(w, h, d);
    if (metros) uvMetros(geo, w, h, d);
    const m = new THREE.Mesh(geo, material);
    m.position.set(x, y, z);
    m.castShadow = m.receiveShadow = true;
    parent.add(m);
    return m;
  }
  function conBorde(mesh) {
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(mesh.geometry), mat.linea);
    e.visible = false;
    mesh.add(e);
    bordes.push(e);
    return mesh;
  }

  const base = box(W + 0.6, 0.18, D + 0.6, mat.base, W / 2, -0.1, D / 2);
  solidos.push(base);

  for (const a of depto.ambientes) for (const r of a.rects) {
    const pg = new THREE.PlaneGeometry(r.ancho, r.largo);
    const puv = pg.attributes.uv;
    for (let i = 0; i < puv.count; i++) puv.setXY(i, puv.getX(i) * r.ancho, puv.getY(i) * r.largo);
    const p = new THREE.Mesh(pg, mat.piso.hoy);
    p.rotation.x = -Math.PI / 2;
    p.position.set(r.x + r.ancho / 2, 0.002, r.z + r.largo / 2);
    p.receiveShadow = true;
    p.userData.ambiente = a.id;
    model.add(p);
    pisos.push(p);
  }

  // Muros con aberturas
  for (const m of depto.muros) {
    const [x1, z1] = m.a, [x2, z2] = m.b;
    const len = Math.hypot(x2 - x1, z2 - z1);
    const g = new THREE.Group();
    g.position.set(x1, 0, z1);
    g.rotation.y = -Math.atan2(z2 - z1, x2 - x1);
    const pieza = (from, to, y0, y1) => {
      if (to - from < 0.01 || y1 - y0 < 0.01) return;
      muros.push(conBorde(box(to - from, y1 - y0, m.esp, mat.muro.hoy, (from + to) / 2, (y0 + y1) / 2, 0, g, true)));
    };
    let cursor = 0;
    for (const o of [...m.aberturas].sort((p, q) => p.desde - q.desde)) {
      const fin = o.desde + o.ancho;
      const y0 = o.tipo === "ventana" ? o.antepecho : 0;
      const y1 = y0 + o.alto;
      pieza(cursor, o.desde, 0, H);
      pieza(o.desde, fin, 0, y0);
      pieza(o.desde, fin, y1, H);
      if (o.tipo === "ventana") {
        const v = new THREE.Mesh(new THREE.BoxGeometry(o.ancho, o.alto, 0.02), mat.vidrio);
        v.position.set((o.desde + fin) / 2, (y0 + y1) / 2, 0);
        g.add(v); solidos.push(v);
      }
      if (o.tipo === "puerta") {
        const hoja = new THREE.Mesh(new THREE.BoxGeometry(o.ancho - 0.04, o.alto - 0.02, 0.04), new THREE.MeshStandardMaterial({ color: 0xe8e2d8, roughness: 0.7 }));
        hoja.geometry.translate((o.ancho - 0.04) / 2, 0, 0);
        hoja.position.set(o.desde + 0.02, o.alto / 2, 0.06);
        hoja.rotation.y = -Math.PI / 2.6;
        hoja.castShadow = true;
        hoja.visible = false;
        g.add(hoja); puertas.push(hoja);
      }
      cursor = fin;
    }
    pieza(cursor, len, 0, H);
    model.add(g);
  }

  // Techo: tirantes de madera a la vista (como en la obra)
  const techo = new THREE.Group();
  model.add(techo);
  const viga = (z0, z1, x) => {
    const len = Math.hypot(z1 - z0, R - H);
    const b = box(0.07, 0.16, len, mat.tirante, x, (H + R) / 2, (z0 + z1) / 2, techo);
    b.rotation.x = -Math.atan2(R - H, z1 - z0);
    conBorde(b);
  };
  for (let x = 0.3; x < W; x += 0.6) { viga(0, CZ, x); viga(D, CZ, x); }
  conBorde(box(W, 0.18, 0.1, mat.tirante, W / 2, R, CZ, techo));

  // ---------- Muebles "cómo va a quedar" (a escala, simples) ----------
  const s = (color, rough = 0.7, metal = 0) => new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal });
  const C = { sofa: s(0x6b7380), madera: s(0xb98a5e, 0.6), blanco: s(0xf4f4f2, 0.35), negro: s(0x222831, 0.5), acero: s(0xc9ced4, 0.3, 0.7), textil: s(0xe9e2d6, 0.95), rojo: s(0xa70013, 0.6), planta: s(0x4f7a4a, 0.9), mesada: s(0x2e3138, 0.3) };
  const f = (w, h, d, material, x, y, z) => box(w, h, d, material, x, y + h / 2, z, finGroup);
  const cil = (r, h, material, x, y, z) => {
    const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, 40), material);
    c.position.set(x, y + h / 2, z); c.castShadow = c.receiveShadow = true; finGroup.add(c); return c;
  };
  // El muro norte queda libre: ahí abren la puerta de entrada y la del dormitorio.
  // Cocina contra el tabique del dormitorio, pasando el giro de su puerta: heladera y mesada.
  f(0.66, 1.8, 0.7, C.acero, 4.33, 0, 1.4);
  f(0.6, 0.86, 1.55, C.blanco, 4.37, 0, 2.53); f(0.62, 0.04, 1.55, C.mesada, 4.36, 0.86, 2.53);
  f(0.35, 0.6, 1.55, C.blanco, 4.5, 1.55, 2.53);
  // Mesa redonda simple al centro
  cil(0.55, 0.04, C.madera, 2.3, 0.72, 1.9); cil(0.06, 0.72, C.negro, 2.3, 0, 1.9);
  for (const ang of [0, Math.PI / 2, Math.PI, (3 * Math.PI) / 2]) f(0.4, 0.45, 0.4, C.textil, 2.3 + Math.cos(ang) * 0.8, 0, 1.9 + Math.sin(ang) * 0.8);
  // Estar: sillón contra el muro oeste y mesa ratona
  f(1.8, 0.02, 1.6, C.textil, 1.4, 0, 3.3);
  f(0.9, 0.42, 2.0, C.sofa, 0.6, 0, 3.15); f(0.2, 0.42, 2.0, C.sofa, 0.25, 0.42, 3.15);
  f(0.5, 0.36, 0.9, C.madera, 1.6, 0, 3.15);
  f(0.4, 1.0, 0.4, C.planta, 0.45, 0, 1.45);
  // Dormitorio: solo la cama, con respaldo al muro norte
  f(1.4, 0.45, 1.9, C.textil, 6.9, 0, 1.15); f(1.4, 0.9, 0.08, C.madera, 6.9, 0, 0.18);
  f(1.4, 0.06, 0.6, C.rojo, 6.9, 0.45, 1.75);
  // Baño: vanitory e inodoro contra el muro norte, ducha en la esquina sureste
  f(0.8, 0.85, 0.42, C.madera, 7.05, 0, 2.75); f(0.5, 0.05, 0.35, C.blanco, 7.05, 0.85, 2.75);
  f(0.4, 0.42, 0.6, C.blanco, 7.95, 0, 2.85);
  f(0.85, 0.05, 0.85, C.blanco, 8.1, 0, 3.75); f(0.02, 2.0, 0.85, C.acero, 7.67, 0, 3.75);

  // ---------- Elementos de obra "hoy" ----------
  const o = (w, h, d, material, x, y, z, ry = 0) => { const b = box(w, h, d, material, x, y + h / 2, z, hoyGroup); b.rotation.y = ry; return b; };
  const O = { lona: s(0x3f4f45, 0.9), lonaAzul: s(0x3d5a80, 0.9), balde: s(0xf2f2f2, 0.5), madera: s(0xc49a6c, 0.9) };
  o(1.6, 1.0, 1.2, O.lona, 1.6, 0, 2.0, 0.2);
  o(1.8, 0.9, 0.7, O.lonaAzul, 2.0, 0, 0.45);
  o(0.7, 1.7, 0.66, C.acero, 3.5, 0, 0.36);
  o(0.6, 0.9, 0.5, O.madera, 3.4, 0, 3.0, 0.5);
  o(0.6, 0.9, 0.5, O.madera, 6.6, 0, 1.3, -0.3);
  for (const [bx, bz] of [[3.0, 0.9], [3.3, 1.1], [2.9, 1.3], [0.5, 3.9], [7.8, 3.9], [5.3, 2.9]]) {
    const c = new THREE.Mesh(new THREE.CylinderGeometry(0.15, 0.13, 0.3, 16), O.balde);
    c.position.set(bx, 0.15, bz); c.castShadow = true; hoyGroup.add(c);
  }

  // ---------- Etiquetas y cotas ----------
  const etiquetas = [];
  const etiqueta = (text, cls, pos) => {
    const el = document.createElement("div");
    el.className = cls; el.textContent = text;
    const obj = new CSS2DObject(el);
    obj.position.copy(pos);
    scene.add(obj); etiquetas.push(obj);
  };
  const cotas = new THREE.Group();
  model.add(cotas);
  for (const a of depto.ambientes) {
    const [cx, cz] = a.etiqueta;
    const r = a.rects[0];
    etiqueta(a.corto, "room-label", new THREE.Vector3(cx, 1.2, cz));
    etiqueta(`${fmt(r.ancho)} × ${fmt(r.largo)} m`, "dim-label", new THREE.Vector3(cx, 0.85, cz));
  }
  const cota = (p1, p2, text) => {
    cotas.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([p1, p2]), mat.lineaRoja));
    etiqueta(text, "dim-label", p1.clone().lerp(p2, 0.5));
  };
  cota(new THREE.Vector3(0, 0.05, -0.6), new THREE.Vector3(W, 0.05, -0.6), `${fmt(W)} m`);
  cota(new THREE.Vector3(-0.6, 0.05, 0), new THREE.Vector3(-0.6, 0.05, D), `${fmt(D)} m`);
  cota(new THREE.Vector3(W + 0.5, 0, D), new THREE.Vector3(W + 0.5, R, D), `alt. ${fmt(R)} m`);

  // ---------- Capas y transiciones ----------
  const state = { capa: null, medidas: opt.etiquetas, escaneo: false, techo: false }; // techo oculto para ver el interior desde arriba; verTecho(true) lo muestra
  const anim = [];
  const escalar = (group, show, stagger) => group.children.forEach((c, i) => {
    if (show) c.visible = true;
    anim.push({ obj: c, from: c.scale.y, to: show ? 1 : 0.0001, t0: performance.now() + (show ? i * stagger : 0), dur: 520 });
  });
  finGroup.children.forEach((c) => { c.scale.setScalar(0.0001); c.visible = false; });

  function capa(nombre) {
    if (state.capa === nombre) return;
    state.capa = nombre;
    const plano = nombre === "plano", fin = nombre === "fin";
    muros.forEach((m) => (m.material = mat.muro[nombre]));
    pisos.forEach((p) => (p.material = plano ? mat.piso.plano : fin ? (p.userData.ambiente === "bano" ? mat.piso.finBano : mat.piso.fin) : mat.piso.hoy));
    bordes.forEach((b) => (b.visible = plano));
    techo.children.forEach((t) => (t.material = plano ? mat.muro.plano : mat.tirante));
    techo.visible = plano || state.techo;
    solidos.forEach((x) => (x.visible = !plano));
    escalar(finGroup, fin, 18);
    escalar(hoyGroup, nombre === "hoy", 0);
    puertas.forEach((p) => (p.visible = fin));
    warm.intensity = fin ? 6 : 0;
    hemi.intensity = fin ? 1.7 : 0.9;
    sun.castShadow = !plano;
    cotas.visible = plano || state.medidas;
    etiquetas.forEach((e) => (e.visible = !state.escaneo && (plano || state.medidas)));
    root.dataset.capa = nombre;
  }
  function medidas(v) {
    state.medidas = v;
    cotas.visible = v || state.capa === "plano";
    etiquetas.forEach((e) => (e.visible = !state.escaneo && (v || state.capa === "plano")));
  }

  // ---------- Cámara ----------
  const vistas = { general: { pos: new THREE.Vector3(center.x + 3.5, 10, center.z + 7.5), target: center.clone() } };
  for (const a of depto.ambientes) {
    const [cx, cz] = a.etiqueta, r = Math.max(a.rects[0].ancho, a.rects[0].largo);
    vistas[a.id] = { pos: new THREE.Vector3(cx + 0.9, 4.6 + r * 0.7, cz + 2.4), target: new THREE.Vector3(cx, 0.3, cz - 0.2) };
  }
  let camAnim = null;
  let ultimaVista = "general";
  function ir(id) {
    const v = vistas[id];
    if (!v) return;
    ultimaVista = id;
    const k = camera.aspect < 0.9 ? 1.05 : camera.aspect < 1.3 ? 1.0 : 0.95; // pantallas angostas: alejar
    const p1 = v.target.clone().add(v.pos.clone().sub(v.target).multiplyScalar(k));
    camAnim = { p0: camera.position.clone(), t0c: controls.target.clone(), p1, t1: v.target.clone(), t0: performance.now(), dur: 1100 };
  }
  camera.position.copy(vistas.general.pos).add(new THREE.Vector3(3, 3, 3));
  controls.target.copy(center);
  ir("general");
  controls.addEventListener("start", () => (camAnim = null));

  // ---------- Escaneo real (Spark, se carga solo si se pide) ----------
  let splat = null;
  async function escaneo(url) {
    state.escaneo = true;
    model.visible = false;
    etiquetas.forEach((e) => (e.visible = false));
    if (!splat) {
      const { SparkRenderer, SplatMesh } = await import("@sparkjsdev/spark");
      scene.add(new SparkRenderer({ renderer }));
      splat = new SplatMesh({ url });
      splat.quaternion.set(1, 0, 0, 0); // la mayoría de los exportadores guardan Y hacia abajo
      await splat.initialized;
      scene.add(splat);
    }
    splat.visible = true;
    camAnim = null;
    controls.target.set(0, 0, 0);
    camera.position.set(0, 0.3, 2.5);
  }
  function maqueta() {
    state.escaneo = false;
    if (splat) splat.visible = false;
    model.visible = true;
    medidas(state.medidas);
    ir("general");
  }

  // ---------- Render ----------
  function resize() {
    const r = host.getBoundingClientRect();
    if (!r.width || !r.height) return;
    renderer.setSize(r.width, r.height, false);
    labels.setSize(r.width, r.height);
    camera.aspect = r.width / r.height;
    camera.fov = camera.aspect < 0.9 ? 55 : 42;
    camera.updateProjectionMatrix();
  }
  new ResizeObserver(() => { resize(); if (!state.escaneo) ir(ultimaVista); pedir(); }).observe(host);
  resize();

  // Dibuja solo cuando algo cambia (cámara, animaciones, escaneo): ahorra batería y CPU.
  let pendiente = 3;
  const pedir = () => { pendiente = Math.max(pendiente, 2); };
  controls.addEventListener("change", pedir);
  let enPantalla = true;
  new IntersectionObserver(([e]) => { enPantalla = e.isIntersecting; if (enPantalla) pedir(); }).observe(root);
  function frame(now) {
    requestAnimationFrame(frame);
    if (!enPantalla || document.hidden) return;
    if (anim.length || camAnim || state.escaneo) pendiente = Math.max(pendiente, 1);
    for (let i = anim.length - 1; i >= 0; i--) {
      const a = anim[i];
      const t = Math.min(1, Math.max(0, (now - a.t0) / a.dur));
      const v = a.from + (a.to - a.from) * ease(t);
      a.obj.scale.set(v < 0.01 ? 0.0001 : 0.6 + 0.4 * v, Math.max(v, 0.0001), v < 0.01 ? 0.0001 : 0.6 + 0.4 * v);
      if (t >= 1) { if (a.to < 0.01) a.obj.visible = false; anim.splice(i, 1); }
    }
    if (camAnim) {
      const k = ease(Math.min(1, (now - camAnim.t0) / camAnim.dur));
      camera.position.lerpVectors(camAnim.p0, camAnim.p1, k);
      controls.target.lerpVectors(camAnim.t0c, camAnim.t1, k);
      if (k >= 1) camAnim = null;
    }
    controls.update();
    if (pendiente <= 0) return;
    pendiente--;
    renderer.render(scene, camera);
    labels.render(scene, camera);
  }
  capa(opt.capa);
  requestAnimationFrame(frame);

  function verTecho(v) { state.techo = v; techo.visible = v || state.capa === "plano"; }
  const conDibujo = (fn) => (...args) => { const r = fn(...args); pedir(); if (r && r.then) r.then(pedir, pedir); return r; };
  return {
    capa: conDibujo(capa), medidas: conDibujo(medidas), ir: conDibujo(ir), verTecho: conDibujo(verTecho),
    escaneo: conDibujo(escaneo), maqueta: conDibujo(maqueta), get estado() { return { ...state }; },
  };
}
