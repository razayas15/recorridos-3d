// Datos de la unidad del prototipo (depto en obra, planta alta).
// IMPORTANTE: medidas ESTIMADAS por el dueño a ojo (16/12/2026):
//   living ~3 × 5 m, pasillo 1,40 m de paso, baño ~2 × 2 m, dormitorio ~2 × 3 m.
// Reemplazar por medidas con cinta (ver docs/guia-captura.md) y poner medidasConfirmadas en true.
// Unidades: metros. Eje x = ancho (oeste → este), eje z = profundidad (norte → sur).

export const depto = {
  nombre: "Departamento en obra",
  subtitulo: "Planta alta · 2 ambientes",
  localidad: "Pinamar",
  medidasConfirmadas: false,
  alturaMuro: 2.5, // altura de muros laterales
  alturaCumbrera: 3.4, // techo a dos aguas con tirantes de madera a la vista
  cumbreraZ: 2.5, // posición de la cumbrera sobre el eje z

  // Escaneo real (Gaussian Splatting). Cuando esté listo, poner la ruta del archivo
  // exportado de KIRI Engine / SuperSplat, por ejemplo "assets/splat/depto.sog".
  // También se puede probar sin tocar código: ficha.html?splat=URL
  splat: null,

  ambientes: [
    { id: "living", nombre: "Living, comedor y cocina", corto: "Living", x: 0, z: 0, ancho: 3.0, largo: 5.0 },
    { id: "pasillo", nombre: "Pasillo", corto: "Pasillo", x: 3.0, z: 0, ancho: 1.4, largo: 5.0 },
    { id: "bano", nombre: "Baño", corto: "Baño", x: 4.4, z: 0, ancho: 2.0, largo: 2.0 },
    { id: "dormitorio", nombre: "Dormitorio", corto: "Dormitorio", x: 4.4, z: 2.0, ancho: 2.0, largo: 3.0 },
  ],

  // Muros: tramo de (x1,z1) a (x2,z2). Aberturas medidas desde el inicio del tramo.
  muros: [
    // Perímetro
    { a: [0, 0], b: [6.4, 0], esp: 0.2, aberturas: [
      { tipo: "ventana", desde: 0.75, ancho: 1.5, alto: 1.1, antepecho: 1.0 },
      { tipo: "ventana", desde: 5.2, ancho: 0.5, alto: 0.5, antepecho: 1.7 },
    ] },
    { a: [6.4, 0], b: [6.4, 5], esp: 0.2, aberturas: [{ tipo: "ventana", desde: 3.0, ancho: 1.2, alto: 1.1, antepecho: 1.0 }] },
    { a: [6.4, 5], b: [0, 5], esp: 0.2, aberturas: [{ tipo: "puerta", desde: 4.5, ancho: 0.9, alto: 2.05 }] },
    { a: [0, 5], b: [0, 0], esp: 0.2, aberturas: [{ tipo: "ventana", desde: 1.6, ancho: 1.2, alto: 1.1, antepecho: 1.0 }] },
    // Interiores
    { a: [3, 0], b: [3, 5], esp: 0.15, aberturas: [{ tipo: "paso", desde: 3.4, ancho: 1.1, alto: 2.05 }] },
    { a: [4.4, 0], b: [4.4, 5], esp: 0.15, aberturas: [
      { tipo: "puerta", desde: 0.7, ancho: 0.7, alto: 2.05 },
      { tipo: "puerta", desde: 3.0, ancho: 0.8, alto: 2.05 },
    ] },
    { a: [4.4, 2], b: [6.4, 2], esp: 0.15, aberturas: [] },
  ],

  // Fotos reales de hoy (sin datos de ubicación: se les quitó el EXIF)
  fotos: [
    { src: "img/obra-living-1.jpg", texto: "Ambiente principal, hoy" },
    { src: "img/obra-living-2.jpg", texto: "Cocina y heladera, hoy" },
    { src: "img/obra-living-3.jpg", texto: "Techo de tirantes a la vista" },
    { src: "img/obra-dormitorio.jpg", texto: "Dormitorio, hoy" },
    { src: "img/obra-bano.jpg", texto: "Baño con desagües listos" },
  ],
};

export const superficie = (a) => +(a.ancho * a.largo).toFixed(2);
export const superficieTotal = () => +depto.ambientes.reduce((s, a) => s + superficie(a), 0).toFixed(1);
export const fmt = (n) => n.toLocaleString("es-AR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
