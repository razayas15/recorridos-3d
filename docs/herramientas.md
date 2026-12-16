# Herramientas para el prototipo (relevadas el 16/12/2026)

Criterio: gratis o casi gratis, que funcione con el celular que ya tenemos y que el resultado se vea en cualquier navegador sin instalar nada. Precios en dólares: verificar antes de pagar (evidencia media, web del proveedor).

## 1. Captura con celular (iPhone 13, sin LiDAR, a partir de video)
| Herramienta | Para qué | Costo | Nota |
|---|---|---|---|
| KIRI Engine | Gaussian Splatting a partir de un video subido | Plan gratis con límites | Admite subir video para 3DGS. Primera opción. |
| Polycam (web) | Splat o fotogrametría a partir de fotos o video existentes | Plan gratis con límites | Segunda opción; algunas exportaciones piden plan pago (a validar). |
| Scaniverse (Niantic) | Splat capturado en vivo desde la app | Gratis | Alternativa si el video no rinde: se escanea en el momento. |

Cómo grabar: ver [guia-captura.md](guia-captura.md).

## 2. Edición y compresión
| Herramienta | Para qué | Costo |
|---|---|---|
| SuperSplat Editor (PlayCanvas) | Limpiar ruido, recortar, orientar, comprimir a SOG y publicar | Gratis, código abierto |

## 3. Visor en la web
| Opción | Ventaja | Desventaja |
|---|---|---|
| SuperSplat Viewer (autoalojado) | Listo para usar, modo caminar, archivo comprimido SOG | Menos control del diseño |
| Spark (three.js) | Control total, se integra con la maqueta, código abierto | Más trabajo de programación |

Decisión propuesta: empezar con SuperSplat Viewer embebido en un iframe (rápido) y pasar a Spark si necesitamos personalizar (puntos de interés, botones por ambiente).

## 4. "Cómo va a quedar" (desde medidas y fotos)
| Herramienta | Para qué | Costo |
|---|---|---|
| Sweet Home 3D | Modelo desde medidas, amoblado, exporta | Gratis, código abierto |
| Planner 5D | Más lindo y rápido, renders | Gratis con límites |
| Blender | Ajustes finos y renders de calidad | Gratis |
| IA de imagen (ChatGPT u otra) | Ambientes terminados a partir de fotos reales, respetando medidas | Gratis o plan existente |

Toda imagen generada con IA se marca como "imagen ilustrativa" en la ficha.

## 5. Publicación
- GitHub Pages o Cloudflare Pages para la maqueta (gratis).
- Archivos 3D comprimidos (SOG) para que cargue en el celular con datos móviles.
- Video vertical para redes: grabación de pantalla del recorrido.

## Fuentes
- https://developer.playcanvas.com/user-manual/supersplat/
- https://github.com/playcanvas/supersplat-viewer
- https://sparkjs.dev/
- https://scaniverse.com/support
- https://radiancefields.com/scaniverse-arrives-on-android
- https://poly.cam/pricing
- https://learn.poly.cam/hc/en-us/articles/30549121659412
- https://docs.kiriengine.app/category/3dgs-scan
