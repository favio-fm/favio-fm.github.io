"""
Arma escenas isométricas con las piezas sueltas de assets/img/kit/ (ver kit-recortar.py).

    python tools/escena-kit.py <escena> <salida.png>

Todas las piezas se escalan y se colocan sobre la MISMA rejilla 2:1 que dibujan las baldosas, así
el piso y los muebles quedan con el mismo ángulo (antes cada escena generada traía su propia
perspectiva y los muebles se veían torcidos sobre el piso). El orden de dibujo va de atrás hacia
adelante por la fila isométrica (i + j).

Coordenadas: i crece hacia abajo a la derecha, j hacia abajo a la izquierda; (0, 0) es la esquina
del fondo. Cada objeto ocupa un rectángulo de a x b baldosas a partir de (i, j).
"""
import io, os, sys
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, "assets", "img", "kit")
ILU = os.path.join(ROOT, "assets", "img", "ilustraciones")
PARED_DER = (-0.09, 0.07)  # ajuste del espejo: el grosor de la pared queda del otro lado
TW = 160  # ancho de una baldosa en px (alto = TW/2); se reduce al final
log = []
_cache = {}


def pieza(nombre):
    if nombre not in _cache:
        ruta = os.path.join(KIT, nombre + ".png") if "/" not in nombre else os.path.join(ILU, nombre + ".png")
        im = Image.open(ruta).convert("RGBA")
        _cache[nombre] = im.crop(im.getbbox())
    return _cache[nombre]


def punto(i, j, o):
    """Esquina superior del rombo (i, j) en pantalla."""
    return o[0] + (i - j) * TW / 2, o[1] + (i + j) * TW / 4


def bajar(im, k):
    """Quita k px de alto a una pared sin deformarla: en cada columna saca una franja justo bajo
    el remate de arriba, así el remate y la base quedan con su ángulo."""
    import numpy as np
    a = np.asarray(im).copy()
    out = np.zeros_like(a)
    for x in range(a.shape[1]):
        col = a[:, x]
        filas = np.nonzero(col[:, 3] > 0)[0]
        if len(filas) < k + 10:
            out[:, x] = col
            continue
        c0 = filas[0] + max(6, (filas[-1] - filas[0]) // 8)
        nueva = np.concatenate([np.zeros((k, 4), a.dtype), col[:c0], col[c0 + k:]])
        out[:, x] = nueva
    im = Image.fromarray(out, "RGBA")
    return im.crop(im.getbbox())


def colocar(lienzo, o, nombre, i, j, a=1, b=1, esp=False, dx=0, dy=0, ancho=None, alto=None, baja=0):
    """Pega la pieza con su base sobre la huella a x b. ancho/alto fuerzan el tamaño en baldosas.
    baja: fracción del alto de la pared que se quita (paredes más bajas para escenas anchas)."""
    im = pieza(nombre)
    if esp:
        im = ImageOps.mirror(im)
    if alto is not None:  # personajes: se escalan por alto (en baldosas de ancho)
        h = round(alto * TW)
        w = round(im.width * h / im.height)
    else:
        w = round((ancho if ancho is not None else (a + b) / 2) * TW)
        h = round(im.height * w / im.width)
    im = im.resize((w, h), Image.LANCZOS)
    if baja:
        im = bajar(im, round(baja * TW))
        h = im.height
    # base de la huella: vértice inferior (i+a, j+b); centro x de la huella
    xb, yb = punto(i + a, j + b, o)
    xl, _ = punto(i, j + b, o)
    xr, _ = punto(i + a, j, o)
    cx = (xl + xr) / 2
    lienzo.alpha_composite(im, (round(cx - w / 2 + dx * TW), round(yb - h + dy * TW)))


def piso(lienzo, o, ni, nj, nombre="baldosa"):
    if not os.path.exists(os.path.join(KIT, nombre + ".png")):
        log.append("falta %s: se usa la baldosa del kit" % nombre)
        nombre = "baldosa"
    t = pieza(nombre)
    w = TW + 2
    t = t.resize((w, round(t.height * w / t.width)), Image.LANCZOS)
    for s in range(ni + nj - 1):
        for i in range(ni):
            j = s - i
            if 0 <= j < nj:
                x, y = punto(i, j, o)
                lienzo.alpha_composite(t, (round(x - w / 2), round(y)))


# ---------------------------------------------------------------- escenas
# cada objeto: (pieza, i, j, a, b, opciones). Se dibujan ordenados por i+j+a+b (su vértice de adelante)

ESCENAS = {
    "banner": {
        "piso": (6, 3),
        "paredes": True,
        "alto_pared": 0.9,
        "objetos": [
            # pared izquierda (i = 0): piezas que miran hacia +i, tal como vienen en el kit
            ("pizarra", 0.05, 1.05, 0.5, 1.3, {"ancho": 1.05}),
            
            # pared derecha (j = 0): en espejo para que miren hacia +j
            ("mata", 0.05, 0.05, 0.6, 0.6, {"ancho": 0.55}),
            ("estante", 3.7, 0.02, 1.2, 0.5, {"ancho": 0.85, "esp": True}),
            ("pantalla", 1.25, 0.0, 1.2, 0.08, {"ancho": 0.66, "esp": True, "dy": -0.36}),
            ("archivero", 5.2, 0.05, 0.55, 0.5, {"ancho": 0.46}),
            ("papelera", 4.95, 0.75, 0.35, 0.35, {"ancho": 0.26}),  # junto al estante
            # escritorio mirando hacia nosotros: Codex trabaja sentada detrás y se le ve la cara
            ("escritorio-codex", 2.6, 0.95, 1.4, 1.0, {"ancho": 1.35}),
            ("favio/senalando", 1.0, 2.3, 0.5, 0.5, {"alto": 1.2}),
            # Claude de pie mira hacia +j (abajo a la izquierda): hacia Favio
            ("iso-claude-frente", 1.8, 1.75, 0.6, 0.6, {"alto": 0.48}),
        ],
    },
    # ---- casos: cada escena cuenta el caso con objetos que tienen sentido ahí
    "summa": {  # ERP escolar: aula con pupitres, Favio con la tablet frente a la clase
        "piso": (6, 3), "baldosa": "baldosa-escuela", "paredes": True, "pared": "aula",
        "objetos": [
            ("pizarra", 0.05, 0.9, 0.5, 1.3, {"ancho": 1.05}),
            ("mata", 0.05, 0.05, 0.6, 0.6, {"ancho": 0.55}),
            ("pantalla", 2.2, 0.0, 1.2, 0.08, {"ancho": 0.66, "esp": True, "dy": -0.36}),
            ("estante", 4.4, 0.02, 1.2, 0.5, {"ancho": 0.85, "esp": True}),
            ("pupitre", 1.0, 0.8, 0.8, 0.8, {"ancho": 0.62}),
            ("pupitre", 1.0, 1.9, 0.8, 0.8, {"ancho": 0.62}),
            ("pupitre", 2.2, 0.8, 0.8, 0.8, {"ancho": 0.62}),
            ("pupitre", 2.2, 1.9, 0.8, 0.8, {"ancho": 0.62}),
            ("favio/con-tablet", 4.0, 1.3, 0.5, 0.5, {"alto": 1.2}),
            ("iso-claude-frente", 4.7, 1.0, 0.6, 0.6, {"alto": 0.46}),
            ("iso-codex-laptop", 3.2, 2.2, 0.6, 0.6, {"alto": 0.46}),
        ],
    },
    "glik": {  # un solo BFF para la app, la PWA y el punto de venta
        "piso": (6, 3), "baldosa": "baldosa-tienda", "paredes": True, "pared": "tienda",
        "objetos": [
            ("mata", 0.05, 0.05, 0.6, 0.6, {"ancho": 0.55}),
            ("rack-servidores", 2.6, 0.05, 0.7, 0.6, {"ancho": 0.6, "esp": True}),
            ("pantalla", 1.2, 0.0, 1.2, 0.08, {"ancho": 0.66, "esp": True, "dy": -0.36}),
            ("kiosco-app", 0.1, 1.4, 0.6, 0.6, {"ancho": 0.45}),
            ("terminal-pos", 4.0, 0.9, 1.2, 0.8, {"ancho": 1.0}),
            ("escritorio-claude", 1.3, 0.9, 1.3, 0.9, {"ancho": 1.25}),
            ("favio/explicando", 3.15, 2.25, 0.5, 0.5, {"alto": 1.2}),
            ("iso-codex-frente", 1.9, 2.2, 0.6, 0.6, {"alto": 0.5}),
        ],
    },
    "medicpc": {  # automatización industrial: tablero PLC, cinta y brazo robot
        "piso": (6, 3), "baldosa": "baldosa-industrial", "paredes": True, "pared": "industria",
        "objetos": [
            ("tablero-plc", 0.6, 0.02, 1.0, 0.5, {"ancho": 0.8, "esp": True}),
            ("cinta-transportadora", 2.2, 0.6, 1.6, 0.9, {"ancho": 1.3}),
            ("brazo-robot", 4.0, 0.2, 1.0, 1.0, {"ancho": 1.0}),
            ("favio/senalando", 1.45, 2.25, 0.5, 0.5, {"alto": 1.2}),
            ("iso-codex-laptop", 2.6, 2.1, 0.6, 0.6, {"alto": 0.46}),
            ("iso-claude-frente", 4.4, 1.7, 0.6, 0.6, {"alto": 0.46}),
        ],
    },
    "inac": {  # red de 27 aeropuertos: racks, radar y el puesto de monitoreo
        "piso": (6, 3), "baldosa": "baldosa-datacenter", "paredes": True, "pared": "tecnica",
        "objetos": [
            ("antena-radar", 0.1, 0.1, 0.8, 0.8, {"ancho": 0.6}),
            ("rack-servidores", 2.5, 0.05, 0.7, 0.6, {"ancho": 0.6, "esp": True}),
            ("rack-claude", 1.25, 0.05, 1.0, 0.9, {"ancho": 0.9}),  # Claude conectada al rack
            ("pantalla", 3.5, 0.0, 1.2, 0.08, {"ancho": 0.66, "esp": True, "dy": -0.36}),
            ("archivero", 5.2, 0.05, 0.55, 0.5, {"ancho": 0.46}),
            ("escritorio-codex", 3.3, 0.95, 1.3, 0.9, {"ancho": 1.25}),
            ("favio/pensando", 0.75, 2.3, 0.5, 0.5, {"alto": 1.2}),
        ],
    },
}


# estilos de pared por ambiente: cara (pared izquierda; la derecha va un 9 % más oscura), zócalo,
# media pared de otro color (mitad) y paneles verticales cada cierto número de baldosas
ESTILOS_PARED = {
    "oficina": {"cara": (235, 222, 203), "zocalo": (196, 182, 160)},
    "aula": {"cara": (238, 230, 212), "mitad": ((150, 190, 160), 0.42), "zocalo": (96, 130, 104)},
    "industria": {"cara": (170, 176, 182), "zocalo": "franja", "paneles": (1.0, (128, 134, 140))},
    "tecnica": {"cara": (226, 230, 234), "zocalo": (150, 158, 168), "paneles": (0.75, (196, 202, 210))},
    "tienda": {"cara": (244, 238, 228), "zocalo": (150, 98, 58), "alto_zocalo": 0.12},
}


def paredes(lienzo, o, ni, nj, alto=0.9, grosor=0.12, estilo="oficina"):
    """Muros del fondo dibujados de una pieza, con el estilo del ambiente.
    Se dibujan en vez de pegar tramos del kit: los tramos dejaban remates sueltos en cada unión
    y la pared derecha salía en espejo, con el grosor del lado equivocado."""
    from PIL import ImageDraw
    d = ImageDraw.Draw(lienzo)
    E = ESTILOS_PARED[estilo]
    H = alto * TW
    LINEA, TAPA, FIN = (40, 36, 44, 255), (150, 150, 150, 255), (118, 116, 118, 255)
    osc = lambda c, f=0.91: tuple(round(v * f) for v in c[:3]) + (255,)
    col = lambda c: tuple(c[:3]) + (255,)
    up = lambda q, k=H: (q[0], q[1] - k)
    mv = lambda q, v: (q[0] + v[0], q[1] + v[1])
    ti = (-TW / 2 * grosor, -TW / 4 * grosor)  # hacia afuera de la pared izquierda (-i)
    tj = (TW / 2 * grosor, -TW / 4 * grosor)   # hacia afuera de la pared derecha (-j)
    z = E.get("alto_zocalo", 0.07) * TW

    def cara(p0, n, paso, f):
        """Una pared: p0 = esquina del fondo, paso(t) = punto a t baldosas, f = factor de sombra."""
        p1 = paso(n)
        d.polygon([p0, p1, up(p1), up(p0)], fill=osc(E["cara"], f))
        if "mitad" in E:
            c, h = E["mitad"]
            d.polygon([p0, p1, up(p1, h * TW), up(p0, h * TW)], fill=osc(c, f))
            d.line([up(p0, h * TW), up(p1, h * TW)], fill=osc(c, f * 0.8), width=3)
        if "paneles" in E:
            cada, c = E["paneles"]
            t = cada
            while t < n - 0.01:
                q = paso(t)
                d.line([q, up(q)], fill=osc(c, f), width=2)
                t += cada
        if E["zocalo"] == "franja":  # franja de seguridad amarilla y negra
            t, k = 0.0, 0
            while t < n - 0.001:
                t2 = min(n, t + 0.25)
                q0, q1 = paso(t), paso(t2)
                d.polygon([q0, q1, up(q1, z * 1.4), up(q0, z * 1.4)], fill=osc((232, 186, 40) if k % 2 == 0 else (34, 34, 38), f))
                t, k = t2, k + 1
        else:
            d.polygon([p0, p1, up(p1, z), up(p0, z)], fill=osc(E["zocalo"], f))

    # pared derecha (a lo largo de i, j = 0), un poco más oscura
    a0, a1 = punto(0, 0, o), punto(ni, 0, o)
    cara(a0, ni, lambda t: punto(t, 0, o), 0.91)
    d.polygon([a1, mv(a1, tj), up(mv(a1, tj)), up(a1)], fill=FIN, outline=LINEA, width=3)
    # pared izquierda (a lo largo de j, i = 0)
    b0, b1 = punto(0, 0, o), punto(0, nj, o)
    cara(b0, nj, lambda t: punto(0, t, o), 1.0)
    d.polygon([b1, mv(b1, ti), up(mv(b1, ti)), up(b1)], fill=FIN, outline=LINEA, width=3)
    # remates de arriba, unidos en la esquina
    esq = up(mv(mv(a0, ti), tj))
    d.polygon([up(a0), up(a1), up(mv(a1, tj)), up(mv(a0, tj)), esq, up(mv(b0, ti)), up(mv(b1, ti)), up(b1)], fill=TAPA, outline=LINEA, width=3)
    # contornos de las caras
    d.line([up(b1), up(b0), up(a1)], fill=LINEA, width=3)
    d.line([b1, up(b1)], fill=LINEA, width=3)
    d.line([a1, up(a1)], fill=LINEA, width=3)
    d.line([b0, up(b0)], fill=osc(E["cara"], 0.65), width=2)  # arista interior de la esquina


def sombra(lienzo, o, i, j, a, b, ancho_px):
    """Sombra en el piso bajo personajes y mascotas: sin ella se ven flotando."""
    from PIL import ImageDraw
    xb, yb = punto(i + a, j + b, o)
    xl, _ = punto(i, j + b, o)
    xr, _ = punto(i + a, j, o)
    cx = (xl + xr) / 2
    capa = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
    rx, ry = ancho_px * 0.5, TW * 0.08
    ImageDraw.Draw(capa).ellipse([cx - rx, yb - ry * 1.3, cx + rx, yb + ry * 0.7], fill=(20, 24, 36, 90))
    lienzo.alpha_composite(capa)


def render(nombre):
    e = ESCENAS[nombre]
    ni, nj = e["piso"]
    W = int((ni + nj) / 2 * TW + TW)
    H = int((ni + nj) / 4 * TW + 2.2 * TW)
    o = (nj / 2 * TW + TW / 2, 1.7 * TW)
    lienzo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    piso(lienzo, o, ni, nj, e.get("baldosa", "baldosa"))
    if e.get("paredes"):
        paredes(lienzo, o, ni, nj, alto=e.get("alto_pared", 0.9), estilo=e.get("pared", "oficina"))
    for p, i, j, a, b, op in sorted(e["objetos"], key=lambda t: t[1] + t[2] + t[3] + t[4]):
        if "alto" in op:
            im = pieza(p)
            sombra(lienzo, o, i, j, a, b, im.width * op["alto"] * TW / im.height)
        colocar(lienzo, o, p, i, j, a, b, **op)
    return lienzo.crop(lienzo.getbbox())


def casos():
    """Escribe assets/img/ilustraciones/caso-<k>.webp (1200x800, transparente) y su .png para og:image."""
    for k in ("summa", "glik", "medicpc", "inac"):
        im = render(k)
        s = min(1140 / im.width, 760 / im.height)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        lienzo = Image.new("RGBA", (1200, 800), (0, 0, 0, 0))
        lienzo.alpha_composite(im, ((1200 - im.width) // 2, (800 - im.height) // 2))
        base = os.path.join(ILU, "caso-" + k)
        lienzo.save(base + ".webp", "WEBP", quality=90, method=6)
        lienzo.save(base + ".png", optimize=True)
        log.append("caso-%s: escena %s" % (k, im.size))


def main():
    if sys.argv[1] == "casos":
        casos()
        io.open(os.path.join(ROOT, "tools", "escena-kit.log"), "w", encoding="utf-8").write("\n".join(log) + "\n")
        return
    nombre, salida = sys.argv[1], sys.argv[2]
    im = render(nombre)
    im.save(salida)
    log.append("%s -> %s %s" % (nombre, salida, im.size))
    io.open(os.path.join(ROOT, "tools", "escena-kit.log"), "w", encoding="utf-8").write("\n".join(log) + "\n")


if __name__ == "__main__":
    main()
