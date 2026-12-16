// Contador propio de vistas y consultas por unidad. Sin cookies, sin IP y sin datos personales:
// solo suma por día cuántas veces se vio cada unidad y cuántas veces se tocó WhatsApp (o mail).
// Respeta "No rastrear" del navegador. Los números quedan en la base D1 del proyecto.
(function () {
  "use strict";
  if (navigator.doNotTrack === "1" || window.doNotTrack === "1") return;
  if (/^(localhost|127\.)/.test(location.hostname)) return;

  const body = document.body;
  const sitio = body.dataset.cliente || body.dataset.sitio || "distefano";
  const unidadPagina = body.dataset.unidad || "portada";

  // De dónde llegó: ?c=instagram en los links que se comparten; si no, el sitio que lo trajo.
  function canal() {
    const q = new URLSearchParams(location.search);
    const c = q.get("c") || q.get("utm_source");
    if (c) return c;
    if (window.top !== window.self) return "embebido";
    let host = "";
    try { host = new URL(document.referrer).hostname; } catch (_) { /* sin referente */ }
    if (!host || host === location.hostname) return "directo";
    const conocidos = ["instagram", "facebook", "google", "whatsapp", "tiktok", "linkedin", "xintel", "amaira", "tokko", "zonaprop", "argenprop", "mercadolibre"];
    return conocidos.find((k) => host.includes(k)) || host;
  }
  const origen = canal();

  function enviar(tipo, unidad) {
    const datos = JSON.stringify({ sitio, unidad: unidad || unidadPagina, tipo, canal: origen });
    try {
      if (navigator.sendBeacon) navigator.sendBeacon("/api/ev", new Blob([datos], { type: "application/json" }));
      else fetch("/api/ev", { method: "POST", body: datos, keepalive: true, headers: { "content-type": "application/json" } });
    } catch (_) { /* nunca romper la página por medir */ }
  }
  const unidadDe = (el) => (el && el.closest("[data-unidad]") ? el.closest("[data-unidad]").dataset.unidad : unidadPagina);

  // Una vista por unidad y por visita (se guarda solo en esta pestaña, no es una cookie).
  const clave = "visto-" + sitio + "-" + unidadPagina;
  try {
    if (!sessionStorage.getItem(clave)) { sessionStorage.setItem(clave, "1"); enviar("vista"); }
  } catch (_) { enviar("vista"); }

  document.addEventListener("click", (ev) => {
    const a = ev.target.closest("a[href]");
    if (a) {
      const href = a.getAttribute("href");
      if (/wa\.me|api\.whatsapp|whatsapp:/.test(href)) enviar("whatsapp", unidadDe(a));
      else if (/^tel:/.test(href)) enviar("llamada", unidadDe(a));
      else if (/^mailto:/.test(href)) enviar("mail", unidadDe(a));
      else if (a.dataset.medir) enviar(a.dataset.medir, unidadDe(a));
      return;
    }
    const b = ev.target.closest("form[data-consulta] [data-via]");
    if (b && b.form && b.form.checkValidity()) enviar(b.dataset.via === "mail" ? "mail" : "whatsapp", unidadDe(b));
  }, true);
})();
