// Historia sticky de la landing: el visor 3D se carga recién cuando la sección se acerca a la pantalla
// y cambia según el paso que se está leyendo. Cada paso puede pedir:
//   data-step="hoy|plano|fin"  capa del modelo
//   data-ir="living|dormitorio|bano|general"  ambiente al que va la cámara (opcional)
//   data-medidas="1|0"  forzar cotas visibles u ocultas (por defecto, solo en "plano")
//   data-label="texto"  etiqueta que se muestra sobre el visor
const root = document.getElementById("visor-home");
if (root) {
  const nombres = { hoy: "01 · Hoy", plano: "02 · Medidas", fin: "03 · Cómo va a quedar" };
  const label = root.querySelector("[data-step-label]");
  const steps = [...document.querySelectorAll(".story-steps .step")];
  let visor = null;
  let actual = steps[0];
  const aplicar = () => {
    if (!visor || !actual) return;
    const d = actual.dataset;
    visor.capa(d.step);
    visor.medidas(d.medidas ? d.medidas === "1" : d.step === "plano");
    visor.ir(d.ir || "general");
  };
  const cerca = new IntersectionObserver(async ([e]) => {
    if (!e.isIntersecting) return;
    cerca.disconnect();
    const { crearVisor } = await import("./visor.js");
    const d = actual.dataset;
    visor = crearVisor(root, { interactivo: false, autoRotar: !root.hasAttribute("data-quieto"), capa: d.step, etiquetas: false });
    aplicar();
  }, { rootMargin: "800px 0px" });
  cerca.observe(root);
  const io = new IntersectionObserver((lista) => lista.forEach((e) => {
    if (!e.isIntersecting) return;
    steps.forEach((s) => s.classList.toggle("on", s === e.target));
    actual = e.target;
    if (label) label.textContent = actual.dataset.label || nombres[actual.dataset.step];
    aplicar();
  }), { rootMargin: "-45% 0px -45% 0px" });
  steps.forEach((s) => io.observe(s));
}

// Video vertical: se carga y reproduce solo al tocar play (no pesa en la primera carga).
document.querySelectorAll(".reel-phone").forEach((tel) => {
  const video = tel.querySelector("video");
  const boton = tel.querySelector(".reel-play");
  boton.addEventListener("click", () => {
    if (video.paused) { video.play(); tel.classList.add("on"); } else { video.pause(); tel.classList.remove("on"); }
  });
  video.addEventListener("click", () => boton.click());
});
