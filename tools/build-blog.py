"""Genera el blog de faviofm.com a partir de blog/_fuentes/*.es.md y *.en.md.

Uso:
  python tools/build-blog.py              publica los articulos con estado: publicado
  python tools/build-blog.py --borradores vista previa de TODO en /_preview/ (no se sube)

Escribe:
  blog/index.html, blog/<slug>/index.html, blog/feed.xml, blog/og/<slug>.png
  en/blog/index.html, en/blog/<slug>/index.html, en/blog/feed.xml
  sitemap.xml (completo, con el blog)
El registro va a tools/build-blog.log (la consola de Windows rompe los acentos).
"""
import datetime as dt
import html
import io
import json
import os
import re
import shutil
import sys

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "blog", "_fuentes")
SITE = "https://faviofm.com"
LOG = io.open(os.path.join(ROOT, "tools", "build-blog.log"), "w", encoding="utf-8")
PREVIEW = "--borradores" in sys.argv
BASE = "/_preview" if PREVIEW else ""          # prefijo de las paginas generadas
OUT = os.path.join(ROOT, "_preview") if PREVIEW else ROOT

MESES = {"es": "ene feb mar abr may jun jul ago sep oct nov dic".split(),
         "en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()}

T = {
    "es": {"blog": "Blog", "home": "Inicio", "cases": "Casos", "contact": "Hablemos",
           "theme": "Cambiar tema claro/oscuro", "lang": "Idioma / Language",
           "idx_title": "Blog · Favio Fernández",
           "idx_h1": "Notas de producto",
           "idx_lead": "Decisiones reales de proyectos que llevé a producción: qué se decidió, por qué y cuánto costó.",
           "idx_desc": "Notas de producto de Favio Fernández, Product Manager: decisiones reales de proyectos que llevó a producción.",
           "empty": "El primer artículo está en camino.",
           "case": "Caso", "read": "Leer →", "back": "← Todos los artículos",
           "cta_h": "¿Hablamos de tu próximo producto?",
           "cta_p": "Si estás armando un equipo de producto o tienes un proyecto que se trabó, escríbeme.",
           "cta_btn": "Escríbeme", "rights": "Todos los derechos reservados.",
           "draft": "Borrador · vista previa, no publicado",
           "locale": "es_VE", "feed": "Blog de Favio Fernández"},
    "en": {"blog": "Blog", "home": "Home", "cases": "Cases", "contact": "Let's talk",
           "theme": "Toggle light/dark theme", "lang": "Idioma / Language",
           "idx_title": "Blog · Favio Fernández",
           "idx_h1": "Product notes",
           "idx_lead": "Real decisions from projects I took to production: what was decided, why, and what it cost.",
           "idx_desc": "Product notes by Favio Fernández, Product Manager: real decisions from projects he took to production.",
           "empty": "The first article is on its way.",
           "case": "Case", "read": "Read →", "back": "← All articles",
           "cta_h": "Shall we talk about your next product?",
           "cta_p": "If you're building a product team or have a project that got stuck, write to me.",
           "cta_btn": "Write to me", "rights": "All rights reserved.",
           "draft": "Draft · preview, not published",
           "locale": "en_US", "feed": "Favio Fernández's blog"},
}

BRAND_SVG = ('<svg class="brand__cond" viewBox="257.72 237.71 193.22 193.22" fill="none" aria-hidden="true">'
             '<circle class="bc-o" cx="354.33" cy="334.32" r="91.61"/><line class="bc-t" x1="388.79" y1="313.88" x2="355.21" y2="339.44"/>'
             '<polyline class="bc-t" points="322.51 315.68 354.33 340.13 354.33 377.03"/><circle class="bc-n" cx="311.01" cy="307.63" r="12.32"/>'
             '<circle class="bc-n" cx="397.65" cy="307.63" r="12.32"/><circle class="bc-n" cx="354.33" cy="384.88" r="12.32"/></svg>'
             '<span class="brand__txt">favio<span class="brand__accent">fm</span></span>')
MOON = ('<svg class="ti-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/></svg>')
SUN = ('<svg class="ti-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
       'stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.2v2.4M12 19.4v2.4M4.2 4.2l1.7 1.7M18.1 18.1l1.7 1.7M2.2 12h2.4M19.4 12h2.4M4.2 19.8l1.7-1.7M18.1 5.9l1.7-1.7"/></svg>')
THEME_BOOT = ("<script>(function(){try{var t=localStorage.getItem('favio-theme')||(window.matchMedia&&"
              "window.matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light');"
              "document.documentElement.setAttribute('data-theme',t);}catch(e){}})();</script>")

DIAGRAMAS = {
    "bff": {
        "es": ("Tres canales, un backend, servicios compartidos", ["App Flutter", "PWA", "POS"], ["ERP Odoo", "OCR", "Auth"]),
        "en": ("Three channels, one backend, shared services", ["Flutter app", "PWA", "POS"], ["Odoo ERP", "OCR", "Auth"]),
    }
}


def log(msg):
    LOG.write(msg + "\n")


def esc(s):
    return html.escape(s, quote=True)


def leer(path):
    txt = io.open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", txt, re.S)
    if not m:
        raise SystemExit("Sin encabezado: " + path)
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    for k in ("titulo", "descripcion", "fecha", "slug", "par", "estado"):
        if not meta.get(k):
            raise SystemExit("Falta '%s' en %s" % (k, path))
    meta["cuerpo"] = m.group(2)
    meta["fecha_d"] = dt.date.fromisoformat(meta["fecha"])
    return meta


def fecha_txt(d, lang):
    return "%d %s %d" % (d.day, MESES[lang][d.month - 1], d.year) if lang == "es" else \
        "%s %d, %d" % (MESES[lang][d.month - 1], d.day, d.year)


def diagrama(nombre, lang):
    cap, top, bottom = DIAGRAMAS[nombre][lang]
    chips = lambda xs, cls: "".join('<span class="dgm__chip %s">%s</span>' % (cls, esc(x)) for x in xs)
    return ('<figure class="dgm" aria-label="%s"><div class="dgm__row">%s</div>'
            '<span class="dgm__line" aria-hidden="true"></span><span class="dgm__core">BFF</span>'
            '<span class="dgm__line" aria-hidden="true"></span><div class="dgm__row">%s</div>'
            '<figcaption>%s</figcaption></figure>') % (esc(cap), chips(top, "is-ch"), chips(bottom, ""), esc(cap))


def cuerpo_html(md_txt, lang):
    out = markdown.markdown(md_txt, extensions=["extra", "sane_lists"], output_format="html5")
    out = re.sub(r"<p>\[\[diagrama:(\w+)\]\]</p>", lambda m: diagrama(m.group(1), lang), out)
    if "[[" in out or "PENDIENTE" in out:
        log("AVISO: quedan marcas [[...]] o PENDIENTE en el cuerpo (%s)" % lang)
    return out


def url_post(lang, slug):
    return ("/en" if lang == "en" else "") + "/blog/%s/" % slug


def url_idx(lang):
    return ("/en" if lang == "en" else "") + "/blog/"


def head(lang, title, desc, canon_path, alt_es, alt_en, og_type, og_img, extra_ld, draft):
    t = T[lang]
    robots = '\n  <meta name="robots" content="noindex" />' if draft else ""
    return """<!DOCTYPE html>
<html lang="%(lang)s">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="color-scheme" content="light dark" />
  %(boot)s
  <title>%(title)s</title>
  <meta name="description" content="%(desc)s" />%(robots)s
  <link rel="canonical" href="%(site)s%(canon)s" />
  <link rel="alternate" hreflang="es" href="%(site)s%(alt_es)s" />
  <link rel="alternate" hreflang="en" href="%(site)s%(alt_en)s" />
  <link rel="alternate" hreflang="x-default" href="%(site)s%(alt_es)s" />
  <link rel="alternate" type="application/rss+xml" title="%(feed)s" href="%(site)s%(feedurl)s" />
  <meta property="og:type" content="%(og_type)s" />
  <meta property="og:locale" content="%(locale)s" />
  <meta property="og:url" content="%(site)s%(canon)s" />
  <meta property="og:title" content="%(title)s" />
  <meta property="og:description" content="%(desc)s" />
  <meta property="og:image" content="%(site)s%(og_img)s" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:image" content="%(site)s%(og_img)s" />
  <link rel="icon" type="image/svg+xml" href="/assets/img/favicon.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/css/styles.css" />
  <link rel="stylesheet" href="/assets/css/blog.css" />
  <script type="application/ld+json">%(ld)s</script>
</head>""" % dict(lang=lang, boot=THEME_BOOT, title=esc(title), desc=esc(desc), robots=robots, site=SITE,
                  canon=canon_path, alt_es=alt_es, alt_en=alt_en, feed=esc(t["feed"]), feedurl=url_idx(lang) + "feed.xml",
                  og_type=og_type, locale=t["locale"], og_img=og_img, ld=json.dumps(extra_ld, ensure_ascii=False, indent=2))


def nav(lang, href_es, href_en):
    t = T[lang]
    home = "/en/" if lang == "en" else "/"
    return """<body class="blog">
  <header class="nav is-scrolled" id="nav">
    <div class="container nav__inner">
      <a href="%(home)s" class="brand" aria-label="Favio Fernández">%(brand)s</a>
      <nav class="nav__links" aria-label="Principal">
        <a href="%(home)s#work">%(cases)s</a>
        <a href="%(base)s%(idx)s" aria-current="page">%(blog)s</a>
      </nav>
      <div class="nav__right">
        <nav class="lang-toggle" aria-label="%(langl)s">
          <a class="lang-toggle__opt%(es_act)s" href="%(href_es)s" hreflang="es" lang="es">ES</a>
          <span class="lang-toggle__sep" aria-hidden="true">|</span>
          <a class="lang-toggle__opt%(en_act)s" href="%(href_en)s" hreflang="en" lang="en">EN</a>
        </nav>
        <button class="theme-toggle" id="themeToggle" type="button" aria-label="%(theme)s" aria-pressed="false">%(moon)s%(sun)s</button>
        <a href="%(home)s#contact" class="btn btn--pill">%(contact)s</a>
      </div>
    </div>
  </header>
""" % dict(home=home, brand=BRAND_SVG, cases=t["cases"], base=BASE, idx=url_idx(lang), blog=t["blog"], langl=t["lang"],
           es_act=" is-active" if lang == "es" else "", en_act=" is-active" if lang == "en" else "",
           href_es=href_es, href_en=href_en, theme=t["theme"], moon=MOON, sun=SUN, contact=t["contact"])


def pie(lang):
    t = T[lang]
    return """  <footer class="footer">
    <div class="container footer__inner">
      <span class="brand">%s</span>
      <p class="footer__copy">© %d Favio Fernández. %s</p>
    </div>
  </footer>
  <script src="/assets/js/blog.js"></script>
</body>
</html>
""" % (BRAND_SVG, dt.date.today().year, t["rights"])


PERSON = {"@type": "Person", "name": "Favio Fernández", "url": SITE + "/",
          "jobTitle": "Product Manager", "sameAs": ["https://www.linkedin.com/in/favio-fm/"]}


def pagina_post(p, lang):
    t = T[lang]
    es = p if lang == "es" else p["_par"]
    en = p if lang == "en" else p["_par"]
    path = url_post(lang, p["slug"])
    og = "/blog/og/%s.png" % p["slug"]
    draft = p["estado"] != "publicado"
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["titulo"],
          "description": p["descripcion"], "inLanguage": lang, "datePublished": p["fecha"],
          "dateModified": p["fecha"], "url": SITE + path, "mainEntityOfPage": SITE + path,
          "image": SITE + og, "author": PERSON, "publisher": PERSON}
    kicker = "Blog · %s %s · %s" % (t["case"], esc(p.get("caso", "")), fecha_txt(p["fecha_d"], lang)) if p.get("caso") \
        else "Blog · %s" % fecha_txt(p["fecha_d"], lang)
    banner = '<p class="post__draft">%s</p>' % t["draft"] if draft else ""
    hero = ""
    if p.get("imagen"):
        hero = '<figure class="post__hero"><img src="%s%s" alt="%s" width="1536" height="1024" /></figure>' % (
            "", p["imagen"], esc(p.get("imagen_alt", "")))
    return (head(lang, p["titulo"], p["descripcion"], path, url_post("es", es["slug"]), url_post("en", en["slug"]),
                 "article", og, ld, draft)
            + nav(lang, BASE + url_post("es", es["slug"]), BASE + url_post("en", en["slug"]))
            + """  <main class="post">
    <article class="container post__wrap">
      %(banner)s
      <a class="post__back" href="%(base)s%(idx)s">%(back)s</a>
      <p class="post__kicker"><span class="post__bar" aria-hidden="true"></span>%(kicker)s</p>
      <h1 class="post__title">%(title)s</h1>
      <p class="post__lead">%(desc)s</p>
      %(hero)s
      <div class="post__body">
%(body)s
      </div>
      <aside class="post__cta">
        <h2>%(cta_h)s</h2>
        <p>%(cta_p)s</p>
        <a class="btn btn--primary" href="%(home)s#contact">%(cta_btn)s</a>
      </aside>
    </article>
  </main>
""" % dict(banner=banner, base=BASE, idx=url_idx(lang), back=t["back"], kicker=kicker, title=esc(p["titulo"]),
           desc=esc(p["descripcion"]), hero=hero, body=cuerpo_html(p["cuerpo"], lang), cta_h=t["cta_h"], cta_p=t["cta_p"],
           home="/en/" if lang == "en" else "/", cta_btn=t["cta_btn"])
            + pie(lang))


def pagina_indice(posts, lang):
    t = T[lang]
    path = url_idx(lang)
    ld = {"@context": "https://schema.org", "@type": "Blog", "name": t["feed"], "url": SITE + path,
          "inLanguage": lang, "author": PERSON,
          "blogPost": [{"@type": "BlogPosting", "headline": p["titulo"], "url": SITE + url_post(lang, p["slug"]),
                        "datePublished": p["fecha"]} for p in posts]}
    if posts:
        items = "\n".join(
            """        <li class="idx__item">
          <a href="%s%s">
            <span class="idx__meta">%s%s</span>
            <span class="idx__title">%s</span>
            <span class="idx__desc">%s</span>
            <span class="idx__read">%s</span>
          </a>
        </li>""" % (BASE, url_post(lang, p["slug"]), fecha_txt(p["fecha_d"], lang),
                    (" · %s %s" % (t["case"], esc(p["caso"]))) if p.get("caso") else "",
                    esc(p["titulo"]), esc(p["descripcion"]), t["read"]) for p in posts)
        lista = '<ol class="idx__list">\n%s\n      </ol>' % items
    else:
        lista = '<p class="idx__empty">%s</p>' % t["empty"]
    return (head(lang, t["idx_title"], t["idx_desc"], path, url_idx("es"), url_idx("en"), "website",
                 "/assets/img/og-image.png", ld, PREVIEW)
            + nav(lang, BASE + url_idx("es"), BASE + url_idx("en"))
            + """  <main class="idx">
    <div class="container">
      <p class="post__kicker"><span class="post__bar" aria-hidden="true"></span>Blog</p>
      <h1 class="post__title">%s</h1>
      <p class="post__lead">%s</p>
      %s
    </div>
  </main>
""" % (t["idx_h1"], t["idx_lead"], lista)
            + pie(lang))


def feed(posts, lang):
    t = T[lang]
    items = "".join("""
    <item>
      <title>%s</title>
      <link>%s%s</link>
      <guid>%s%s</guid>
      <pubDate>%s</pubDate>
      <description>%s</description>
    </item>""" % (esc(p["titulo"]), SITE, url_post(lang, p["slug"]), SITE, url_post(lang, p["slug"]),
                   dt.datetime.combine(p["fecha_d"], dt.time(12)).strftime("%a, %d %b %Y %H:%M:%S +0000"),
                   esc(p["descripcion"])) for p in posts)
    return """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>%s</title>
    <link>%s%s</link>
    <description>%s</description>
    <language>%s</language>%s
  </channel>
</rss>
""" % (esc(t["feed"]), SITE, url_idx(lang), esc(t["idx_desc"]), lang, items)


def og_png(p, dest):
    """Tarjeta 1200x630 para LinkedIn. Con ilustracion: la ilustracion recortada al centro.
    Sin ilustracion: fondo oscuro, barrita ocre y titulo en Space Grotesk."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1200, 630
    if p.get("imagen"):
        src = os.path.join(ROOT, re.sub(r"\.webp$", ".png", p["imagen"]).strip("/").replace("/", os.sep))
        if os.path.exists(src):
            im = Image.open(src).convert("RGB")
            # se encaja completa (sin recortar) sobre el crema de la ilustracion
            k = min(W / im.width, (H - 30) / im.height)
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
            card = Image.new("RGB", (W, H), im.getpixel((4, 4)))
            card.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
            card.save(dest, "PNG", optimize=True)
            return
        log("AVISO: no existe la imagen %s; se usa la tarjeta de texto" % p["imagen"])
    img = Image.new("RGB", (W, H), "#1f1f22")
    d = ImageDraw.Draw(img)
    # la fuente va en el repo para que la tarea en la nube (Linux) genere la misma imagen
    sg = os.path.join(ROOT, "tools", "fonts", "SpaceGrotesk-VariableFont_wght.ttf")

    def font(size, weight):
        try:
            f = ImageFont.truetype(sg, size)
            try:
                f.set_variation_by_axes([weight])
            except Exception:
                pass
            return f
        except OSError:
            log("AVISO: no se encontro Space Grotesk; se usa la fuente por defecto")
            return ImageFont.load_default(size)

    # circuito tenue a la derecha (anillo + nodos), como el hero
    cx, cy, r = 1010, 330, 230
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline="#3a3328", width=3)
    for (x, y) in [(cx - 120, cy - 100), (cx + 120, cy - 100), (cx, cy + 170)]:
        d.line([(x, y), (cx, cy)], fill="#3a3328", width=3)
        d.ellipse([x - 13, y - 13, x + 13, y + 13], outline="#6b5634", width=3)

    d.rectangle([80, 96, 80 + 54 * 2, 96 + 8], fill="#d8b06a")
    kick = "BLOG · " + (("CASO " + p["caso"].upper()) if p.get("caso") else "FAVIOFM.COM")
    if p.get("_lang") == "en":
        kick = "BLOG · " + (("CASE " + p["caso"].upper()) if p.get("caso") else "FAVIOFM.COM")
    d.text((80, 130), kick, font=font(28, 500), fill="#d8b06a")

    # titulo partido en lineas que quepan en 860 px
    f = font(64, 600)
    words, lines, cur = p["titulo"].split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if d.textlength(test, font=f) > 860 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = test
    lines.append(cur)
    if len(lines) > 4:
        f = font(52, 600)
    y = 200
    for ln in lines[:5]:
        d.text((80, y), ln, font=f, fill="#f5f4f1")
        y += int(f.size * 1.12)
    d.text((80, 540), "Favio Fernández · Product Manager", font=font(30, 500), fill="#cfc9bd")
    d.text((80, 580), "faviofm.com", font=font(26, 400), fill="#97928a")
    img.save(dest, "PNG", optimize=True)


def escribir(rel, contenido):
    dest = os.path.join(OUT, rel.strip("/").replace("/", os.sep))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    io.open(dest, "w", encoding="utf-8", newline="\n").write(contenido)
    log("escrito: " + os.path.relpath(dest, ROOT))


def sitemap(posts_es, posts_en):
    hoy = dt.date.today().isoformat()

    def url(loc, es, en, lastmod):
        return """  <url>
    <loc>%s%s</loc>
    <lastmod>%s</lastmod>
    <xhtml:link rel="alternate" hreflang="es" href="%s%s"/>
    <xhtml:link rel="alternate" hreflang="en" href="%s%s"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="%s%s"/>
  </url>
""" % (SITE, loc, lastmod, SITE, es, SITE, en, SITE, es)

    old = io.open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    m = re.search(r"<loc>https://faviofm\.com/</loc>\s*<lastmod>([\d-]+)", old)
    home_mod = m.group(1) if m else hoy
    s = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n        xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    s += url("/", "/", "/en/", home_mod) + url("/en/", "/", "/en/", home_mod)
    # páginas de casos (las escribe tools/build-casos.py)
    for k in ("summa", "glik", "medicpc", "inac"):
        e, n = "/casos/%s/" % k, "/en/casos/%s/" % k
        s += url(e, e, n, home_mod) + url(n, e, n, home_mod)
    if posts_es:
        last = max(p["fecha"] for p in posts_es)
        s += url("/blog/", "/blog/", "/en/blog/", last) + url("/en/blog/", "/blog/", "/en/blog/", last)
    for p in posts_es:
        e = url_post("es", p["slug"]); n = url_post("en", p["_par"]["slug"])
        s += url(e, e, n, p["fecha"]) + url(n, e, n, p["fecha"])
    s += "</urlset>\n"
    io.open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write(s)
    log("sitemap.xml: %d articulos" % len(posts_es))


def main():
    fuentes = {"es": {}, "en": {}}
    for name in sorted(os.listdir(SRC)):
        m = re.match(r"^(.+)\.(es|en)\.md$", name)
        if not m:
            continue
        p = leer(os.path.join(SRC, name))
        p["_lang"] = m.group(2)
        fuentes[m.group(2)][p["slug"]] = p
    # emparejar ES <-> EN
    for p in fuentes["es"].values():
        par = fuentes["en"].get(p["par"])
        if not par or par["par"] != p["slug"]:
            raise SystemExit("El articulo %s no tiene su par en ingles bien enlazado" % p["slug"])
        if par["estado"] != p["estado"]:
            raise SystemExit("Estados distintos entre %s y %s" % (p["slug"], par["slug"]))
        p["_par"], par["_par"] = par, p
    for p in fuentes["en"].values():
        if "_par" not in p:
            raise SystemExit("El articulo en ingles %s no tiene par en espanol" % p["slug"])

    incluir = lambda p: PREVIEW or p["estado"] == "publicado"
    posts = {lang: sorted([p for p in fuentes[lang].values() if incluir(p)], key=lambda p: p["fecha"], reverse=True)
             for lang in ("es", "en")}

    if PREVIEW and os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "blog", "og"), exist_ok=True)
    for lang in ("es", "en"):
        for p in posts[lang]:
            escribir(url_post(lang, p["slug"]) + "index.html", pagina_post(p, lang))
        escribir(url_idx(lang) + "index.html", pagina_indice(posts[lang], lang))
        if not PREVIEW:
            escribir(url_idx(lang) + "feed.xml", feed(posts[lang], lang))
    for p in posts["es"] + posts["en"]:
        og_png(p, os.path.join(OUT, "blog", "og", p["slug"] + ".png"))
        log("og: blog/og/%s.png" % p["slug"])
    if not PREVIEW:
        sitemap(posts["es"], posts["en"])
    log("OK: %d articulos en espanol, %d en ingles (%s)" % (len(posts["es"]), len(posts["en"]),
                                                          "vista previa" if PREVIEW else "publicados"))


if __name__ == "__main__":
    try:
        main()
    finally:
        LOG.close()
