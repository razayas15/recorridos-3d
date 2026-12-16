// Recibe los eventos de web/js/medir.js y suma uno al contador del día.
// No guarda IP, navegador ni nada que identifique a la persona.
const TIPOS = new Set(["vista", "whatsapp", "mail", "llamada", "ficha", "recorrido"]);
const limpio = (v, max = 60) => String(v || "").toLowerCase().replace(/[^a-z0-9.\-]/g, "-").slice(0, max);

export async function onRequestPost({ request, env }) {
  const listo = new Response(null, { status: 204, headers: { "x-robots-tag": "noindex" } });
  if (!env.DB) return listo;
  let d;
  try { d = await request.json(); } catch (_) { return listo; }
  const tipo = limpio(d.tipo, 20);
  if (!TIPOS.has(tipo)) return listo;
  const sitio = limpio(d.sitio, 40) || "desconocido";
  const unidad = limpio(d.unidad) || "portada";
  const canal = limpio(d.canal, 40) || "directo";
  const dia = new Date().toISOString().slice(0, 10);
  try {
    await env.DB.prepare(
      "INSERT INTO eventos (dia, sitio, unidad, tipo, canal, n) VALUES (?1, ?2, ?3, ?4, ?5, 1) " +
      "ON CONFLICT (dia, sitio, unidad, tipo, canal) DO UPDATE SET n = n + 1"
    ).bind(dia, sitio, unidad, tipo, canal).run();
  } catch (_) { /* si la base falla, la página sigue igual */ }
  return listo;
}

export function onRequest() {
  return new Response("Método no permitido", { status: 405, headers: { allow: "POST" } });
}
