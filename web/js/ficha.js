import { crearVisor } from "./visor.js";
import { depto, superficie, superficieTotal, fmt } from "./depto-data.js";

const root = document.getElementById("viewer");
const fSup = document.getElementById("f-sup");
if (fSup) fSup.textContent = Math.round(superficieTotal());
// Primero se pinta la página y después se arma el 3D (mejor primera carga en celulares).
await new Promise((r) => requestAnimationFrame(() => setTimeout(r, 0)));
const visor = crearVisor(root, { interactivo: true, capa: "hoy", etiquetas: true });

// Datos de cabecera

// Botones de ambientes
const rooms = root.querySelector(".rooms");
for (const a of depto.ambientes) {
  const b = document.createElement("button");
  b.className = "chip";
  b.dataset.room = a.id;
  b.textContent = a.corto;
  rooms.appendChild(b);
}
rooms.addEventListener("click", (e) => {
  const b = e.target.closest(".chip");
  if (!b) return;
  rooms.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c === b));
  visor.ir(b.dataset.room);
});

// Capas
const disclaimer = root.querySelector(".disclaimer");
root.querySelectorAll("[data-capa]").forEach((b) => b.addEventListener("click", () => {
  root.querySelectorAll("[data-capa]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
  if (visor.estado.escaneo) setVista("maqueta");
  visor.capa(b.dataset.capa);
  disclaimer.hidden = b.dataset.capa !== "fin";
}));

// Vista: maqueta o escaneo real
const placeholder = root.querySelector(".placeholder");
const loading = root.querySelector(".loading");
const splatUrl = new URLSearchParams(location.search).get("splat") || depto.splat;
let vistaPedida = "maqueta";
// Sin escaneo cargado, el MVP muestra solo la maqueta: se ocultan los botones de vista.
if (!splatUrl) root.querySelectorAll("[data-vista]").forEach((b) => { b.hidden = true; });
async function setVista(v) {
  vistaPedida = v;
  root.querySelectorAll("[data-vista]").forEach((x) => x.setAttribute("aria-pressed", String(x.dataset.vista === v)));
  rooms.hidden = v !== "maqueta";
  if (v === "maqueta") { placeholder.classList.remove("show"); loading.hidden = true; visor.maqueta(); return; }
  if (!splatUrl) { placeholder.classList.add("show"); return; }
  loading.hidden = false; loading.textContent = "Cargando escaneo 3D…";
  try {
    await visor.escaneo(splatUrl);
    loading.hidden = true;
    if (vistaPedida !== "escaneo") visor.maqueta(); // se cambió de vista mientras cargaba
  } catch (err) {
    console.error(err);
    loading.textContent = "No se pudo cargar el escaneo.";
  }
}
root.querySelectorAll("[data-vista]").forEach((b) => b.addEventListener("click", () => setVista(b.dataset.vista)));
root.querySelector("[data-volver]").addEventListener("click", () => setVista("maqueta"));
root.querySelector("[data-medidas]").addEventListener("click", (e) => {
  const on = e.currentTarget.getAttribute("aria-pressed") !== "true";
  e.currentTarget.setAttribute("aria-pressed", String(on));
  visor.medidas(on);
});

// Tabla de medidas
const tbody = document.getElementById("tabla-medidas");
if (tbody) {
for (const a of depto.ambientes) {
  const tr = document.createElement("tr");
  tr.innerHTML = `<td>${a.nombre}</td><td class="num">${a.medidas}</td><td class="num">${fmt(superficie(a))} m²</td><td><button class="link" data-ver="${a.id}">Ver en 3D</button></td>`;
  tbody.appendChild(tr);
}
const total = document.createElement("tr");
total.className = "total";
total.innerHTML = `<td>Total aprox.</td><td></td><td class="num">${fmt(superficieTotal())} m²</td><td></td>`;
tbody.appendChild(total);
tbody.addEventListener("click", (e) => {
  const b = e.target.closest("[data-ver]");
  if (!b) return;
  document.getElementById("visor").scrollIntoView({ behavior: "smooth" });
  rooms.querySelector(`[data-room="${b.dataset.ver}"]`)?.click();
});
}

// Plano esquemático en SVG (se dibuja con los mismos datos que el 3D)
(function plano() {
  const host = document.getElementById("plano-svg");
  if (!host) return; // la página "tour" no tiene plano
  const W = Math.max(...depto.muros.flatMap((m) => [m.a[0], m.b[0]]));
  const D = Math.max(...depto.muros.flatMap((m) => [m.a[1], m.b[1]]));
  const pad = 0.9, k = 60;
  const sx = (x) => (x + pad) * k, sz = (z) => (z + pad) * k;
  let s = `<svg viewBox="0 0 ${(W + pad * 2) * k} ${(D + pad * 2) * k}" role="img" aria-label="Plano esquemático">`;
  s += `<defs><pattern id="g" width="${k / 2}" height="${k / 2}" patternUnits="userSpaceOnUse"><path d="M ${k / 2} 0 L 0 0 0 ${k / 2}" fill="none" stroke="#e8e4dd" stroke-width="1"/></pattern></defs>`;
  s += `<rect width="100%" height="100%" fill="url(#g)"/>`;
  for (const a of depto.ambientes) {
    for (const r of a.rects) s += `<rect x="${sx(r.x)}" y="${sz(r.z)}" width="${r.ancho * k}" height="${r.largo * k}" fill="#faf8f4"/>`;
    const [cx, cz] = a.etiqueta, r0 = a.rects[0];
    s += `<text x="${sx(cx)}" y="${sz(cz) - 6}" text-anchor="middle" font-size="15" font-weight="600" fill="#161c26" font-family="Fira Sans">${a.corto.toUpperCase()}</text>`;
    s += `<text x="${sx(cx)}" y="${sz(cz) + 14}" text-anchor="middle" font-size="13" fill="#a70013" font-family="Fira Sans">${fmt(r0.ancho)} × ${fmt(r0.largo)}</text>`;
  }
  for (const m of depto.muros) {
    const [x1, z1] = m.a, [x2, z2] = m.b;
    s += `<line x1="${sx(x1)}" y1="${sz(z1)}" x2="${sx(x2)}" y2="${sz(z2)}" stroke="#161c26" stroke-width="${m.esp * k}" stroke-linecap="square"/>`;
    const len = Math.hypot(x2 - x1, z2 - z1), ux = (x2 - x1) / len, uz = (z2 - z1) / len;
    for (const o of m.aberturas) {
      const ax = x1 + ux * o.desde, az = z1 + uz * o.desde, bx = ax + ux * o.ancho, bz = az + uz * o.ancho;
      const color = o.tipo === "ventana" ? "#7fb3d5" : "#faf8f4";
      s += `<line x1="${sx(ax)}" y1="${sz(az)}" x2="${sx(bx)}" y2="${sz(bz)}" stroke="${color}" stroke-width="${m.esp * k - 4}"/>`;
    }
  }
  s += `<line x1="${sx(0)}" y1="${sz(-0.5)}" x2="${sx(W)}" y2="${sz(-0.5)}" stroke="#a70013"/><text x="${sx(W / 2)}" y="${sz(-0.5) - 8}" text-anchor="middle" font-size="13" fill="#a70013" font-family="Fira Sans">${fmt(W)} m</text>`;
  s += `<line x1="${sx(-0.5)}" y1="${sz(0)}" x2="${sx(-0.5)}" y2="${sz(D)}" stroke="#a70013"/><text x="${sx(-0.5) - 8}" y="${sz(D / 2)}" text-anchor="middle" font-size="13" fill="#a70013" font-family="Fira Sans" transform="rotate(-90 ${sx(-0.5) - 8} ${sz(D / 2)})">${fmt(D)} m</text>`;
  s += `</svg>`;
  host.innerHTML = s;
})();
