// Historia sticky de la landing: el visor 3D se carga recién cuando la sección se acerca a la pantalla
// y cambia de capa (hoy, medidas, cómo va a quedar) según el paso que se está leyendo.
const root = document.getElementById("visor-home");
if (root) {
  const nombres = { hoy: "01 · Hoy", plano: "02 · Medidas", fin: "03 · Cómo va a quedar" };
  const label = root.querySelector("[data-step-label]");
  const steps = [...document.querySelectorAll(".story-steps .step")];
  let visor = null;
  let capaActual = "hoy";
  const aplicar = () => { if (!visor) return; visor.capa(capaActual); visor.medidas(capaActual === "plano"); };
  const cerca = new IntersectionObserver(async ([e]) => {
    if (!e.isIntersecting) return;
    cerca.disconnect();
    const { crearVisor } = await import("./visor.js");
    visor = crearVisor(root, { interactivo: false, autoRotar: true, capa: capaActual, etiquetas: false });
    aplicar();
  }, { rootMargin: "800px 0px" });
  cerca.observe(root);
  const io = new IntersectionObserver((lista) => lista.forEach((e) => {
    if (!e.isIntersecting) return;
    steps.forEach((s) => s.classList.toggle("on", s === e.target));
    capaActual = e.target.dataset.step;
    label.textContent = nombres[capaActual];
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
