# Prototipo web: Distefano + recorrido 3D

Maqueta estática (HTML, CSS y JS sin compilar) en `web/`. Dos páginas:

| Página | Qué muestra |
|---|---|
| `index.html` | Home rediseñada con la identidad de Distefano (azul noche, rojo, gris, Fira Sans): portada, propiedades destacadas en grilla asimétrica, historia "de la obra a tu lugar" con el 3D fijo mientras se scrollea, números reales, emprendimientos y oficinas. |
| `ficha.html` | Ficha del depto en obra: visor 3D con capas **Hoy / Medidas / Cómo va a quedar**, botón **Escaneo real**, comparador antes/después, tabla de medidas, plano esquemático y galería. |

## Cómo verlo
Hace falta un servidor local (los módulos JS no cargan con doble clic):

```bash
cd web
python -m http.server 8000
# abrir http://localhost:8000
```

## Piezas
- `js/depto-data.js`: **única fuente de datos** de la unidad (ambientes, muros, aberturas, fotos, escaneo). El 3D, la tabla y el plano se dibujan desde acá. Al tener medidas con cinta, se cambian solo estos números.
- `js/visor.js`: maqueta 3D con three.js (texturas generadas por código, sin imágenes) y carga del escaneo con Spark.
- `js/main.js`: motor de scroll inspirado en studio74dev.com.ar (Lenis con mouse, revelado al entrar, frases que se encienden palabra por palabra, parallax, barra que cambia de color según la sección).
- `img/`: fotos reales de la obra, achicadas y **sin datos de ubicación (EXIF borrado)**.
- Las fotos de propiedades destacadas se cargan desde el servidor de imágenes de la web actual de Distefano y cada tarjeta lleva a su ficha real.

## Pendientes antes de mostrarlo
1. **Escaneo real:** procesar el video en KIRI Engine (Gaussian Splatting), limpiar y comprimir en SuperSplat, exportar `.sog` y ponerlo en `web/assets/splat/` (ver `LEEME.md` ahí).
2. **Medidas con cinta** para confirmar las del plano aproximado que ya están en `depto-data.js` (living, dormitorio y baño, 8,97 × 4,64 m por fuera).
3. **Imágenes "cómo va a quedar"** por ambiente (IA a partir de las fotos reales, sin cambiar medidas ni aberturas). Van en el comparador de la ficha, marcadas como ilustrativas.
4. Revisión del equipo (pull request) y prueba en un celular real con datos móviles.

## Reglas
- Nada inventado: precios, reseñas y datos que no estén en la web pública de Distefano quedan "a confirmar".
- Todo lo generado con IA o modelado se marca como **imagen ilustrativa**.
- Es una maqueta no oficial (`noindex`) para mostrarle a la inmobiliaria; no se publica como su web.

## Publicación (Cloudflare Pages)

- URL de prueba: https://recorridos-3d.pages.dev (proyecto `recorridos-3d` en la cuenta personal de Cloudflare de Rama).
- Conectado al repo: cada push a la rama de producción se publica solo, sin comando de compilación. Directorio de salida: `web`.
- Rama de producción hoy: `claude/project-thread-a7yqwq`. Cuando se mergee el PR, cambiarla a `main` en Configuración → Compilaciones.
- No se indexa: `<meta name="robots" content="noindex, nofollow">`, cabecera `X-Robots-Tag` en `web/_headers` y `web/robots.txt` con `Disallow: /`. Por eso Lighthouse da 66 en SEO: el único punto que falla es "la página no se puede indexar", que es a propósito.
- PageSpeed (16/12/2026, celular): inicio 95 rendimiento · 96 accesibilidad · 100 buenas prácticas; ficha 78 · 100 · 100.
