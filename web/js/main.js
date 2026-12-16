// Motor de scroll del prototipo (inspirado en el de studio74dev.com.ar):
// scroll suave con Lenis solo con mouse, revelado al entrar, frases que se encienden
// palabra por palabra, parallax en imágenes y barra que toma el tema de la sección.
(function () {
  "use strict";
  const doc = document.documentElement;
  const quieto = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  doc.classList.add("js");

  // Scroll suave (solo mouse/trackpad y con movimiento permitido)
  let lenis = null;
  if (!quieto && window.Lenis && window.matchMedia("(pointer: fine)").matches) {
    lenis = new window.Lenis({ autoRaf: true, lerp: 0.09, anchors: { offset: -70 } });
  }
  window.__lenis = lenis;

  // Menú en celular
  const toggle = document.querySelector(".nav-toggle");
  const nav = document.querySelector(".nav");
  if (toggle && nav) {
    toggle.addEventListener("click", () => {
      const abierto = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(abierto));
    });
    nav.querySelectorAll("a").forEach((a) => a.addEventListener("click", () => {
      nav.classList.remove("open");
      toggle.setAttribute("aria-expanded", "false");
    }));
  }

  // Frases que se encienden palabra por palabra
  document.querySelectorAll(".enunciado").forEach((el) => {
    const palabras = el.textContent.trim().split(/\s+/);
    const texto = el.textContent.trim();
    el.textContent = "";
    const lectura = document.createElement("span");
    lectura.className = "visually-hidden";
    lectura.textContent = texto;
    el.append(lectura);
    palabras.forEach((w, i) => {
      const s = document.createElement("span");
      s.className = "enunciado__p";
      s.setAttribute("aria-hidden", "true");
      s.dataset.p = (i / Math.max(1, palabras.length - 1)).toFixed(3);
      s.textContent = w;
      el.append(s, i < palabras.length - 1 ? " " : "");
    });
  });

  // Revelado al entrar
  const io = new IntersectionObserver(
    (lista) => lista.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
    }),
    { rootMargin: "0px 0px -12% 0px" }
  );
  document.querySelectorAll(".reveal, .reveal-mask").forEach((el) => (quieto ? el.classList.add("in") : io.observe(el)));

  // Contadores
  const contar = new IntersectionObserver((lista) => lista.forEach((e) => {
    if (!e.isIntersecting) return;
    contar.unobserve(e.target);
    const fin = parseFloat(e.target.dataset.contar);
    const dec = (e.target.dataset.contar.split(".")[1] || "").length;
    const t0 = performance.now();
    const paso = (t) => {
      const k = Math.min(1, (t - t0) / 1400);
      e.target.textContent = (fin * (1 - Math.pow(1 - k, 3))).toLocaleString("es-AR", { minimumFractionDigits: dec, maximumFractionDigits: dec });
      if (k < 1) requestAnimationFrame(paso);
    };
    requestAnimationFrame(paso);
  }), { threshold: 0.6 });
  document.querySelectorAll("[data-contar]").forEach((el) => contar.observe(el));

  // Comparador antes / después
  document.querySelectorAll(".compare").forEach((c) => {
    const input = c.querySelector("input");
    const set = (v) => c.style.setProperty("--pos", v + "%");
    input.addEventListener("input", () => set(input.value));
    set(input.value);
  });

  // Bucle de scroll: parallax, palabras, tema de la barra, WhatsApp flotante
  const header = document.querySelector(".header");
  const temas = Array.from(document.querySelectorAll("main [data-tema]"));
  const parallax = Array.from(document.querySelectorAll("[data-speed]"));
  const enunciados = Array.from(document.querySelectorAll(".enunciado"));
  const wa = document.querySelector(".wa-float");
  const portada = document.querySelector("[data-portada]");
  let pendiente = false;

  function pintar() {
    pendiente = false;
    const vh = window.innerHeight;
    if (!quieto) {
      for (const el of parallax) {
        const r = el.getBoundingClientRect();
        if (r.bottom < -200 || r.top > vh + 200) continue;
        const centro = r.top + r.height / 2 - vh / 2;
        el.style.transform = `translate3d(0, ${(-centro * parseFloat(el.dataset.speed)).toFixed(1)}px, 0)`;
      }
    }
    for (const el of enunciados) {
      const r = el.getBoundingClientRect();
      const avance = Math.min(1, Math.max(0, (vh * 0.85 - r.top) / (vh * 0.55)));
      el.querySelectorAll(".enunciado__p").forEach((s) => s.classList.toggle("on", quieto || parseFloat(s.dataset.p) <= avance));
    }
    if (header) {
      const bajo = header.offsetHeight / 2;
      const actual = temas.find((t) => { const r = t.getBoundingClientRect(); return r.top <= bajo && r.bottom > bajo; });
      header.dataset.tema = actual ? actual.dataset.tema : "noche";
    }
    if (wa && portada) wa.classList.toggle("is-visible", portada.getBoundingClientRect().bottom < vh * 0.5);
  }
  const pedir = () => { if (!pendiente) { pendiente = true; requestAnimationFrame(pintar); } };
  window.addEventListener("scroll", pedir, { passive: true });
  window.addEventListener("resize", pedir);
  pintar();
  window.__pedirScroll = pedir;
})();
