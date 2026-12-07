"""
Escribe las páginas de los casos en español e inglés:

    casos/<caso>/index.html      (faviofm.com/casos/summa, glik, medicpc, inac)
    en/casos/<caso>/index.html

Por qué un script y no HTML a mano: las ocho páginas comparten cabecera, pie y estructura, y los
datos de cada caso viven en un solo sitio (aquí abajo). Todos salen de blog/_datos.md; lo que ahí
está "por confirmar" no se usa.

Uso, desde la raíz del repo:  python tools/build-casos.py
Escribe un resumen en tools/build-casos.log (la consola de Windows rompe los acentos).
"""
import io, os, html, json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "tools", "build-casos.log")
SITE = "https://faviofm.com"
ORDER = ["summa", "glik", "medicpc", "inac"]

T = {
    "es": {
        "lang": "es", "locale": "es_VE", "home": "/", "back": "← Todos los casos", "mine": "Mi rol",
        "role": "Rol", "team": "Equipo", "cta": "Hablemos de tu producto", "next": "Siguiente caso", "nav": "Principal",
        "theme": "Cambiar tema claro/oscuro", "skip": "Saltar al contenido", "proof": "En la vida real",
        "rights": "Todos los derechos reservados.", "office": "o vuelve a la oficina",
        "bffcap": "3 canales → 1 backend → servicios compartidos",
    },
    "en": {
        "lang": "en", "locale": "en_US", "home": "/en/", "back": "← All cases", "mine": "My role",
        "role": "Role", "team": "Team", "cta": "Let's talk about your product", "next": "Next case", "nav": "Main",
        "theme": "Toggle light/dark theme", "skip": "Skip to content", "proof": "In real life",
        "rights": "All rights reserved.", "office": "or go back to the office",
        "bffcap": "3 channels → 1 backend → shared services",
    },
}

CASOS = {
    "summa": {
        "name": "SUMMA", "glow": ("64%", "58%"),
        "fotos": [("/assets/img/work/sigma-capture.png", {"es": "SUMMA · vista del producto (datos de ejemplo)", "en": "SUMMA · product view (sample data)"}, "contain")],
        "es": {
            "kicker": "Caso 01 · EdTech · abr 2026 – hoy",
            "title": "Un ERP escolar para 5 roles, en piloto con ~1.000 usuarios.",
            "desc": "Caso SUMMA: ERP escolar K-12 para 5 roles. 2 colegios en piloto, ~1.000 usuarios y 7 módulos entregados.",
            "lead": "Un ERP para colegios K-12: una sola herramienta para dirección, coordinación, docentes y familias. Le damos forma junto al founder y el equipo, y aporto tanto en producto como en diseño.",
            "metrics": [("2", "colegios piloto"), ("~1.000", "usuarios"), ("7", "módulos entregados"), ("5 → 1", "roles → producto")],
            "alt": "Ilustración de SUMMA: un aula con pupitres y Favio con una tablet frente a la clase",
            "role": "Project Manager & Product Designer (UX/UI)",
            "team": "Única persona de producto en un equipo de 5 (2 founders, backend y QA). Reporto al founder.",
            "probLabel": "Problema",
            "problem": "Colegios ahogados en trabajo administrativo, con herramientas fragmentadas (Excel, WhatsApp, papel). Los docentes gastan en trámites el tiempo que deberían dar a enseñar; las familias, a ciegas.",
            "mine": ["Aporto a la visión y, con el equipo, defino el alcance y el roadmap.", "Diseño la arquitectura de 5 roles y sus flujos UX.", "Construyo el sistema de diseño y la identidad, junto al equipo.", "Impulsé integrar una pasarela de pago para un producto llave en mano."],
            "decLabel": "Decisiones de producto",
            "dec": ["Multi-tenant: una instancia por sede, misma base.", "UX «for dummies»: pocas decisiones, acción primero.", "Degradar honesto: nunca datos inventados en pantalla.", "Norte: «menos administración, más educación»."],
            "resLabel": "Hoy",
            "result": "2 colegios en piloto, ~1.000 usuarios y 7 módulos entregados.",
        },
        "en": {
            "kicker": "Case 01 · EdTech · Apr 2026 – now",
            "title": "A school ERP for 5 roles, piloting with ~1,000 users.",
            "desc": "SUMMA case: a K-12 school ERP for 5 roles. 2 schools in pilot, ~1,000 users and 7 modules delivered.",
            "lead": "An ERP for K-12 schools: one tool for leadership, coordinators, teachers and families. We shape it together with the founder and the team, and I contribute on both product and design.",
            "metrics": [("2", "pilot schools"), ("~1,000", "users"), ("7", "modules delivered"), ("5 → 1", "roles → product")],
            "alt": "SUMMA illustration: a classroom with desks and Favio holding a tablet in front of the class",
            "role": "Project Manager & Product Designer (UX/UI)",
            "team": "The only product person on a team of 5 (2 founders, backend and QA). I report to the founder.",
            "probLabel": "Problem",
            "problem": "Schools buried in admin work, running on scattered tools (Excel, WhatsApp, paper). Teachers spend on paperwork the time they should spend teaching; families are left in the dark.",
            "mine": ["I contribute to the vision and, with the team, define the scope and the roadmap.", "I design the 5-role architecture and its UX flows.", "I build the design system and the identity, together with the team.", "I pushed to integrate a payment gateway for a turnkey product."],
            "decLabel": "Product decisions",
            "dec": ["Multi-tenant: one instance per campus, same codebase.", "UX “for dummies”: few decisions, action first.", "Honest degradation: never made-up data on screen.", "North star: “less admin, more education”."],
            "resLabel": "Today",
            "result": "2 schools in pilot, ~1,000 users and 7 modules delivered.",
        },
    },
    "glik": {
        "name": "Glik", "glow": ("23%", "29%"), "bff": True, "fotos": [],
        "es": {
            "kicker": "Caso 02 · Fintech de movilidad · mar – may 2026",
            "title": "Un solo backend para todas las apps: ~40% menos costo.",
            "desc": "Caso Glik: app Flutter, PWA y POS sobre un solo BFF. Costo ~40% menor (~USD 50k → ~USD 30k).",
            "lead": "Fintech de arrendamiento de motos, con la mira en LatAm. Diseñé la arquitectura (varias apps conectadas a un solo backend) y el producto.",
            "metrics": [("−40%", "costo del proyecto"), ("~$50k → ~$30k", "presupuesto"), ("3 → 1", "canales → backend")],
            "alt": "Ilustración de Glik: un kiosco con la app, un punto de venta y un rack de servidores, con Favio explicando",
            "role": "Líder de Proyectos / Consultor de Producto",
            "team": "Armé el departamento de tecnología con 2 personas a cargo. Reportaba al dueño.",
            "probLabel": "Problema",
            "problem": "El negocio pivotó de tienda propia a concesionarios aliados. La arquitectura heredada (una sucesión de landings) no sostenía el nuevo modelo: multi-dispositivo, con vendedores externos y sin margen para el fraude.",
            "mine": ["Lideré la arquitectura y el producto: decisiones técnicas y de producto.", "Impact analysis del cambio de alcance.", "Roadmap por fases (MVP → plataforma completa).", "Coordinación del equipo (Flutter, backend, QA).", "El contrato terminó en mayo de 2026 y pasé a trabajar como consultor por razones familiares."],
            "decLabel": "Decisiones de arquitectura",
            "dec": ["Un BFF (backend-for-frontend) como capa única.", "App Flutter + PWA + POS sobre el mismo backend.", "Reusar lo pagado al proveedor vía APIs headless.", "Nativo donde importa: anti-fraude, sesiones, eKYC."],
            "resLabel": "Impacto",
            "result": "Bajé el costo ~40% (~$50k → ~$30k) y dejé una base extensible a nuevos verticales (carros, e-bikes) y a otro país, sin tirar el trabajo previo.",
        },
        "en": {
            "kicker": "Case 02 · Mobility fintech · Mar – May 2026",
            "title": "One backend for every app: ~40% lower cost.",
            "desc": "Glik case: Flutter app, PWA and POS on a single BFF. ~40% lower cost (~USD 50k → ~USD 30k).",
            "lead": "A motorcycle-leasing fintech with its sights on LatAm. I designed the architecture (several apps connected to a single backend) and the product.",
            "metrics": [("−40%", "project cost"), ("~$50k → ~$30k", "budget"), ("3 → 1", "channels → backend")],
            "alt": "Glik illustration: a kiosk running the app, a point of sale and a server rack, with Favio explaining",
            "role": "Project Lead / Product Consultant",
            "team": "I set up the technology department with 2 people reporting to me. I reported to the owner.",
            "probLabel": "Problem",
            "problem": "The business pivoted from its own store to partner dealerships. The inherited architecture (a string of landing pages) couldn't support the new model: multi-device, with external sellers and no room for fraud.",
            "mine": ["I led architecture and product: technical and product decisions.", "Impact analysis of the scope change.", "Phased roadmap (MVP → full platform).", "Team coordination (Flutter, backend, QA).", "The contract ended in May 2026 and I moved to consulting for family reasons."],
            "decLabel": "Architecture decisions",
            "dec": ["A BFF (backend-for-frontend) as the single layer.", "Flutter app + PWA + POS on the same backend.", "Reuse what was already paid to the vendor through headless APIs.", "Native where it matters: anti-fraud, sessions, eKYC."],
            "resLabel": "Impact",
            "result": "I cut the cost ~40% (~$50k → ~$30k) and left a base that extends to new verticals (cars, e-bikes) and another country, without throwing away the earlier work.",
        },
    },
    "medicpc": {
        "name": "MedicPC", "glow": ("38%", "30%"),
        "fotos": [("/assets/img/field/board-1.webp", {"es": "MedicPC · tablero de fuerza y control", "en": "MedicPC · power and control panel"}, "cover"),
                  ("/assets/img/field/board-3.webp", {"es": "MedicPC · cableado de PLC en el tablero", "en": "MedicPC · PLC wiring in the panel"}, "cover"),
                  ("/assets/img/field/board-2.webp", {"es": "MedicPC · montaje en planta", "en": "MedicPC · on-site installation"}, "cover"),
                  ("/assets/img/field/medicpc-variadores.webp", {"es": "MedicPC · gabinete de variadores de frecuencia", "en": "MedicPC · variable-frequency drive cabinet"}, "cover"),
                  ("/assets/img/field/medicpc-tecnicos.webp", {"es": "MedicPC · técnicos trabajando en el tablero", "en": "MedicPC · technicians working on the panel"}, "cover"),
                  ("/assets/img/field/medicpc-planta.webp", {"es": "MedicPC · la planta en operación", "en": "MedicPC · the plant in operation"}, "cover"),
                  ("/assets/img/field/medicpc-planos.webp", {"es": "MedicPC · revisión de planos con el equipo", "en": "MedicPC · reviewing drawings with the team"}, "cover"),
                  ("/assets/img/field/medicpc-lcd.webp", {"es": "MedicPC · prototipo con pantalla LCD", "en": "MedicPC · prototype with LCD display"}, "cover")],
        "es": {
            "kicker": "Caso 03 · Empresa fundada · 2017 – 2024",
            "title": "Fundé y dirigí una empresa de automatización industrial durante 7 años.",
            "desc": "Caso MedicPC: empresa de automatización industrial fundada y dirigida por Favio. 7 años, 8 líneas de producción, 6 clientes industriales.",
            "lead": "Servicios de ingeniería electrónica: tableros de fuerza y control, sistemas embebidos y cableado para plantas industriales. Fundé la empresa, dirigí los proyectos y diseñé la marca.",
            "metrics": [("7 años", "al frente"), ("8", "líneas de producción"), ("6", "clientes industriales"), ("~7", "ingenieros en el equipo")],
            "alt": "Ilustración de MedicPC: un tablero de control con PLC, una cinta transportadora y un brazo robot",
            "role": "Fundador / Director de Proyectos",
            "team": "~7 ingenieros directos y ~10 personas de planta. Reportaba al dueño de cada cliente.",
            "probLabel": "Problema",
            "problem": "Proyectos técnicos complejos, con muchos recursos y sin plan, que terminan en retrasos, sobrecostos y líneas de producción paradas.",
            "mine": ["Organizaba el plan y las tareas: planes de trabajo y cronograma.", "Coordinaba un equipo multidisciplinario y los recursos.", "Medía resultados y rescataba proyectos que venían fallando.", "Diseñé la identidad de la marca (el logo del condensador de flujos)."],
            "decLabel": "Alcance",
            "dec": ["Inyección de plástico, metalmecánica CNC, agricultura.", "Tableros de fuerza y control · sistemas embebidos.", "Clientes industriales como Siemens y Phase II; proyectos de hasta USD 200k por línea.", "Automatización y control de líneas industriales."],
            "resLabel": "Lo que aprendí",
            "result": "Tuvimos 6 clientes en 7 años. Cuando cinco no pudieron sostener su presupuesto de operación, quedamos con uno solo, y no habíamos invertido lo suficiente en vender para reponerlos. Por eso dejé la dirección en 2024.",
        },
        "en": {
            "kicker": "Case 03 · Company founded · 2017 – 2024",
            "title": "I founded and ran an industrial automation company for 7 years.",
            "desc": "MedicPC case: an industrial automation company founded and run by Favio. 7 years, 8 production lines, 6 industrial clients.",
            "lead": "Electronic engineering services: power and control panels, embedded systems and wiring for industrial plants. I founded the company, ran the projects and designed the brand.",
            "metrics": [("7 years", "at the helm"), ("8", "production lines"), ("6", "industrial clients"), ("~7", "engineers on the team")],
            "alt": "MedicPC illustration: a PLC control panel, a conveyor belt and a robot arm",
            "role": "Founder / Project Director",
            "team": "~7 engineers directly and ~10 plant staff. I reported to each client's owner.",
            "probLabel": "Problem",
            "problem": "Complex technical projects, with lots of resources and no plan, that end in delays, cost overruns and production lines at a standstill.",
            "mine": ["I organized the plan and the tasks: work plans and schedules.", "I coordinated a cross-functional team and the resources.", "I measured results and rescued projects that had been failing.", "I designed the brand identity (the flux-capacitor logo)."],
            "decLabel": "Scope",
            "dec": ["Plastic injection, CNC metalworking, agriculture.", "Power and control panels · embedded systems.", "Industrial clients such as Siemens and Phase II; projects up to USD 200k per line.", "Automation and control of industrial lines."],
            "resLabel": "What I learned",
            "result": "We had 6 clients over 7 years. When five could no longer sustain their operating budgets, we were left with one, and we hadn't invested enough in sales to replace them. That's why I stepped down in 2024.",
        },
    },
    "inac": {
        "name": "INAC", "glow": ("35%", "17%"),
        "fotos": [("/assets/img/work/inac-enlace.jpg", {"es": "INAC · instalación de enlace de radio (Maracaibo)", "en": "INAC · radio link installation (Maracaibo)"}, "cover"),
                  ("/assets/img/work/inac-datacenter.jpg", {"es": "INAC · centro de datos", "en": "INAC · data center"}, "cover")],
        "es": {
            "kicker": "Caso 04 · Aviación civil · feb 2025 – feb 2026",
            "title": "Infraestructura TI crítica 24/7 en 42 localidades, 29 de ellas aeropuertos.",
            "desc": "Caso INAC: 42 localidades, 29 de ellas aeropuertos, en operación 24/7. MTTR de 15 minutos y ~30% de optimización presupuestaria.",
            "lead": "Desde la Gerencia de Infraestructura Tecnológica de la aviación civil nacional dirigí RUTA, la Red Unificada de Transporte Aéreo: interconecta las sedes del INAC (CANTV, Digitel y enlaces satelitales), con operación crítica 24/7 y control de tráfico aéreo.",
            "metrics": [("42", "localidades, 29 aeropuertos"), ("15 min", "MTTR promedio"), ("~30%", "optimización presupuestaria"), ("1.256", "incidencias en 3 meses")],
            "alt": "Ilustración del INAC: una sala técnica con racks de servidores, una antena de radar y un puesto de monitoreo",
            "role": "Gerente / Líder de Proyectos de Infraestructura Tecnológica",
            "team": "3 coordinaciones (Soporte Técnico, Redes y Telecomunicaciones, Centro de Datos), ~29 personas en sede y 2 por localidad. Reportaba al gerente general de Tecnología.",
            "probLabel": "Contexto",
            "problem": "Una red nacional que no puede caerse: soporta operaciones críticas y control de tráfico aéreo, sostenida por varios proveedores a la vez.",
            "mine": ["Lideré los proyectos de infraestructura TI y telecomunicaciones de punta a punta.", "Coordiné 3 áreas a la vez (Redes, Soporte Técnico, Centro de Datos) con ~29 personas.", "Implementé GLPI como ITSM y capacité a los equipos: 1.256 incidencias en 3 meses.", "Negocié con proveedores internacionales un presupuesto de seis cifras (USD).", "Preparaba los informes y presentaciones que el gerente general de Tecnología llevaba a Presidencia.", "Era un cargo de confianza: salí con el cambio de junta directiva en febrero de 2026."],
            "decLabel": "Cómo se gestionó",
            "dec": ["Sprints cortos inspirados en Scrum, con Kanban en OpenProject.", "Mesa de servicio con ITSM (GLPI) y el MTTR como métrica guía.", "Proveedores coordinados: CANTV, Digitel y enlaces satelitales.", "Centro de datos y redes bajo estándares de alta disponibilidad."],
            "resLabel": "Resultado",
            "result": "MTTR de 15 minutos y ~30% de optimización presupuestaria, sin afectar la continuidad operativa.",
        },
        "en": {
            "kicker": "Case 04 · Civil aviation · Feb 2025 – Feb 2026",
            "title": "Critical 24/7 IT infrastructure across 42 locations, 29 of them airports.",
            "desc": "INAC case: 42 locations, 29 of them airports, in 24/7 operation. 15-minute MTTR and ~30% budget optimization.",
            "lead": "From the Technology Infrastructure management of Venezuela's civil aviation authority I ran RUTA, the Unified Air Transport Network: it links INAC's sites (CANTV, Digitel and satellite links), with critical 24/7 operation and air traffic control.",
            "metrics": [("42", "locations, 29 airports"), ("15 min", "average MTTR"), ("~30%", "budget optimization"), ("1,256", "incidents in 3 months")],
            "alt": "INAC illustration: a technical room with server racks, a radar antenna and a monitoring desk",
            "role": "Manager / Technology Infrastructure Project Lead",
            "team": "3 units (Technical Support, Networks & Telecom, Data Center), ~29 people at headquarters and 2 per location. I reported to the general manager of Technology.",
            "probLabel": "Context",
            "problem": "A national network that can't go down: it supports critical operations and air traffic control, kept running by several vendors at once.",
            "mine": ["I led the IT infrastructure and telecom projects end to end.", "I coordinated 3 areas at once (Networks, Technical Support, Data Center) with ~29 people.", "I rolled out GLPI as the ITSM and trained the teams: 1,256 incidents in 3 months.", "I negotiated a six-figure (USD) budget with international vendors.", "I prepared the reports and presentations the general manager of Technology took to the Presidency.", "It was a position of trust: I left when the board of directors changed in February 2026."],
            "decLabel": "How it was run",
            "dec": ["Short Scrum-inspired sprints, with Kanban in OpenProject.", "A service desk on ITSM (GLPI), with MTTR as the guiding metric.", "Coordinated vendors: CANTV, Digitel and satellite links.", "Data center and networks under high-availability standards."],
            "resLabel": "Result",
            "result": "15-minute MTTR and ~30% budget optimization, without affecting operational continuity.",
        },
    },
}

COND = ('<svg class="brand__cond" viewBox="257.72 237.71 193.22 193.22" fill="none" aria-hidden="true"><circle class="bc-o" cx="354.33" cy="334.32" r="91.61"/>'
        '<line class="bc-t" x1="388.79" y1="313.88" x2="355.21" y2="339.44"/><polyline class="bc-t" points="322.51 315.68 354.33 340.13 354.33 377.03"/>'
        '<circle class="bc-n" cx="311.01" cy="307.63" r="12.32"/><circle class="bc-n" cx="397.65" cy="307.63" r="12.32"/><circle class="bc-n" cx="354.33" cy="384.88" r="12.32"/></svg>')

e = lambda s: html.escape(s, quote=True)


def url_caso(lang, k):
    return ("/en" if lang == "en" else "") + "/casos/%s/" % k


def pagina(k, lang):
    c, d, t = CASOS[k], CASOS[k][lang], T[lang]
    nxt = ORDER[(ORDER.index(k) + 1) % len(ORDER)]
    url = url_caso(lang, k)
    other = url_caso("en" if lang == "es" else "es", k)
    es_url, en_url = SITE + url_caso("es", k), SITE + url_caso("en", k)
    title = "%s · %s" % (c["name"], d["title"].rstrip("."))
    ld = {
        "@context": "https://schema.org", "@type": "Article", "inLanguage": lang,
        "headline": d["title"], "description": d["desc"], "url": SITE + url,
        "image": SITE + "/assets/img/ilustraciones/caso-%s.png" % k,
        "author": {"@type": "Person", "@id": SITE + "/#favio", "name": "Favio Fernández", "url": SITE + "/",
                   "sameAs": ["https://www.linkedin.com/in/favio-fm/"]},
        "isPartOf": {"@type": "WebSite", "url": SITE + "/"},
    }
    metrics = "".join('<div><dt>%s</dt><dd>%s</dd></div>' % (e(l), e(n)) for n, l in d["metrics"])
    li = lambda xs: "".join('<li><span aria-hidden="true">→</span><span>%s</span></li>' % e(x) for x in xs)
    gx, gy = c["glow"]
    visual = ('<figure class="cv__ilus"><span class="ilus" style="--gx:%s;--gy:%s">'
              '<img src="/assets/img/ilustraciones/caso-%s.webp" width="1200" height="800" alt="%s" />'
              '<span class="glow" aria-hidden="true"></span></span></figure>') % (gx, gy, k, e(d["alt"]))
    extra = ""
    if c.get("bff"):
        extra = ('<figure class="bff"><div class="bff__row"><span class="bff__ch">App Flutter</span><span class="bff__ch">PWA</span><span class="bff__ch">POS</span></div>'
                 '<div class="vtrace bff__line" aria-hidden="true"></div><span class="bff__core">BFF · backend-for-frontend</span>'
                 '<div class="vtrace bff__line bff__line--2" aria-hidden="true"></div>'
                 '<div class="bff__row"><span class="bff__svc">ERP Odoo</span><span class="bff__svc">OCR</span><span class="bff__svc">Auth</span></div>'
                 '<figcaption>%s</figcaption></figure>') % e(t["bffcap"])
    if c["fotos"]:
        extra = '<div class="cv__fotos">' + "".join(
            '<figure class="cv__foto cv__foto--%s"><img src="%s" alt="%s" loading="lazy" /><figcaption>%s</figcaption></figure>'
            % (fit, src, e(cap[lang]), e(cap[lang])) for src, cap, fit in c["fotos"]) + "</div>"
    nl = "\n"
    return f"""<!DOCTYPE html>
<!-- GENERADO por tools/build-casos.py. No editar a mano. -->
<html lang="{lang}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="color-scheme" content="light dark" />
  <script>document.documentElement.classList.add('js');(function(){{try{{var t=localStorage.getItem('favio-theme')||(window.matchMedia&&window.matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light');document.documentElement.setAttribute('data-theme',t);}}catch(e){{}}}})();</script>
  <title>{e(title)} · Favio Fernández</title>
  <meta name="description" content="{e(d['desc'])}" />
  <link rel="canonical" href="{SITE}{url}" />
  <link rel="alternate" hreflang="es" href="{es_url}" />
  <link rel="alternate" hreflang="en" href="{en_url}" />
  <link rel="alternate" hreflang="x-default" href="{es_url}" />
  <meta property="og:type" content="article" />
  <meta property="og:locale" content="{t['locale']}" />
  <meta property="og:url" content="{SITE}{url}" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(d['desc'])}" />
  <meta property="og:image" content="{SITE}/assets/img/ilustraciones/caso-{k}.png" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="icon" type="image/svg+xml" href="/assets/img/favicon.svg" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/assets/css/styles.css" />
  <script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body class="caso">
  <a class="skip" href="#main">{e(t['skip'])}</a>
  <header class="nav" id="nav">
    <div class="container nav__inner">
      <a href="{t['home']}" class="brand" aria-label="Favio Fernández">{COND}<span class="brand__txt">favio<span class="brand__accent">fm</span></span></a>
      <a class="cv__back" href="{t['home']}#casos">{e(t['back'])}</a>
      <div class="nav__right">
        <nav class="lang-toggle" aria-label="Idioma / Language">
          <a class="lang-toggle__opt{' is-active' if lang == 'es' else ''}" data-lang="es" href="{url if lang == 'es' else other}" hreflang="es" lang="es"{' aria-current="page"' if lang == 'es' else ''}>ES</a>
          <span class="lang-toggle__sep" aria-hidden="true">|</span>
          <a class="lang-toggle__opt{' is-active' if lang == 'en' else ''}" data-lang="en" href="{url if lang == 'en' else other}" hreflang="en" lang="en"{' aria-current="page"' if lang == 'en' else ''}>EN</a>
        </nav>
        <button class="theme-toggle" id="themeToggle" type="button" aria-label="{e(t['theme'])}" aria-pressed="false">
          <svg class="ti-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z"/></svg>
          <svg class="ti-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.2v2.4M12 19.4v2.4M4.2 4.2l1.7 1.7M18.1 18.1l1.7 1.7M2.2 12h2.4M19.4 12h2.4M4.2 19.8l1.7-1.7M18.1 5.9l1.7-1.7"/></svg>
        </button>
      </div>
    </div>
  </header>

  <main id="main" class="container cv">
    <section class="cv__head" data-on>
      <p class="kicker">{e(d['kicker'])}</p>
      <h1 class="cv__title"><span class="mask"><span class="rise">{e(d['title'])}</span></span></h1>
      <p class="cv__lead">{e(d['lead'])}</p>
      <dl class="cv__metrics">{metrics}</dl>
    </section>

    <section class="cv__visual" data-on>
      {visual}
      {extra}
    </section>

    <section class="cv__body">
      <dl class="facts cv__facts">
        <dt>{e(t['role'])}</dt><dd><strong>{e(d['role'])}</strong></dd>
        <dt>{e(t['team'])}</dt><dd>{e(d['team'])}</dd>
        <dt class="is-res">{e(d['probLabel'])}</dt><dd class="is-res">{e(d['problem'])}</dd>
      </dl>
      <div class="cv__cols">
        <div><h2 class="cv__h">{e(t['mine'])}</h2><ul class="cv__list">{li(d['mine'])}</ul></div>
        <div><h2 class="cv__h">{e(d['decLabel'])}</h2><ul class="cv__list">{li(d['dec'])}</ul></div>
      </div>
    </section>

    <section class="cv__res" data-on>
      <p class="cv__reslabel">{e(d['resLabel'])}</p>
      <p class="cv__result"><span class="mask"><span class="rise">{e(d['result'])}</span></span></p>
    </section>

    <nav class="cv__next" aria-label="{e(CASOS[nxt]['name'])}">
      <a class="btn btn--primary btn--round" href="{t['home']}#contacto">{e(t['cta'])}</a>
      <span class="cv__nextwrap"><a class="cv__nextlink" href="{url_caso(lang, nxt)}">{e(t['next'])} · {e(CASOS[nxt]['name'])} →</a>
      <a class="cv__office" href="{t['home']}#oficina">{e(t['office'])}</a></span>
    </nav>
  </main>

  <footer class="footer">
    <div class="container footer__inner">
      <span class="brand">{COND}<span class="brand__txt">favio<span class="brand__accent">fm</span></span></span>
      <p class="footer__copy">© 2026 Favio Fernández. {e(t['rights'])}</p>
    </div>
  </footer>
  <script src="/assets/js/sitio.js" defer></script>
</body>
</html>
"""


def main():
    log = []
    for k in ORDER:
        for lang in ("es", "en"):
            rel = url_caso(lang, k).strip("/").replace("/", os.sep)
            dest = os.path.join(ROOT, rel, "index.html")
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            io.open(dest, "w", encoding="utf-8", newline="\n").write(pagina(k, lang))
            log.append("escrito: " + os.path.relpath(dest, ROOT))
    log.append("OK")
    io.open(LOG, "w", encoding="utf-8").write("\n".join(log) + "\n")


if __name__ == "__main__":
    main()
