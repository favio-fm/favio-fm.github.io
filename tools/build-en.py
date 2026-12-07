"""
Genera en/index.html (inglés con el texto ya escrito en el HTML) y los datos
estructurados JSON-LD de las dos versiones.

Por qué existe: el cambio de idioma era solo JavaScript en la misma URL, así que
Google indexaba el español y los LLM (que no ejecutan JS) nunca veían el inglés.

Uso, desde la raíz del repo, cada vez que cambie index.html o assets/js/i18n.js:

    python tools/build-en.py

Escribe un resumen en tools/build-en.log (la consola de Windows rompe los acentos).
"""
import io, json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "index.html")
I18N = os.path.join(ROOT, "assets", "js", "i18n.js")
OUT = os.path.join(ROOT, "en", "index.html")
LOG = os.path.join(ROOT, "tools", "build-en.log")
SITE = "https://faviofm.com/"


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write(s)


def parse_i18n(src):
    """Devuelve {'es': {...}, 'en': {...}} leyendo las líneas "clave": "valor"."""
    tables, cur = {}, None
    for line in src.splitlines():
        m = re.match(r'^\s{2}"(es|en)":\s*\{', line)
        if m:
            cur = tables.setdefault(m.group(1), {})
            continue
        m = re.match(r'^\s+"([^"]+)":\s*("(?:[^"\\]|\\.)*")\s*,?\s*$', line)
        if m and cur is not None:
            cur[m.group(1)] = json.loads(m.group(2))
    return tables


def inner_span(doc, start):
    """Dado el índice de un '<tag', devuelve (fin_apertura, inicio_cierre) del elemento."""
    tag = re.match(r"<([a-zA-Z0-9]+)", doc[start:]).group(1)
    open_end = doc.index(">", start) + 1
    depth, i = 1, open_end
    pat = re.compile(r"<(/?)%s\b[^>]*>" % tag)
    while depth:
        m = pat.search(doc, i)
        if not m:
            raise ValueError("cierre no encontrado para <%s> en %d" % (tag, start))
        if m.group(0).endswith("/>"):
            pass
        elif m.group(1):
            depth -= 1
        else:
            depth += 1
        i = m.end()
        if depth == 0:
            return open_end, m.start()


def translate(doc, table, log):
    missing = set()
    out, pos = [], 0
    for m in re.finditer(r'data-i18n="([^"]+)"', doc):
        key = m.group(1)
        if key == "meta.description" or m.start() < pos:
            continue
        if key not in table:
            missing.add(key)
            continue
        start = doc.rfind("<", 0, m.start())
        a, b = inner_span(doc, start)
        val = table[key]
        if "<" not in val:
            val = html.escape(val, quote=False)
        out.append(doc[pos:a]); out.append(val); pos = b
    out.append(doc[pos:])
    doc = "".join(out)
    for k in sorted(missing):
        log.append("sin traducción (queda en español): " + k)
    return doc


def ld_block(lang, t):
    url = SITE if lang == "es" else SITE + "en/"
    person = {
        "@type": "Person",
        "@id": SITE + "#favio",
        "name": "Favio Fernández",
        "givenName": "Favio",
        "familyName": "Fernández",
        "jobTitle": "Product Manager",
        "description": t["meta.description"],
        "url": SITE,
        "image": SITE + "assets/img/favio.jpg",
        "email": "mailto:contacto@faviofm.com",
        "sameAs": ["https://www.linkedin.com/in/favio-fm/"],
        "address": {"@type": "PostalAddress", "addressCountry": "VE"},
        "knowsLanguage": ["es", "en"],
        "worksFor": [
            {"@type": "Organization", "name": "Andrómeda Ventures"},
            {"@type": "Organization", "name": "SUMMA"},
        ],
        "alumniOf": [
            {"@type": "CollegeOrUniversity", "name": "Universidad Simón Bolívar"},
            {"@type": "CollegeOrUniversity", "name": "IUT Dr. Federico Rivero Palacios"},
        ],
        "knowsAbout": (
            ["Product management", "Product discovery", "UX/UI", "Roadmap y priorización (RICE)",
             "Desarrollo asistido por IA", "Arquitectura BFF", "ITSM (GLPI)", "Agile", "Scrum", "Kanban"]
            if lang == "es" else
            ["Product management", "Product discovery", "UX/UI", "Roadmapping and prioritization (RICE)",
             "AI-assisted development", "BFF architecture", "ITSM (GLPI)", "Agile", "Scrum", "Kanban"]
        ),
    }
    data = {
        "@context": "https://schema.org",
        "@type": "ProfilePage",
        "url": url,
        "inLanguage": lang,
        "name": "Favio Fernández · Product Manager",
        "mainEntity": person,
    }
    body = json.dumps(data, ensure_ascii=False, indent=2)
    body = "\n".join("  " + l for l in body.splitlines())
    return ('<!-- ld:start (generado por tools/build-en.py) -->\n'
            '  <script type="application/ld+json">\n' + body + '\n  </script>\n'
            '  <!-- ld:end -->')


def set_ld(doc, block):
    nl = "\r\n" if "\r\n" in doc else "\n"
    new, n = re.subn(r"<!-- ld:start.*?<!-- ld:end -->", lambda m: block.replace("\n", nl), doc, flags=re.S)
    if n != 1:
        raise ValueError("marcadores ld:start/ld:end no encontrados en index.html")
    return new


def sub1(doc, old, new, log, what):
    n = doc.count(old)
    if n == 0:
        log.append("AVISO: no se encontró " + what)
        return doc
    return doc.replace(old, new)


# Textos sin data-i18n (organizaciones, alt de imágenes, rótulos de lightbox).
# Si alguno ya no aparece en index.html, el log lo avisa.
EN_LITERALS = [
    ('aria-label="Principal"', 'aria-label="Main"'),
    ('aria-label="Secciones"', 'aria-label="Sections"'),
    ('aria-label="Cambiar tema claro/oscuro"', 'aria-label="Toggle light/dark theme"'),
    ('aria-label="Casos"', 'aria-label="Cases"'),
    ('aria-roledescription="juego" aria-label="Oficina: lleva a Favio a conversar con el equipo"',
     'aria-roledescription="game" aria-label="Office: take Favio to talk with the team"'),
    ('alt="Ilustración de SUMMA: un aula con pupitres y Favio con una tablet frente a la clase"',
     'alt="SUMMA illustration: a classroom with desks and Favio holding a tablet in front of the class"'),
    ('alt="Ilustración de Glik: un kiosco con la app, un punto de venta y un rack de servidores, con Favio explicando"',
     'alt="Glik illustration: a kiosk running the app, a point of sale and a server rack, with Favio explaining"'),
    ('alt="Ilustración de MedicPC: un tablero de control con PLC, una cinta transportadora y un brazo robot"',
     'alt="MedicPC illustration: a PLC control panel, a conveyor belt and a robot arm"'),
    ('alt="Ilustración del INAC: una sala técnica con racks de servidores, una antena de radar y un puesto de monitoreo"', 'alt="INAC illustration: a technical room with server racks, a radar antenna and a monitoring desk"'),
    ('alt="Ilustración: Favio en su escritorio, listo para conversar"', 'alt="Illustration: Favio at his desk, ready to talk"'),
    ("faviofm.com/casos/", "faviofm.com/en/casos/"),
]


def main():
    log = []
    src = read(SRC)
    t = parse_i18n(read(I18N))
    es, en = t["es"], t["en"]

    # 1) JSON-LD en la versión en español (se reescribe solo ese bloque)
    src = set_ld(src, ld_block("es", es))
    write(SRC, src)

    # 2) Versión en inglés
    doc = src
    doc = sub1(doc, '<html lang="es">', '<html lang="en">', log, "html lang")
    doc = set_ld(doc, ld_block("en", en))
    doc = translate(doc, en, log)
    for es_txt, en_txt in EN_LITERALS:
        doc = sub1(doc, es_txt, en_txt, log, "literal «%s»" % es_txt[:40])
    # meta description y Open Graph
    doc = re.sub(r'(<meta name="description" data-i18n="meta.description"\s+content=")[^"]*(")',
                 lambda m: m.group(1) + html.escape(en["meta.description"]) + m.group(2), doc)
    doc = re.sub(r'(<meta property="og:description" content=")[^"]*(")',
                 lambda m: m.group(1) + html.escape(en["meta.description"]) + m.group(2), doc)
    doc = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")',
                 lambda m: m.group(1) + html.escape(en["meta.description"]) + m.group(2), doc)
    # título: <title>, og:title y twitter:title
    doc = doc.replace(es["meta.title"], en["meta.title"])
    doc = sub1(doc, 'content="Favio Fernández, Product Manager y Product Designer"',
               'content="Favio Fernández, Product Manager & Product Designer"', log, "og:image:alt")
    doc = sub1(doc, '<link rel="canonical" href="https://faviofm.com/" />',
               '<link rel="canonical" href="https://faviofm.com/en/" />', log, "canonical")
    doc = sub1(doc, '<meta property="og:url" content="https://faviofm.com/" />',
               '<meta property="og:url" content="https://faviofm.com/en/" />', log, "og:url")
    doc = sub1(doc, '<meta property="og:locale" content="es_VE" />',
               '<meta property="og:locale" content="en_US" />', log, "og:locale")
    doc = sub1(doc, '<meta property="og:locale:alternate" content="en_US" />',
               '<meta property="og:locale:alternate" content="es_VE" />', log, "og:locale:alternate")
    # selector de idioma: ahora la página activa es EN
    doc = sub1(doc, 'class="lang-toggle__opt is-active" data-lang="es" href="./" hreflang="es" lang="es" aria-current="page"',
               'class="lang-toggle__opt" data-lang="es" href="../" hreflang="es" lang="es"', log, "toggle ES")
    doc = sub1(doc, 'class="lang-toggle__opt" data-lang="en" href="en/" hreflang="en" lang="en"',
               'class="lang-toggle__opt is-active" data-lang="en" href="./" hreflang="en" lang="en" aria-current="page"', log, "toggle EN")
    # rutas relativas: /en/ está un nivel más abajo
    doc = doc.replace('"assets/', '"../assets/').replace("'assets/", "'../assets/")
    # CV en inglés
    doc = doc.replace('../assets/cv/CV_FavioFernandez.pdf', '../assets/cv/CV_FavioFernandez_EN.pdf')
    # primer mensaje de la terminal del hero, ya en inglés (sin JS también se lee)
    m = re.search(r'data-msgs-en="([^"|]*)', doc)
    if m:
        doc = re.sub(r'(<span class="hero__term-msg" id="heroTermMsg">)[^<]*(</span>)',
                     lambda x: x.group(1) + m.group(1) + x.group(2), doc)
    nl = "\r\n" if "\r\n" in doc else "\n"
    doc = doc.replace("<!DOCTYPE html>", "<!DOCTYPE html>" + nl +
                      "<!-- GENERADO por tools/build-en.py desde index.html + assets/js/i18n.js. No editar a mano. -->", 1)
    write(OUT, doc)

    left = len(re.findall(r"[áéíóúñ¿¡]", re.sub(r"<script.*?</script>|<!--.*?-->", "", doc, flags=re.S)))
    log.append("OK: en/index.html escrito (%d caracteres)" % len(doc))
    log.append("caracteres con acento en el HTML en inglés (nombres propios incluidos): %d" % left)
    with io.open(LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(log) + "\n")


if __name__ == "__main__":
    main()
