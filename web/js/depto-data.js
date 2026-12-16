// Datos de la unidad del prototipo (depto en obra, planta alta).
// IMPORTANTE: medidas tomadas de un plano aproximado que armó el dueño (16/12/2026),
//   no medidas con cinta.
// Reemplazar por medidas con cinta (ver docs/guia-captura.md) y poner medidasConfirmadas en true.
// Unidades: metros. Eje x = ancho (oeste → este), eje z = profundidad (norte → sur).

export const depto = {
  nombre: "Departamento en obra",
  subtitulo: "Planta alta · 2 ambientes",
  localidad: "Pinamar",
  medidasConfirmadas: false,
  alturaMuro: 2.5, // altura de muros laterales
  alturaCumbrera: 3.4, // techo a dos aguas con tirantes de madera a la vista
  cumbreraZ: 2.1, // posición de la cumbrera sobre el eje z

  // Escaneo real (Gaussian Splatting). Cuando esté listo, poner la ruta del archivo
  // exportado de KIRI Engine / SuperSplat, por ejemplo "assets/splat/depto.sog".
  // También se puede probar sin tocar código: ficha.html?splat=URL
  splat: null,

  // Ambientes. Los que tienen forma de L se arman con varios rectángulos (rects).
  // `medidas` es el texto que se muestra; `etiqueta` es dónde va el nombre en el 3D.
  ambientes: [
    { id: "living", nombre: "Living, comedor y cocina", corto: "Living", medidas: "4,75 × 4,20 m + paso al baño",
      rects: [{ x: 0, z: 0, ancho: 4.75, largo: 4.2 }, { x: 4.75, z: 3.35, ancho: 1.8, largo: 0.85 }], etiqueta: [2.4, 2.0] },
    { id: "dormitorio", nombre: "Dormitorio", corto: "Dormitorio", medidas: "3,80 × 2,45 m + nicho de placard",
      rects: [{ x: 4.75, z: 0, ancho: 3.8, largo: 2.45 }, { x: 4.75, z: 2.45, ancho: 1.8, largo: 0.9 }], etiqueta: [6.65, 1.2] },
    { id: "bano", nombre: "Baño", corto: "Baño", medidas: "2,00 × 1,75 m",
      rects: [{ x: 6.55, z: 2.45, ancho: 2.0, largo: 1.75 }], etiqueta: [7.55, 3.3] },
  ],

  // Muros: tramo de (x1,z1) a (x2,z2). Aberturas medidas desde el inicio del tramo.
  // Tomado del plano que pasó el dueño (16/12/2026): 8,97 × 4,64 m por fuera.
  muros: [
    // Perímetro
    { a: [0, 0], b: [8.55, 0], esp: 0.25, aberturas: [] },
    { a: [8.55, 0], b: [8.55, 4.2], esp: 0.25, aberturas: [{ tipo: "ventana", desde: 0.3, ancho: 1.55, alto: 1.1, antepecho: 1.0 }] },
    { a: [8.55, 4.2], b: [0, 4.2], esp: 0.25, aberturas: [{ tipo: "ventana", desde: 5.35, ancho: 1.55, alto: 1.1, antepecho: 1.0 }] },
    { a: [0, 4.2], b: [0, 0], esp: 0.25, aberturas: [{ tipo: "puerta", desde: 3.25, ancho: 0.9, alto: 2.05, nota: "Entrada" }] },
    // Interiores
    { a: [4.75, 0], b: [4.75, 3.35], esp: 0.15, aberturas: [{ tipo: "puerta", desde: 0.05, ancho: 0.8, alto: 2.05 }] },
    { a: [4.75, 3.35], b: [6.55, 3.35], esp: 0.15, aberturas: [] },
    { a: [6.55, 2.45], b: [6.55, 4.2], esp: 0.15, aberturas: [{ tipo: "puerta", desde: 0.95, ancho: 0.75, alto: 2.05 }] },
    { a: [6.55, 2.45], b: [8.55, 2.45], esp: 0.15, aberturas: [] },
  ],

  // Fotos reales de hoy (sin datos de ubicación: se les quitó el EXIF)
  fotos: [
    { src: "img/obra-living-1.webp", texto: "Ambiente principal, hoy" },
    { src: "img/obra-living-2.webp", texto: "Cocina y heladera, hoy" },
    { src: "img/obra-living-3.webp", texto: "Techo de tirantes a la vista" },
    { src: "img/obra-dormitorio.webp", texto: "Dormitorio, hoy" },
    { src: "img/obra-bano.webp", texto: "Baño con desagües listos" },
  ],
};

export const superficie = (a) => +a.rects.reduce((t, r) => t + r.ancho * r.largo, 0).toFixed(2);
export const superficieTotal = () => +depto.ambientes.reduce((s, a) => s + superficie(a), 0).toFixed(1);
export const fmt = (n) => n.toLocaleString("es-AR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
