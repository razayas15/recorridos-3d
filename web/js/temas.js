// Movimiento de los temas "cielo" y "cine": cabecera al bajar, imágenes que cambian
// de tamaño con el scroll, galería horizontal y contador de la animación de entrada.
(function () {
  "use strict";
  const quieto = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const body = document.body;
  const html = document.documentElement;

  // Animación de entrada: contador 000 → 100 y se libera el scroll al terminar.
  if (html.classList.contains("con-intro")) {
    const num = document.querySelector("[data-intro-num]");
    const dura = 1400;
    const t0 = performance.now();
    if (num) {
      const paso = (t) => {
        const p = Math.min(1, (t - t0) / dura);
        num.textContent = String(Math.round(100 * (1 - Math.pow(1 - p, 3)))).padStart(3, "0");
        if (p < 1) requestAnimationFrame(paso);
      };
      requestAnimationFrame(paso);
    }
    const lenis = window.__lenis;
    if (lenis) lenis.stop();
    setTimeout(() => {
      body.style.overflow = "visible";
      if (lenis) lenis.start();
      const intro = document.querySelector(".intro");
      if (intro) setTimeout(() => (intro.style.display = "none"), 900);
    }, body.classList.contains("tema-cine") ? 1500 : 1700);
    document.querySelector(".intro")?.addEventListener("click", () => {
      html.classList.remove("con-intro");
      body.style.overflow = "visible";
      if (lenis) lenis.start();
    });
  }

  const escalas = Array.from(document.querySelectorAll("[data-escala]"));
  const galeria = document.querySelector("[data-horizontal]");
  const pista = galeria && galeria.querySelector(".k-pista");
  const grande = window.matchMedia("(min-width: 861px)");
  let alto = 0;

  function prepararGaleria() {
    if (!galeria || !pista) return;
    const activa = grande.matches && !quieto;
    galeria.classList.toggle("horizontal-on", activa);
    if (!activa) { galeria.style.height = ""; pista.style.removeProperty("--x"); return; }
    galeria.style.height = "";
    const sobra = pista.scrollWidth - window.innerWidth;
    alto = Math.max(0, sobra);
    galeria.style.height = window.innerHeight + alto + "px";
  }

  let pendiente = false;
  function dibujar() {
    pendiente = false;
    const vh = window.innerHeight;
    body.classList.toggle("scrolled", window.scrollY > 40);
    if (!quieto) {
      for (const el of escalas) {
        const r = el.getBoundingClientRect();
        if (r.bottom < -100 || r.top > vh + 100) continue;
        // 0 cuando asoma abajo, 1 cuando su centro llega al medio de la pantalla
        const p = Math.min(1, Math.max(0, (vh - r.top) / (vh * 0.5 + r.height * 0.5)));
        el.style.setProperty("--s", (0.86 + 0.14 * p).toFixed(4));
      }
    }
    if (galeria && galeria.classList.contains("horizontal-on")) {
      const r = galeria.getBoundingClientRect();
      const p = Math.min(1, Math.max(0, -r.top / Math.max(1, alto)));
      pista.style.setProperty("--x", (-alto * p).toFixed(1) + "px");
    }
  }
  function pedir() { if (!pendiente) { pendiente = true; requestAnimationFrame(dibujar); } }

  prepararGaleria();
  dibujar();
  window.addEventListener("scroll", pedir, { passive: true });
  window.addEventListener("resize", () => { prepararGaleria(); pedir(); });
  window.addEventListener("load", () => { prepararGaleria(); pedir(); });
})();
