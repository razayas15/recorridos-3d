"""Temas visuales para las landings de inmobiliarias.

Cada tema es un diseño completo y reutilizable (no un trabajo a medida): toma los
datos de clientes/<slug>.json y los arma con su propia portada, tipografía,
animación de entrada y orden de secciones. Los colores siempre salen del JSON,
así cada inmobiliaria conserva su paleta.

  cielo: claro y editorial. Cielo en degradé, titular negro enorme que queda
         detrás de la casa, fichas con datos en columnas (año, zona, precio).
  obra:  para arquitectos. Foto completa con palabras encima, texto de un lado e
         imagen del otro, cortina fija, tarjetas que se apilan y consulta armada.
  cine:  oscuro y de pantalla completa. La foto se abre desde una ventana chica,
         marca gigante recortada abajo, pasos numerados y galería horizontal.
"""
from html import escape
import re
from urllib.parse import quote


def e(s):
    return escape(str(s), quote=True)


def wa(c, texto):
    return f"https://wa.me/{c['whatsapp']}?text={quote(texto)}"


def ref(p, i):
    """Código corto de la unidad: el número de la ficha en el sistema de la inmobiliaria, o su orden."""
    if p.get("ref"):
        return str(p["ref"])
    url = p.get("url", "")
    m = re.search(r"/(\d{5,})", url) or re.search(r"-([0-9a-f]{5})/?$", url)
    return m.group(1) if m else f"{i:02d}"


def wa_unidad(c, p, i):
    """WhatsApp que llega con la unidad ya escrita, para que la inmobiliaria sepa por cuál preguntan."""
    texto = (f"Hola, quiero consultar por esta propiedad: {p['titulo']} en {p['zona']} "
             f"({p['op']}, {p['precio']}). Ref. {ref(p, i)}. La vi en la web.")
    return wa(c, texto)


def partes(t):
    a, _, b = t.partition("|")
    return e(a), e(b)


IMPORTMAP = '''  <script type="importmap">
    {
      "imports": {
        "three": "../vendor/three/three.module.min.js",
        "three/addons/controls/OrbitControls.js": "../vendor/three/addons/OrbitControls.js",
        "three/addons/renderers/CSS2DRenderer.js": "../vendor/three/addons/CSS2DRenderer.js",
        "@sparkjsdev/spark": "https://cdn.jsdelivr.net/npm/@sparkjsdev/spark@2.4.0/dist/spark.module.js"
      }
    }
  </script>'''

WA_SVG = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3zm0 23.7c-2 0-4-.5-5.7-1.6l-.4-.2-3.9 1 1-3.8-.2-.4A10.7 10.7 0 1 1 16 26.7zm5.9-8c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7 0a8.8 8.8 0 0 1-4.4-3.8c-.3-.6.3-.5 1-1.8.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4s-1.2 1.1-1.2 2.8 1.2 3.2 1.4 3.5 2.4 3.6 5.7 5c2.1.9 2.9 1 4 .8.6-.1 1.9-.8 2.2-1.5s.3-1.4.2-1.5-.3-.2-.6-.3z"/></svg>'


def head(c, tema, fuentes, color_tema, imagen=None):
    col = c["colores"]
    pre = "\n".join(f'  <link rel="preload" href="../fonts/{f}" as="font" type="font/woff2" crossorigin>' for f in fuentes)
    return f'''<!DOCTYPE html>
<html lang="es-AR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(c['nombre'])} · {e(c['zonas'].split(' · ')[0])} (prototipo)</title>
  <meta name="description" content="{e(c['bajada'])}">
  <meta name="robots" content="noindex, nofollow">
  <meta name="theme-color" content="{e(color_tema)}">
  <link rel="icon" href="../favicon.svg" type="image/svg+xml">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="es_AR">
  <meta property="og:title" content="{e(c['nombre'])}">
  <meta property="og:description" content="{e(c['bajada'])}">
{'' if imagen else '  <link rel="preconnect" href="https://static.tokkobroker.com" crossorigin>' + chr(10)}{pre}
  <link rel="preload" as="image" href="{e(imagen or c['propiedades'][0]['img'])}" fetchpriority="high">
  <link rel="stylesheet" href="../css/styles.css">
  <link rel="stylesheet" href="../css/tema-{tema}.css">
  <style>
    /* Marca de {e(c['nombre'])}: colores relevados de {e(c['fuente'])} ({e(c['relevado'])}) */
    :root {{ --navy: {col['fondo']}; --navy-2: {col['fondo2']}; --navy-3: {col['fondo3']}; --red: {col['acento']}; --red-2: {col['acento2']}; --cream: {col['claro']}; --hl: {col['acento2']}; }}
  </style>
  <script>
    // Animación de entrada: una vez por sesión y nunca con "reducir movimiento".
    (function () {{
      try {{
        var q = location.search;
        var ya = sessionStorage.getItem("intro-{e(c['slug'])}");
        if (q.indexOf("sinintro") > -1 || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
        if (ya && q.indexOf("intro") < 0) return;
        document.documentElement.classList.add("con-intro");
        sessionStorage.setItem("intro-{e(c['slug'])}", "1");
      }} catch (e) {{}}
    }})();
  </script>
{IMPORTMAP}
</head>'''


# Pasos de la historia 3D según el tipo de operación. Cada paso: (capa, ambiente, medidas, etiqueta, título, texto)
PASOS_VENTA = [
    ("hoy", "general", "0", "01 · Hoy", "Cómo está hoy", "La propiedad tal cual está, recorrida en 3D desde el celular. Lo que verías si vinieras."),
    ("plano", "general", "1", "02 · Medidas", "Medidas de cada ambiente", "Ancho, largo y superficie, para comparar con otras propiedades y saber qué entra antes de visitarla."),
    ("fin", "general", "0", "03 · Cómo puede quedar", "Cómo puede quedar", "La misma unidad amoblada, respetando cada medida. Marcada siempre como imagen ilustrativa."),
]
PASOS_ALQUILER = [
    ("fin", "general", "0", "La casa completa", "Entrá a la casa", "Vista completa para ubicarte: dónde está cada cuarto y por dónde se entra."),
    ("fin", "living", "0", "Living y cocina", "Living, comedor y cocina", "Dónde se come, dónde se cocina y cuánto lugar queda para estar."),
    ("fin", "dormitorio", "0", "Dormitorio", "Dónde duerme cada uno", "Las camas como están armadas, para saber cuántos entran sin preguntar."),
    ("fin", "bano", "0", "Baño", "El baño", "Cómo es, qué tiene y cómo se llega desde cada cuarto."),
]
PASOS_PROYECTO = [
    ("plano", "general", "1", "01 · Proyecto", "El plano, en 3D", "Las medidas reales del lugar pasadas a un modelo que el cliente puede girar desde el celular."),
    ("hoy", "general", "0", "02 · Obra", "La obra, hoy", "El avance de obra tal cual está: ladrillo, hormigón y estructura a la vista."),
    ("fin", "living", "0", "03 · Terminado", "Cómo va a quedar", "La propuesta terminada, con materiales y equipamiento, antes de construirla."),
]


def historia_3d(numero, titulo_a, titulo_b, texto, pasos=PASOS_VENTA, variante="", tabla=""):
    articulos = []
    for i, (capa, ir, med, lab, tit, txt) in enumerate(pasos):
        extra = tabla if (capa == "plano" and tabla) else ""
        boton = '\n            <p><a class="btn btn-red" href="../tour">Recorrer el ejemplo en 3D</a></p>' if i == len(pasos) - 1 else ""
        articulos.append(f'''          <article class="step{' on' if i == 0 else ''}" data-step="{capa}" data-ir="{ir}" data-medidas="{med}" data-label="{e(lab)}">
            <span class="index-num">{i + 1:02d}</span>
            <h3>{e(tit)}</h3>
            <p>{e(txt)}</p>{extra}{boton}
          </article>''')
    pasos_html = "\n".join(articulos)
    return f'''    <section class="section section-dark t-historia {variante}" id="recorridos" data-tema="noche" data-unidad="demo-3d">
      <div class="section-head">
        <div>
          <span class="index-num">{numero} · Recorridos 3D</span>
          <h2 class="reveal">{titulo_a}<br><strong>{titulo_b}</strong></h2>
        </div>
        <p class="reveal" data-delay="1">{texto}</p>
      </div>
      <div class="story">
        <div class="story-visual viewer viewer-mini" id="visor-home" data-capa="{pasos[0][0]}">
          <div class="canvas-host"></div>
          <div class="story-badge"><span data-step-label>{e(pasos[0][3])}</span></div>
        </div>
        <div class="story-steps">
{pasos_html}
        </div>
      </div>
    </section>
'''


TABLA_MEDIDAS = '''
            <table class="t-medidas">
              <tr><th>Living, comedor y cocina</th><td>4,75 × 4,20 m</td></tr>
              <tr><th>Dormitorio</th><td>3,80 × 2,45 m</td></tr>
              <tr><th>Baño</th><td>2,00 × 1,75 m</td></tr>
              <tr><th>Total cubierto</th><td>≈ 41 m²</td></tr>
            </table>'''


def pie(c, wa_gral, extra_js=""):
    return f'''  <footer class="footer">
    <span>© {e(c['nombre'])}</span>
    <span class="proto-note">{e(c['a_confirmar']) + ' ' if c.get('a_confirmar') else ''}Prototipo no oficial de diseño, armado por studio74dev con {('datos públicos de ' + e(c['fuente'])) if c.get('web') else e(c['fuente'])}. Recorrido 3D de demostración.</span>
  </footer>

  <a class="wa-float" href="{e(wa_gral)}"{'' if c.get('whatsapp') else ' hidden'} target="_blank" rel="noopener" aria-label="Escribir por WhatsApp">
    {WA_SVG}
  </a>

  <script src="../vendor/lenis.min.js" defer></script>
  <script src="../js/main.js" defer></script>
  <script src="../js/medir.js" defer></script>
  <script src="../js/temas.js" defer></script>
  <script type="module" src="../js/landing-visor.js"></script>{extra_js}
</body>
</html>
'''


# ---------------------------------------------------------------- cielo
def pagina_cielo(c):
    props = c["propiedades"]
    t1, t2 = partes(c.get("titulo_portada", c["titulo"]))
    wa_gral = wa(c, "Hola, vi la web y quiero hacer una consulta")
    letras = "".join(f'<span style="--i:{i}">{e(l)}</span>' for i, l in enumerate(c["corto"].upper()))

    filas = []
    for i, p in enumerate(props, start=1):
        lado = "izq" if i % 2 else "der"
        tam = "grande" if i in (1, 4) else "chica"
        filas.append(f'''        <article class="ficha ficha-{lado} ficha-{tam}" data-unidad="{e(ref(p, i))}">
          <a class="ficha-img" href="{e(p['url'])}" target="_blank" rel="noopener" data-escala>
            <img loading="lazy" src="{e(p['img'])}" alt="{e(p['titulo'])} en {e(p['zona'])}">
          </a>
          <div class="ficha-txt reveal">
            <span class="ficha-n">{i:02d}</span>
            <h3>{e(p['titulo'])}</h3>
            <dl>
              <div><dt>Zona</dt><dd>{e(p['zona'])}</dd></div>
              <div><dt>Detalle</dt><dd>{e(p['specs'])}</dd></div>
              <div><dt>Operación</dt><dd>{e(p['op'])}</dd></div>
              <div><dt>Precio</dt><dd>{e(p['precio'])}</dd></div>
            </dl>
            <div class="ficha-acciones">
              <a class="ficha-link" href="{e(p['url'])}" target="_blank" rel="noopener" data-medir="ficha">Ver ficha <span aria-hidden="true">↗</span></a>
              <a class="ficha-wa" href="{e(wa_unidad(c, p, i))}" target="_blank" rel="noopener">Consultar por WhatsApp</a>
            </div>
          </div>
        </article>''')
    fichas = "\n".join(filas)
    zonas = "".join(f"<li>{e(z)}</li>" for z in c["zonas"].split(" · "))

    return head(c, "cielo", ["inter-tight-var.woff2"], "#cfe6e7") + f'''
<body data-cliente="{e(c['slug'])}" class="tema-cielo">
  <a class="visually-hidden" href="#propiedades">Saltar al contenido</a>

  <div class="intro" aria-hidden="true">
    <div class="intro-cielo"></div>
    <div class="intro-marca">{letras}</div>
    <div class="intro-pie"><span>{e(c['zonas'].split(' · ')[0])}</span><span class="intro-num" data-intro-num>000</span></div>
  </div>

  <header class="header" data-tema="claro">
    <a class="logo" href="./" aria-label="{e(c['nombre'])}, inicio">
      <img src="{e(c['logo'])}" alt="{e(c['nombre'])}" width="150" height="40">
    </a>
    <button class="nav-toggle" aria-label="Abrir menú" aria-expanded="false">☰</button>
    <nav class="nav" aria-label="Principal">
      <a href="#propiedades">Propiedades</a>
      <a href="#recorridos">3D</a>
      <a href="#video">Video</a>
      <a href="#contacto">Contacto</a>
    </nav>
  </header>

  <main>
    <section class="c-portada" data-portada data-tema="claro">
      <div class="c-cielo" aria-hidden="true"></div>
      <h1 class="c-titulo"><span class="c-l1">{t1}</span><span class="c-l2">{t2}</span></h1>
      <div class="c-casa" data-subir>
        <img src="{e(props[0]['img'])}" alt="{e(props[0]['titulo'])} en {e(props[0]['zona'])}" fetchpriority="high" width="1200" height="800">
      </div>
      <div class="c-abajo">
        <p class="c-bajada">{e(c['bajada'])}</p>
        <a class="c-btn3d" href="../tour"><span>Recorrer<br>en 3D</span></a>
      </div>
      <span class="c-dato c-dato-1">{e(c['eyebrow'])}</span>
    </section>

    <section class="section c-frase" data-tema="claro">
      <p class="enunciado">{e(c['frase'])}</p>
      <ul class="c-zonas">{zonas}</ul>
    </section>

    <section class="section c-props" id="propiedades" data-tema="claro">
      <div class="c-cabeza">
        <span class="index-num">01 · Propiedades</span>
        <h2 class="reveal">Elegidas<br><em>esta semana</em></h2>
        <a class="ficha-link" href="{e(c['ver_todas'])}" target="_blank" rel="noopener">Ver todas <span aria-hidden="true">↗</span></a>
      </div>
{fichas}
    </section>

{historia_3d("02", "Conocela", "antes de viajar", "Para venta: la unidad se recorre como está hoy, con las medidas de cada ambiente y cómo puede quedar. Unidad de demostración.", PASOS_VENTA, "t-venta", TABLA_MEDIDAS)}
    <section class="section c-reel" id="video" data-tema="claro">
      <div class="c-reel-grid">
        <div class="c-reel-txt">
          <span class="index-num">03 · Video vertical</span>
          <h2 class="reveal">Del 3D<br><em>a Instagram</em></h2>
          <p class="reveal">Cada recorrido sale también como video vertical, listo para historias, reels y estados de WhatsApp. El mismo material sirve para la web, las redes y para mandarle al cliente.</p>
          <ol class="c-lista reveal">
            <li><b>9:16</b> listo para publicar</li>
            <li><b>Hoy</b>, medidas y cómo puede quedar</li>
            <li><b>1 toque</b> lleva al recorrido completo</li>
          </ol>
          <a class="btn btn-red" href="{e(wa(c, 'Hola, vi el recorrido 3D de la unidad de demostración (departamento de 2 ambientes en obra) y quiero ver una propiedad así'))}" target="_blank" rel="noopener">Pedir un recorrido por WhatsApp</a>
          <p class="nota-demo">Video generado con la unidad de demostración.</p>
        </div>
        <div class="reel-wrap" data-escala>
          <div class="reel-phone">
            <video src="../media/reel-recorrido.mp4" poster="../media/reel-recorrido.jpg" muted loop playsinline preload="none" aria-label="Video vertical del recorrido 3D"></video>
            <button class="reel-play" type="button" aria-label="Reproducir video">▶</button>
          </div>
        </div>
        <div class="c-reel-foto" data-escala><img loading="lazy" src="{e(props[1]['img'])}" alt="{e(props[1]['titulo'])}"></div>
      </div>
    </section>

    <section class="c-contacto" id="contacto" data-tema="noche">
      <div class="c-contacto-in">
        <span class="index-num">04 · Contacto</span>
        <a class="c-gigante" href="{e(wa_gral)}" target="_blank" rel="noopener">Hablemos<span aria-hidden="true">→</span></a>
        <div class="c-datos">
          <p>{e(c['direccion'])}</p>
          <p><a href="tel:{e(c['tel'])}">{e(c['telefono'])}</a></p>
          <p><a href="mailto:{e(c['email'])}">{e(c['email'])}</a></p>
          <p><a href="{e(c['web'])}" target="_blank" rel="noopener">Web actual ↗</a></p>
        </div>
      </div>
    </section>
  </main>

''' + pie(c, wa_gral)


# ---------------------------------------------------------------- cine
def pagina_cine(c):
    props = c["propiedades"]
    t1, t2 = partes(c["titulo"])
    wa_gral = wa(c, "Hola, vi la web y quiero hacer una consulta")
    marca = e(c.get("wordmark", c["corto"]).upper())
    letras = "".join(f'<span style="--i:{i}">{l}</span>' for i, l in enumerate(marca))

    tarjetas = []
    for i, p in enumerate(props, start=1):
        tarjetas.append(f'''          <div class="h-card" data-unidad="{e(ref(p, i))}">
            <a class="h-link" href="{e(p['url'])}" target="_blank" rel="noopener" data-medir="ficha">
              <div class="h-img"><img loading="lazy" src="{e(p['img'])}" alt="{e(p['titulo'])} en {e(p['zona'])}"></div>
              <div class="h-meta"><span>{i:02d}</span><h3>{e(p['zona'])}</h3><p>{e(p['titulo'])} · {e(p['specs'])}</p><b>{e(p['precio'])}</b></div>
            </a>
            <a class="h-wa" href="{e(wa_unidad(c, p, i))}" target="_blank" rel="noopener">Consultar por WhatsApp</a>
          </div>''')
    tarjetas.append(f'''          <a class="h-card h-demo" href="../tour" data-unidad="demo-3d" data-medir="recorrido">
            <div class="h-img"><img loading="lazy" src="../img/obra-living-3.webp" alt="Unidad de demostración en 3D"></div>
            <div class="h-meta"><span>3D</span><h3>Así se ve en 3D</h3><p>Unidad de demostración</p><b>Recorrer →</b></div>
          </a>''')
    galeria = "\n".join(tarjetas)

    pasos = [("Elegí", "Filtrá por zona, ambientes y fecha."),
             ("Recorré", "Entrá a cada cuarto en 3D, con medidas."),
             ("Consultá", "Un mensaje de WhatsApp con la casa elegida."),
             ("Llegá", "Sin sorpresas: ya sabés cómo es.")]
    pasos_html = "".join(f'<li class="reveal" data-delay="{i % 3}"><span>{i + 1}.</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(pasos))

    return head(c, "cine", ["archivo-var.woff2", "instrument-serif-italic.woff2"], c["colores"]["fondo"]) + f'''
<body data-cliente="{e(c['slug'])}" class="tema-cine">
  <a class="visually-hidden" href="#casas">Saltar al contenido</a>

  <div class="intro" aria-hidden="true">
    <div class="intro-marca">{letras}</div>
    <div class="intro-sub">Temporada · {e(c['zonas'].split(' · ')[0])}</div>
  </div>

  <header class="header" data-tema="noche">
    <a class="logo" href="./" aria-label="{e(c['nombre'])}, inicio">
      <img src="{e(c['logo'])}" alt="{e(c['nombre'])}" width="150" height="40">
    </a>
    <button class="nav-toggle" aria-label="Abrir menú" aria-expanded="false">☰</button>
    <nav class="nav" aria-label="Principal">
      <a href="#casas">Casas</a>
      <a href="#como">Cómo funciona</a>
      <a href="#recorridos">3D</a>
      <a href="#contacto">Contacto</a>
    </nav>
  </header>

  <main>
    <section class="k-portada" data-portada data-tema="noche">
      <div class="k-ventana">
        <img src="{e(props[0]['img'])}" alt="{e(props[0]['titulo'])} en {e(props[0]['zona'])}" fetchpriority="high" width="1200" height="800">
      </div>
      <div class="k-copy">
        <span class="k-chip">{e(c['eyebrow'])}</span>
        <h1>{t1} <em>{t2}</em></h1>
        <p>{e(c['bajada'])}</p>
        <div class="hero-ctas">
          <a class="btn btn-claro" href="#casas">Ver casas de temporada</a>
          <a class="btn btn-ghost" href="../tour">Recorrer un ejemplo en 3D</a>
        </div>
      </div>
      <div class="k-pie-foto"><span>{e(props[0]['zona'])}</span><span>{e(props[0]['precio'])}</span></div>
      <div class="k-marca" aria-hidden="true">{marca}</div>
    </section>

    <section class="section k-como" id="como" data-tema="claro">
      <div class="k-como-head">
        <span class="index-num">01 · Cómo funciona</span>
        <h2 class="reveal">Reservar a distancia,<br><em>sin apostar</em></h2>
      </div>
      <ol class="k-pasos">{pasos_html}</ol>
    </section>

    <section class="k-galeria" id="casas" data-tema="noche" data-horizontal>
      <div class="k-galeria-pin">
        <div class="k-galeria-head">
          <span class="index-num">02 · Temporada</span>
          <h2>Casas para<br><em>este verano</em></h2>
          <a class="ficha-link" href="{e(c['ver_todas'])}" target="_blank" rel="noopener">Ver todas ↗</a>
        </div>
        <div class="k-pista">
{galeria}
        </div>
      </div>
    </section>

    <section class="k-split" data-tema="noche">
      <div class="k-split-foto" data-escala><img loading="lazy" src="{e(props[1]['img'])}" alt="{e(props[1]['titulo'])} en {e(props[1]['zona'])}"></div>
      <div class="k-split-txt">
        <span class="index-num">03 · Sin sorpresas</span>
        <p class="enunciado">{e(c['frase'])}</p>
        <a class="btn btn-claro" href="{e(wa(c, 'Hola, quiero consultar disponibilidad para un alquiler de temporada. Fechas: ___. Personas: ___'))}" target="_blank" rel="noopener">Consultar disponibilidad</a>
        <p class="nota-demo">Precios tal como los publica la inmobiliaria; el período se confirma en cada ficha.</p>
      </div>
    </section>

{historia_3d("04", "Mirala", "como si estuvieras", "Para alquiler no hacen falta planos: se recorre cuarto por cuarto como está armada, grabada con un celular. Unidad de demostración.", PASOS_ALQUILER, "t-alquiler")}
    <section class="k-contacto" id="contacto" data-tema="noche">
      <span class="index-num">05 · Contacto</span>
      <h2>¿Dónde pasás<br><em>el verano?</em></h2>
      <div class="hero-ctas">
        <a class="btn btn-wa" href="{e(wa_gral)}" target="_blank" rel="noopener">Escribir por WhatsApp</a>
        <a class="btn btn-ghost" href="tel:{e(c['tel'])}">{e(c['telefono'])}</a>
      </div>
      <p class="k-dir">{e(c['direccion'])} · <a href="mailto:{e(c['email'])}">{e(c['email'])}</a> · <a href="{e(c['web'])}" target="_blank" rel="noopener">Web actual ↗</a></p>
      <div class="k-marca k-marca-pie" aria-hidden="true">{marca}</div>
    </section>
  </main>

''' + pie(c, wa_gral)


# ---------------------------------------------------------------- obra
def foto(c, clave, w, alto=None):
    f = c["fotos"][clave]
    extra = f"&h={alto}" if alto else ""
    return f"https://images.unsplash.com/{f['src']}?auto=format&fit=crop&w={w}{extra}&q=70"


def img(c, clave, w, cls="", carga="lazy", alto=None):
    f = c["fotos"][clave]
    s1, s2 = foto(c, clave, w, alto), foto(c, clave, w * 2, alto * 2 if alto else None)
    prio = ' fetchpriority="high"' if carga == "eager" else ""
    return f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{e(s1)}" srcset="{e(s1)} 1x, {e(s2)} 2x" alt="{e(f["alt"])}" loading="{carga}"{prio}>'


def pagina_obra(c):
    t1, t2 = partes(c["titulo"])
    tiene_wa = bool(c.get("whatsapp"))
    wa_gral = wa(c, "Hola Griselda, vi tu web y quiero consultarte por un proyecto") if tiene_wa else "#consulta"
    servicios = c["servicios"]
    fotos_serv = ["sala", "techo", "galeria", "estar"]
    tarjetas = "".join(f'''
        <article class="o-serv">
          <div class="o-serv-txt"><span class="o-num">{i + 1:02d}</span><h3>{e(a)}</h3><p>{e(b)}</p></div>
          <div class="o-serv-img">{img(c, fotos_serv[i], 900)}</div>
        </article>''' for i, (a, b) in enumerate(servicios))
    creditos = " · ".join(f'<a href="{e(f["url"])}" target="_blank" rel="noopener">{e(f["autor"])}</a>' for f in {v["url"]: v for v in c["fotos"].values()}.values())
    intro_imgs = "".join(f'<img src="{e(foto(c, k, 520, 680))}" alt="" style="--i:{i}">' for i, k in enumerate(["muro", "ventana", "curva", "escalera"]))
    contacto = []
    if c.get("telefono"):
        contacto.append(f'<a href="{e(wa_gral)}" target="_blank" rel="noopener">WhatsApp {e(c["telefono"])}</a>')
    if c.get("instagram"):
        contacto.append(f'<a href="https://www.instagram.com/{e(c["instagram"])}/" target="_blank" rel="noopener">@{e(c["instagram"])}</a>')
    contacto.append(f'<span>{e(c["direccion"])}</span>')
    contacto = "".join(contacto)

    return head(c, "obra", ["archivo-var.woff2"], c["colores"]["claro"], foto(c, "portada", 1600)) + f'''
<body data-cliente="{e(c['slug'])}" class="tema-obra">
  <a class="visually-hidden" href="#estudio">Saltar al contenido</a>

  <div class="intro" aria-hidden="true">
    <div class="o-intro-marco">{intro_imgs}<img class="o-intro-final" src="{e(foto(c, 'portada', 1600))}" alt=""></div>
    <div class="o-intro-marca"><span>{e(c['corto'].upper())}</span></div>
    <div class="o-intro-pie"><span>Arquitectura</span><span>Pinamar</span></div>
  </div>

  <header class="header" data-tema="noche">
    <a class="logo o-logo" href="./" aria-label="{e(c['nombre'])}, inicio"><b>ARQ</b><i>LINEA</i></a>
    <button class="nav-toggle" aria-label="Abrir menú" aria-expanded="false">☰</button>
    <nav class="nav" aria-label="Principal">
      <a href="#estudio">Estudio</a>
      <a href="#servicios">Servicios</a>
      <a href="#proyecto">Proyectos</a>
      <a href="#recorridos">3D</a>
      <a class="o-nav-cta" href="#consulta">Quiero mi proyecto</a>
    </nav>
  </header>

  <main>
    <!-- Portada: foto a pantalla completa, palabras encima y una foto chica que se monta -->
    <section class="o-portada" data-portada data-tema="noche">
      <div class="o-portada-foto" data-subir>{img(c, 'portada', 1600, carga='eager')}</div>
      <div class="o-portada-txt">
        <span class="o-eti">Arq. Griselda Rodríguez · Pinamar</span>
        <h1><span>{t1}</span><b>{t2}</b></h1>
        <a class="o-btn" href="#consulta">Quiero mi proyecto</a>
      </div>
      <figure class="o-portada-chica">{img(c, 'ventana', 420, alto=560)}<figcaption>Hormigón, madera y luz</figcaption></figure>
    </section>

    <!-- Texto de un lado, imagen del otro; la imagen se corre como una cortina -->
    <section class="o-split" id="estudio" data-tema="claro">
      <div class="o-split-txt">
        <span class="o-eti">El estudio</span>
        <h2 class="reveal">Diseños pensados<br><b>para construir y disfrutar</b></h2>
        <p class="reveal">{e(c['frase'])}</p>
        <ul class="o-chips reveal"><li>Obra nueva</li><li>Reformas</li><li>Interiores</li><li>Dirección de obra</li></ul>
      </div>
      <div class="o-split-img">
        <figure class="o-grande o-wipe reveal">{img(c, 'techo', 1100)}</figure>
        <figure class="o-chica o-wipe reveal" data-delay="2">{img(c, 'mueble', 480, alto=600)}</figure>
      </div>
    </section>

    <!-- Cortina: la foto queda quieta y la página se desliza por encima -->
    <section class="o-cortina" data-tema="noche">
      <div class="o-cortina-fija">{img(c, 'encofrado', 1600)}</div>
      <p class="o-cortina-txt">Arquitectura pensada<br><b>para simplificar tu proyecto</b></p>
    </section>

    <!-- Servicios: tarjetas que se apilan al bajar -->
    <section class="o-servicios" id="servicios" data-tema="claro">
      <div class="o-servicios-head"><span class="o-eti">Servicios</span><h2 class="reveal">Te acompaño<br><b>de principio a fin</b></h2></div>
      <div class="o-pila">{tarjetas}
      </div>
    </section>

    <!-- Proyecto: foto grande con una ficha encima, y collage de grandes y chicas -->
    <section class="o-proyecto" id="proyecto" data-tema="claro">
      <div class="o-proyecto-foto" data-escala>{img(c, 'sala', 1600)}</div>
      <div class="o-ficha reveal">
        <span class="o-eti">Proyecto de referencia</span>
        <h2>Casa de hormigón<br><b>y madera</b></h2>
        <dl><div><dt>Tipo</dt><dd>Vivienda unifamiliar</dd></div><div><dt>Zona</dt><dd>Pinamar</dd></div><div><dt>Superficie</dt><dd>a definir</dd></div><div><dt>Estado</dt><dd>Ejemplo</dd></div></dl>
        <p class="o-nota">Fotos de referencia. Acá va cada obra del estudio, con su recorrido 3D.</p>
      </div>
      <div class="o-collage">
        <figure class="o-c1 o-wipe reveal">{img(c, 'curva', 600, alto=800)}<figcaption>Formas</figcaption></figure>
        <figure class="o-c2 o-wipe reveal" data-delay="1">{img(c, 'galeria', 1000)}<figcaption>Luz</figcaption></figure>
        <figure class="o-c3 o-wipe reveal" data-delay="2">{img(c, 'muro', 500, alto=700)}<figcaption>Materia</figcaption></figure>
        <figure class="o-c4 o-wipe reveal">{img(c, 'escalera', 900)}<figcaption>Recorrido</figcaption></figure>
      </div>
    </section>

{historia_3d("03", "Del plano", "al recorrido", "Antes de construir, el cliente recorre su casa en 3D: el plano, la obra y cómo va a quedar.", PASOS_PROYECTO, "t-proyecto", TABLA_MEDIDAS)}
    <!-- Consulta armada: el formulario arma el mensaje y lo abre en WhatsApp o en el mail -->
    <section class="o-consulta" id="consulta" data-tema="claro">
      <div class="o-consulta-txt">
        <span class="o-eti">Consulta</span>
        <h2>Contame<br><b>tu proyecto</b></h2>
        <p>Completá estos datos y se arma el mensaje listo para mandar por WhatsApp o por mail. Así llega con todo lo necesario para responderte rápido.</p>
        <div class="o-contacto-links">{contacto}</div>
      </div>
      <form class="o-form" data-consulta data-wa="{e(c.get('whatsapp', ''))}" data-mail="{e(c.get('email', ''))}">
        <label>Nombre<input name="nombre" autocomplete="name" required></label>
        <label>Teléfono<input name="telefono" type="tel" autocomplete="tel"></label>
        <label>Tipo de proyecto
          <select name="tipo"><option>Obra nueva</option><option>Reforma</option><option>Ampliación</option><option>Diseño de interiores</option><option>Dirección de obra</option></select>
        </label>
        <label>Dónde<input name="zona" placeholder="Barrio o localidad"></label>
        <label>¿Tenés terreno o casa?
          <select name="terreno"><option>Tengo terreno</option><option>Tengo casa para reformar</option><option>Todavía no</option></select>
        </label>
        <label>Metros aproximados<input name="m2" inputmode="numeric" placeholder="Ej.: 120"></label>
        <label class="o-full">Contame un poco más<textarea name="detalle" rows="3" placeholder="Cuántos ambientes, plazos, lo que tengas en mente"></textarea></label>
        <div class="o-full o-form-btns">
          <button class="o-btn" type="submit" data-via="wa">Consultar por WhatsApp</button>
          <button class="o-btn o-btn-linea" type="submit" data-via="mail">Consultar por mail</button>
        </div>
        <p class="o-full o-nota">El mensaje se abre en tu WhatsApp o en tu correo para que lo revises antes de mandarlo.</p>
      </form>
    </section>
  </main>

  <footer class="footer">
    <span>© {e(c['nombre'])}</span>
    <span class="proto-note">{e(c['a_confirmar'])} Fotos: {creditos} (Unsplash). Prototipo no oficial de diseño, armado por studio74dev con datos públicos de {e(c['fuente'])}.</span>
  </footer>

  <a class="wa-float" href="{e(wa_gral)}" target="_blank" rel="noopener" aria-label="Escribir por WhatsApp"{'' if tiene_wa else ' hidden'}>
    {WA_SVG}
  </a>

  <script src="../vendor/lenis.min.js" defer></script>
  <script src="../js/main.js" defer></script>
  <script src="../js/medir.js" defer></script>
  <script src="../js/temas.js" defer></script>
  <script type="module" src="../js/landing-visor.js"></script>
</body>
</html>
'''


TEMAS = {"cielo": pagina_cielo, "cine": pagina_cine, "obra": pagina_obra}
