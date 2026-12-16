#!/usr/bin/env python3
"""Genera la landing de cada inmobiliaria a partir de una sola plantilla.

Uso:  python3 scripts/generar.py            (todas las de clientes/*.json)
      python3 scripts/generar.py obregon    (una sola)

Cada cliente es un archivo JSON en clientes/ con su marca, contacto, propiedades
y un módulo propio ("reel" o "temporada"). Con "tema" ("cielo" o "cine") usa
un diseño propio de scripts/temas.py; sin "tema", la plantilla base. La salida va a web/<slug>/index.html
y reutiliza los mismos estilos, scripts y visor 3D que la landing de Distefano.
No se edita el HTML generado a mano: se cambia el JSON y se vuelve a generar.
"""
import json
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from temas import TEMAS  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
CLIENTES = RAIZ / "clientes"
WEB = RAIZ / "web"


def e(s):
    return escape(str(s), quote=True)


def wa(c, texto):
    return f"https://wa.me/{c['whatsapp']}?text={quote(texto)}"


def titulo_html(t):
    a, _, b = t.partition("|")
    return f"{e(a)}<br><strong>{e(b)}</strong>" if b else e(a)


def tarjetas(c):
    props = c["propiedades"]
    out = []
    # c2 siempre es la unidad en 3D (demostración); el resto, propiedades reales.
    orden = [props[0], None, *props[1:5]]
    for i, p in enumerate(orden, start=1):
        delay = ' data-delay="1"' if i % 2 == 0 else ""
        if p is None:
            out.append(f'''        <a class="card c{i} reveal-mask" href="../tour"{delay}>
          <span class="tag red">Demo · 3D</span>
          <div class="media"><img loading="lazy" src="../img/obra-living-3.webp" alt="Unidad de demostración en 3D"></div>
          <div class="meta"><div><span class="zone">Unidad de demostración</span><h3>Así se ve una ficha en 3D</h3><span class="specs">Hoy, medidas y cómo va a quedar</span></div><span class="price">Recorrer →</span></div>
        </a>''')
            continue
        out.append(f'''        <a class="card c{i} reveal-mask" href="{e(p['url'])}" target="_blank" rel="noopener"{delay}>
          <span class="tag">{e(p['op'])}</span>
          <div class="media"><img loading="lazy" src="{e(p['img'])}" alt="{e(p['titulo'])} en {e(p['zona'])}"></div>
          <div class="meta"><div><span class="zone">{e(p['zona'])}</span><h3>{e(p['titulo'])}</h3><span class="specs">{e(p['specs'])}</span></div><span class="price">{e(p['precio'])}</span></div>
        </a>''')
    return "\n".join(out)


def modulo_reel(c):
    return f'''    <!-- Módulo: video vertical para redes -->
    <section class="section section-claro" id="video" data-tema="claro">
      <div class="split split-reel">
        <div class="reel-wrap reveal">
          <div class="reel-phone">
            <video src="../media/reel-recorrido.mp4" poster="../media/reel-recorrido.jpg" muted loop playsinline preload="none" aria-label="Video vertical del recorrido 3D"></video>
            <button class="reel-play" type="button" aria-label="Reproducir video">▶</button>
          </div>
        </div>
        <div>
          <span class="index-num">03 · Video vertical</span>
          <h2 class="reveal">Del 3D<br><strong>a Instagram</strong></h2>
          <p class="reveal">Cada recorrido 3D sale también como video vertical, listo para historias, reels y estados de WhatsApp. El mismo material sirve para la web, para las redes y para mandarle al cliente.</p>
          <ul class="checks reveal">
            <li>Formato 9:16, sin editar a mano.</li>
            <li>Muestra la propiedad hoy, sus medidas y cómo puede quedar.</li>
            <li>Lleva al recorrido completo con un toque.</li>
          </ul>
          <p class="nota-demo">Video generado con la unidad de demostración.</p>
          <a class="btn btn-red" href="{e(wa(c, 'Hola, quiero ver una propiedad en 3D'))}" target="_blank" rel="noopener">Pedir un recorrido por WhatsApp</a>
        </div>
      </div>
    </section>
'''


def modulo_temporada(c):
    return f'''    <!-- Módulo: alquiler temporario -->
    <section class="section section-claro" id="temporada" data-tema="claro">
      <div class="split">
        <div class="split-media">
          <div class="media big reveal-mask"><div class="media"><img loading="lazy" src="{e(c['propiedades'][1]['img'])}" alt="{e(c['propiedades'][1]['titulo'])}"></div></div>
          <div class="media small reveal-mask" data-delay="1"><div class="media"><img loading="lazy" src="../img/obra-living-2.webp" alt="Vista del recorrido 3D"></div></div>
        </div>
        <div>
          <span class="index-num">03 · Temporada</span>
          <h2 class="reveal">Reservá<br><strong>sin sorpresas</strong></h2>
          <p class="reveal">Quien alquila desde lejos no puede venir a ver la casa. Con el recorrido 3D mira cada ambiente, cuántas camas entran y cómo está todo, y reserva con confianza.</p>
          <ul class="checks reveal">
            <li>Recorrido de la casa como está, grabado con un celular.</li>
            <li>Medidas de cada ambiente para saber cuántos entran.</li>
            <li>Un link para mandar por WhatsApp a cada interesado.</li>
            <li>Menos consultas repetidas y menos reclamos al llegar.</li>
          </ul>
          <p class="nota-demo">Precios tal como los publica la inmobiliaria; el período se confirma en cada ficha.</p>
          <a class="btn btn-red" href="{e(wa(c, 'Hola, quiero consultar por un alquiler de temporada'))}" target="_blank" rel="noopener">Consultar disponibilidad</a>
        </div>
      </div>
    </section>
'''


def pagina(c):
    col = c["colores"]
    nav_mod = {"reel": ('#video', 'Video'), "temporada": ('#temporada', 'Temporada')}[c["modulo"]]
    modulo = {"reel": modulo_reel, "temporada": modulo_temporada}[c["modulo"]](c)
    marquee = "".join(f"<span>{e(m)}</span><b>✦</b>" for m in c["marquee"])
    wa_gral = wa(c, "Hola, vi la web y quiero hacer una consulta")
    logo_cls = "logo logo-claro" if c.get("logo_fondo") == "claro" else "logo"
    hero = c["propiedades"]
    return f'''<!DOCTYPE html>
<html lang="es-AR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(c['nombre'])} · {e(c['zonas'].split(' · ')[0])} (prototipo)</title>
  <meta name="description" content="{e(c['bajada'])}">
  <meta name="robots" content="noindex, nofollow">
  <meta name="theme-color" content="{e(col['fondo'])}">
  <link rel="icon" href="../favicon.svg" type="image/svg+xml">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="es_AR">
  <meta property="og:title" content="{e(c['nombre'])}">
  <meta property="og:description" content="{e(c['bajada'])}">
  <link rel="preload" href="../fonts/fira-sans-400.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="../fonts/fira-sans-200.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="../css/styles.css">
  <style>
    /* Marca de {e(c['nombre'])}: colores relevados de {e(c['fuente'])} ({e(c['relevado'])}) */
    :root {{ --navy: {col['fondo']}; --navy-2: {col['fondo2']}; --navy-3: {col['fondo3']}; --red: {col['acento']}; --red-2: {col['acento2']}; --cream: {col['claro']}; --hl: {col['acento2']}; }}
  </style>
  <script type="importmap">
    {{
      "imports": {{
        "three": "../vendor/three/three.module.min.js",
        "three/addons/controls/OrbitControls.js": "../vendor/three/addons/OrbitControls.js",
        "three/addons/renderers/CSS2DRenderer.js": "../vendor/three/addons/CSS2DRenderer.js",
        "@sparkjsdev/spark": "https://cdn.jsdelivr.net/npm/@sparkjsdev/spark@2.4.0/dist/spark.module.js"
      }}
    }}
  </script>
</head>
<body data-cliente="{e(c['slug'])}">
  <a class="visually-hidden" href="#destacadas">Saltar al contenido</a>

  <div class="topbar">
    <a href="tel:{e(c['tel'])}">{e(c['telefono'])}</a>
    <a class="hide-sm" href="mailto:{e(c['email'])}">{e(c['email'])}</a>
    <a class="hide-sm" href="{e(c['web'])}" target="_blank" rel="noopener">Web actual</a>
  </div>

  <header class="header" data-tema="noche">
    <a class="{logo_cls}" href="./" aria-label="{e(c['nombre'])}, inicio">
      <img src="{e(c['logo'])}" alt="{e(c['nombre'])}" width="150" height="40">
      <span>{e(c['rubro'])}</span>
    </a>
    <button class="nav-toggle" aria-label="Abrir menú" aria-expanded="false">☰</button>
    <nav class="nav" aria-label="Principal">
      <a href="#destacadas">Propiedades</a>
      <a href="#recorridos">Recorridos 3D</a>
      <a href="{nav_mod[0]}">{nav_mod[1]}</a>
      <a href="#contacto">Contacto</a>
    </nav>
  </header>

  <main>
    <section class="hero" data-portada data-tema="noche">
      <div class="hero-copy">
        <span class="eyebrow reveal in">{e(c['eyebrow'])}</span>
        <h1 class="reveal in">{titulo_html(c['titulo'])}</h1>
        <p class="lead reveal in" data-delay="1">{e(c['bajada'])}</p>
        <div class="reveal in hero-ctas" data-delay="2">
          <a class="btn btn-red" href="{e(c['ver_todas'])}" target="_blank" rel="noopener">Ver propiedades</a>
          <a class="btn btn-ghost" href="../tour">Recorrer un ejemplo en 3D</a>
        </div>
      </div>
      <div class="hero-stack" aria-hidden="true">
        <figure class="f1" data-speed="0.10"><img src="{e(hero[0]['img'])}" alt=""><figcaption>{e(hero[0]['zona'].split(' · ')[0])}</figcaption></figure>
        <figure class="f2" data-speed="-0.06"><img src="{e(hero[1]['img'])}" alt=""><figcaption>{e(hero[1]['zona'].split(' · ')[0])}</figcaption></figure>
        <figure class="f3" data-speed="0.16"><img src="../img/obra-living-2.webp" alt=""><figcaption>Demo · 3D</figcaption></figure>
        <a class="badge-3d" href="../tour" tabindex="-1">Recorrer<br>en 3D</a>
      </div>
      <div class="scroll-hint"><i></i>Deslizá</div>
    </section>

    <div class="marquee" aria-hidden="true">
      <div class="marquee__track">{marquee}{marquee}</div>
    </div>

    <section class="section section-claro" data-tema="claro">
      <p class="enunciado">{e(c['frase'])}</p>
    </section>

    <section class="section section-claro" id="destacadas" data-tema="claro">
      <div class="section-head">
        <div>
          <span class="index-num">01 · Destacadas</span>
          <h2 class="reveal">Propiedades<br><strong>destacadas</strong></h2>
        </div>
        <p class="reveal" data-delay="1">Una selección de la cartera publicada hoy. Cada ficha abre en la web actual de la inmobiliaria; la marcada como demo muestra cómo se vería con recorrido 3D.</p>
      </div>
      <div class="editorial">
{tarjetas(c)}
      </div>
      <div class="center"><a class="btn btn-dark" href="{e(c['ver_todas'])}" target="_blank" rel="noopener">Ver todas las propiedades</a></div>
    </section>

    <section class="section section-dark" id="recorridos" data-tema="noche">
      <div class="section-head">
        <div>
          <span class="index-num">02 · Recorridos 3D</span>
          <h2 class="reveal">Conocela<br><strong>antes de ir</strong></h2>
        </div>
        <p class="reveal" data-delay="1">Unidad de demostración: así se vería cualquier propiedad de la cartera, como está hoy, con sus medidas y cómo puede quedar.</p>
      </div>
      <div class="story">
        <div class="story-visual viewer viewer-mini" id="visor-home" data-capa="hoy">
          <div class="canvas-host"></div>
          <div class="story-badge"><span data-step-label>01 · Hoy</span></div>
        </div>
        <div class="story-steps">
          <article class="step on" data-step="hoy">
            <span class="index-num">01</span>
            <h3>Cómo está hoy</h3>
            <p>La propiedad tal cual está, recorrida en 3D desde el celular. Lo que verías si vinieras.</p>
          </article>
          <article class="step" data-step="plano">
            <span class="index-num">02</span>
            <h3>Las medidas</h3>
            <p>Cada ambiente con su ancho, su largo y la altura, para saber qué entra antes de visitarla.</p>
          </article>
          <article class="step" data-step="fin">
            <span class="index-num">03</span>
            <h3>Cómo puede quedar</h3>
            <p>La misma unidad amoblada, respetando cada medida. Marcada siempre como imagen ilustrativa.</p>
            <p><a class="btn btn-red" href="../tour">Recorrer el ejemplo en 3D</a></p>
          </article>
        </div>
      </div>
    </section>

{modulo}
    <section class="section section-dark" id="contacto" data-tema="noche">
      <div class="section-head">
        <div>
          <span class="index-num">04 · Contacto</span>
          <h2 class="reveal">Hablemos<br><strong>por WhatsApp</strong></h2>
        </div>
      </div>
      <div class="offices offices-1">
        <div class="office reveal">
          <h3>{e(c['corto'])}</h3>
          <p>{e(c['direccion'])}</p>
          <p><a href="tel:{e(c['tel'])}">{e(c['telefono'])}</a> · <a href="mailto:{e(c['email'])}">{e(c['email'])}</a></p>
          <a class="btn btn-wa" href="{e(wa_gral)}" target="_blank" rel="noopener">Escribir por WhatsApp</a>
        </div>
      </div>
    </section>
  </main>

  <footer class="footer">
    <span>© {e(c['nombre'])}</span>
    <span class="proto-note">Prototipo no oficial de diseño, armado por studio74dev con datos públicos de {e(c['fuente'])}. Recorrido 3D de demostración.</span>
  </footer>

  <a class="wa-float" href="{e(wa_gral)}" target="_blank" rel="noopener" aria-label="Escribir por WhatsApp">
    <svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3zm0 23.7c-2 0-4-.5-5.7-1.6l-.4-.2-3.9 1 1-3.8-.2-.4A10.7 10.7 0 1 1 16 26.7zm5.9-8c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7 0a8.8 8.8 0 0 1-4.4-3.8c-.3-.6.3-.5 1-1.8.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4s-1.2 1.1-1.2 2.8 1.2 3.2 1.4 3.5 2.4 3.6 5.7 5c2.1.9 2.9 1 4 .8.6-.1 1.9-.8 2.2-1.5s.3-1.4.2-1.5-.3-.2-.6-.3z"/></svg>
  </a>

  <script src="../vendor/lenis.min.js" defer></script>
  <script src="../js/main.js" defer></script>
  <script src="../js/medir.js" defer></script>
  <script type="module" src="../js/landing-visor.js"></script>
</body>
</html>
'''


def main():
    pedidos = sys.argv[1:]
    for f in sorted(CLIENTES.glob("*.json")):
        c = json.loads(f.read_text(encoding="utf-8"))
        if pedidos and c["slug"] not in pedidos:
            continue
        out = WEB / c["slug"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        armar = TEMAS.get(c.get("tema"), pagina)
        out.write_text(armar(c), encoding="utf-8")
        print("generado", out.relative_to(RAIZ))


if __name__ == "__main__":
    main()
