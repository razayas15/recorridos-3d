"""Temas visuales para las landings de inmobiliarias.

Cada tema es un diseño completo y reutilizable (no un trabajo a medida): toma los
datos de clientes/<slug>.json y los arma con su propia portada, tipografía,
animación de entrada y orden de secciones. Los colores siempre salen del JSON,
así cada inmobiliaria conserva su paleta.

  cielo: claro y editorial. Cielo en degradé, titular negro enorme que queda
         detrás de la casa, fichas con datos en columnas (año, zona, precio).
  cine:  oscuro y de pantalla completa. La foto se abre desde una ventana chica,
         marca gigante recortada abajo, pasos numerados y galería horizontal.
"""
from html import escape
from urllib.parse import quote


def e(s):
    return escape(str(s), quote=True)


def wa(c, texto):
    return f"https://wa.me/{c['whatsapp']}?text={quote(texto)}"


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
    return f'''    <section class="section section-dark t-historia {variante}" id="recorridos" data-tema="noche">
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
        filas.append(f'''        <article class="ficha ficha-{lado} ficha-{tam}">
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
            <a class="ficha-link" href="{e(p['url'])}" target="_blank" rel="noopener">Ver ficha <span aria-hidden="true">↗</span></a>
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
          <a class="btn btn-red" href="{e(wa(c, 'Hola, quiero ver una propiedad en 3D'))}" target="_blank" rel="noopener">Pedir un recorrido por WhatsApp</a>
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
        tarjetas.append(f'''          <a class="h-card" href="{e(p['url'])}" target="_blank" rel="noopener">
            <div class="h-img"><img loading="lazy" src="{e(p['img'])}" alt="{e(p['titulo'])} en {e(p['zona'])}"></div>
            <div class="h-meta"><span>{i:02d}</span><h3>{e(p['zona'])}</h3><p>{e(p['titulo'])} · {e(p['specs'])}</p><b>{e(p['precio'])}</b></div>
          </a>''')
    tarjetas.append(f'''          <a class="h-card h-demo" href="../tour">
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
        <a class="btn btn-claro" href="{e(wa(c, 'Hola, quiero consultar por un alquiler de temporada'))}" target="_blank" rel="noopener">Consultar disponibilidad</a>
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
def pagina_obra(c):
    t1, t2 = partes(c["titulo"])
    wa_gral = wa(c, "Hola, quiero consultar por un proyecto") if c.get("whatsapp") else "#contacto"
    pr = c["proyecto"]
    servicios = "".join(f'<li class="reveal"><span class="o-mono">{i + 1:02d}</span><h3>{e(a)}</h3><p>{e(b)}</p></li>' for i, (a, b) in enumerate(c["servicios"]))
    pasos = [("Escuchar", "Cómo vive la familia, qué necesita y cuánto quiere invertir."),
             ("Medir", "Relevamiento del terreno o de la casa, con medidas reales."),
             ("Proyectar", "Planos y modelo 3D para recorrer y ajustar juntos."),
             ("Construir", "Dirección de obra hasta la entrega de llaves.")]
    pasos_html = "".join(f'<li class="reveal" data-delay="{i % 3}"><span>{i + 1}.</span><h3>{a}</h3><p>{b}</p></li>' for i, (a, b) in enumerate(pasos))
    materiales = [("Hormigón visto", "o-m-hormigon"), ("Madera", "o-m-madera"), ("Placa de yeso", "o-m-yeso"), ("Hierro", "o-m-hierro")]
    mats = "".join(f'<li class="reveal" data-delay="{i % 3}"><i class="{k}"></i><span>{n}</span></li>' for i, (n, k) in enumerate(materiales))
    contacto = []
    if c.get("telefono"):
        contacto.append(f'<p><a href="tel:{e(c["tel"])}">{e(c["telefono"])}</a></p>')
    if c.get("email"):
        contacto.append(f'<p><a href="mailto:{e(c["email"])}">{e(c["email"])}</a></p>')
    if c.get("instagram"):
        contacto.append(f'<p><a href="https://www.instagram.com/{e(c["instagram"])}/" target="_blank" rel="noopener">@{e(c["instagram"])}</a></p>')
    if not contacto:
        contacto.append('<p class="o-pend">WhatsApp, mail e Instagram: a confirmar</p>')
    contacto = "".join(contacto)
    destino = ' target="_blank" rel="noopener"' if c.get("whatsapp") else ""

    return head(c, "obra", ["archivo-var.woff2"], c["colores"]["claro"], "../img/render-general-hoy-2.webp") + f'''
<body data-cliente="{e(c['slug'])}" class="tema-obra">
  <a class="visually-hidden" href="#proyecto">Saltar al contenido</a>

  <div class="intro" aria-hidden="true">
    <div class="o-intro-palabras"><span>Plano.</span><span>Obra.</span><span>Casa.</span></div>
    <span class="o-intro-linea"></span>
  </div>

  <header class="header" data-tema="claro">
    <a class="logo o-logo" href="./" aria-label="{e(c['nombre'])}, inicio"><b>{e(c['corto'])}</b><span>{e(c['rubro'])}</span></a>
    <button class="nav-toggle" aria-label="Abrir menú" aria-expanded="false">☰</button>
    <nav class="nav" aria-label="Principal">
      <a href="#servicios">Servicios</a>
      <a href="#proyecto">Proyecto</a>
      <a href="#recorridos">3D</a>
      <a href="#contacto">Contacto</a>
    </nav>
  </header>

  <main>
    <section class="o-portada" data-portada data-tema="claro" data-obra>
      <div class="o-pin">
        <div class="o-render">
          <img class="o-hoy" src="../img/render-general-hoy-2.webp" alt="Modelo 3D de la obra en ladrillo, sin terminar" width="1600" height="1000" fetchpriority="high">
          <img class="o-fin" src="../img/render-general-fin-2.webp" alt="El mismo modelo 3D terminado y amoblado" width="1600" height="1000">
          <span class="o-corte" aria-hidden="true"></span>
        </div>
        <div class="o-copy">
          <span class="o-mono">{e(c['rubro'])}</span>
          <h1>{t1}<br><b>{t2}</b></h1>
          <p>{e(c['bajada'])}</p>
          <div class="hero-ctas">
            <a class="btn o-btn" href="#proyecto">Ver proyecto</a>
            <a class="btn o-btn-linea" href="../tour">Recorrer en 3D</a>
          </div>
        </div>
        <div class="o-estado o-mono" aria-hidden="true"><span class="o-e-hoy">Obra · hoy</span><span class="o-e-fin">Terminado · ilustrativo</span></div>
        <div class="o-scroll o-mono" aria-hidden="true">Deslizá para terminar la obra ↓</div>
      </div>
    </section>

    <section class="section o-manifiesto" data-tema="claro">
      <span class="o-mono">{e(c["corto"])}</span>
      <p class="enunciado">{e(c['frase'])}</p>
      <ul class="o-materiales">{mats}</ul>
    </section>

    <section class="section o-servicios" id="servicios" data-tema="noche">
      <div class="o-cabeza"><span class="o-mono">01 · Servicios</span><h2 class="reveal">Cómo te<br><b>acompaño</b></h2></div>
      <ol class="o-lista">{servicios}</ol>
    </section>

    <section class="section o-proyecto" id="proyecto" data-tema="claro">
      <div class="o-cabeza"><span class="o-mono">02 · Proyecto de ejemplo</span><h2 class="reveal">{e(pr['titulo'])}</h2></div>
      <dl class="o-datos">
        <div><dt>Año</dt><dd>{e(pr['anio'])}</dd></div>
        <div><dt>Lugar</dt><dd>{e(pr['lugar'])}</dd></div>
        <div><dt>Superficie</dt><dd>{e(pr['superficie'])}</dd></div>
        <div><dt>Estado</dt><dd>{e(pr['estado'])}</dd></div>
      </dl>
      <div class="o-fotos">
        <figure class="o-f1" data-escala><img loading="lazy" src="../img/obra-living-1.webp" alt="Living en obra, ladrillo a la vista"></figure>
        <figure class="o-f2" data-escala><img loading="lazy" src="../img/obra-dormitorio.webp" alt="Dormitorio en obra"></figure>
        <figure class="o-f3" data-escala><img loading="lazy" src="../img/render-living-fin-2.webp" alt="Living terminado, modelo 3D ilustrativo"><figcaption class="o-mono">Terminado · 3D</figcaption></figure>
        <figure class="o-f4" data-escala><img loading="lazy" src="../img/obra-living-3.webp" alt="Estructura de techo en obra"></figure>
      </div>
      <p class="o-pend">Unidad de demostración: acá van las obras propias, con su recorrido 3D.</p>
    </section>

{historia_3d("03", "Del plano", "al recorrido", "El cliente ve su casa en 3D en cada etapa: el plano, la obra y cómo va a quedar.", PASOS_PROYECTO, "t-proyecto", TABLA_MEDIDAS)}
    <section class="section o-proceso" data-tema="claro">
      <div class="o-cabeza"><span class="o-mono">04 · Cómo trabajamos</span><h2 class="reveal">Cuatro<br><b>pasos</b></h2></div>
      <ol class="o-pasos">{pasos_html}</ol>
    </section>

    <section class="o-contacto" id="contacto" data-tema="noche">
      <span class="o-mono">05 · Contacto</span>
      <a class="o-gigante" href="{e(wa_gral)}"{destino}>Empecemos<br><b>tu proyecto.</b></a>
      <div class="o-cdatos"><p>{e(c['direccion'])}</p>{contacto}</div>
    </section>
  </main>

''' + pie(c, wa_gral)


TEMAS = {"cielo": pagina_cielo, "cine": pagina_cine, "obra": pagina_obra}
