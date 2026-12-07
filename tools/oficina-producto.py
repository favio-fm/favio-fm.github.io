"""
Arma el juego de la portada (sección «La oficina») con la oficina de producto ilustrada de Oficina Virtual.

    python tools/oficina-producto.py

Arma la sala con las piezas del kit (assets/img/kit) sobre la rejilla isométrica de tools/escena-kit.py, igual que
el banner y los casos. Los personajes salen de las láminas de Oficina Virtual (y Favio, de banner/favio-hoja.png).
Escribe:
  assets/img/oficina/fondo.webp            piso, paredes y lo que cuelga de ellas
  assets/img/oficina/tapa-<n>.webp         cada mueble, aparte, para que tape a quien camine detrás
  assets/img/oficina/pj-<agente>.webp      las 8 poses de cada personaje en una tira
  index.html                               el contenido de #officeStage (entre oficina:inicio y oficina:fin)
  tools/oficina-producto.log

Por qué con piezas y no con la imagen de Oficina Virtual: sobre la rejilla todo queda alineado a las baldosas, cada
mueble es su propia capa (tapa limpio a quien pasa detrás) y las baldosas libres salen de las huellas, sin calibrar.
La rejilla va en un JSON dentro de la página para que el juego camine por las baldosas libres.
"""
import importlib.util, io, json, os, re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ILU = r"C:/Workspace/Oficina Virtual/oficina-visual/public/ilustrado"
OUT = os.path.join(ROOT, "assets", "img", "oficina")
def _modulo(nombre, archivo):
    sp = importlib.util.spec_from_file_location(nombre, os.path.join(ROOT, "tools", archivo))
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
kr = _modulo("kr", "kit-recortar.py")
ek = _modulo("ek", "escena-kit.py")
TW = ek.TW
FAVIO = os.path.join(ROOT, "banner", "favio-hoja.png")
CLAUDE = os.path.join(ROOT, "banner", "claude-hoja.png")      # mascota de Claude (fan art), 8 poses como las láminas
SENTADO = os.path.join(ROOT, "banner", "favio-sentado.png")   # Favio sentado: espaldas azul, roja, negra; de frente negra  # Favio de traje azul (Codex); si no está, la lámina vieja

SW, SH = 1200, 680
log = []
# orden de las 8 celdas de cada lámina (4 x 2), como en Oficina Virtual
CELDAS = ["tec-0", "tec-1", "quieto", "esp-quieto", "cam-f-0", "cam-f-1", "cam-e-0", "cam-e-1"]
NOMBRES = {  # etiqueta que se ve al pasar el mouse
    "pm": ("PM", "PM"), "designer": ("Diseño", "Design"), "tech-lead": ("Tech lead", "Tech lead"),
    "researcher": ("Investigación", "Research"), "analyst": ("Datos", "Data"), "critico": ("Crítica", "Critic"),
    "tutor": ("Tutoría", "Mentor"), "secretaria": ("Recepción", "Front desk"), "archivista": ("Archivo", "Archive"),
}
RET = 2  # las tiras se guardan al doble de su tamaño en pantalla


def lamina(nombre, espejo):
    """Corta la lámina en 8 poses del mismo tamaño, con los pies en la misma línea."""
    ruta = {"favio": FAVIO, "claude": CLAUDE}.get(nombre)
    if not ruta or not os.path.exists(ruta):
        ruta = os.path.join(ILU, nombre + ".jpg")
    im = Image.open(ruta).convert("RGB")
    W, H = im.size
    cw, ch = W / 4, H / 2
    m = int(min(cw, ch) * 0.03)  # lejos de las líneas negras de la cuadrícula
    celdas = []
    for k in range(8):
        x0, y0 = int((k % 4) * cw) + m, int((k // 4) * ch) + m
        c = kr.llave(im.crop((x0, y0, int(x0 + cw - 2 * m), int(y0 + ch - 2 * m))))
        if k < len(espejo) and espejo[k]:
            c = c.transpose(Image.FLIP_LEFT_RIGHT)
        celdas.append(c)
    cajas = [c.getbbox() for c in celdas]
    union = (min(b[0] for b in cajas), min(b[1] for b in cajas), max(b[2] for b in cajas), max(b[3] for b in cajas))
    q = cajas[2]  # de pie: da la altura de la figura y el centro
    return [c.crop(union) for c in celdas], q[3] - q[1], ((q[0] + q[2]) / 2 - union[0])


# ---------------------------------------------------------------- la sala
NI, NJ = 12, 9  # i baja a la derecha, j baja a la izquierda; paredes en i = 0 y j = 0
# lo que cuelga de la pared o va en el piso: queda en el fondo, nadie camina detrás
FONDO = [("cuadro", 0.0, 3.0, 0.08, 1.0, {"ancho": 0.6, "dy": -0.42}),
         ("cartelera", 8.7, 0.0, 1.0, 0.08, {"ancho": 0.55, "dy": -0.45, "esp": True}),
         ("pantalla", 9.6, 0.0, 1.4, 0.08, {"ancho": 0.8, "dy": -0.4, "esp": True})]
ALFOMBRA = [(i, j) for i in range(8, 12) for j in range(0, 4)]


def puesto(pieza, i, j, silla="silla-azul-espalda"):
    """Escritorio contra la pared izquierda (largo en j). En el dibujo la pantalla, el teclado y el hueco de las
    piernas dan hacia +i: la silla va ahí, frente al PC (primera baldosa en j); la persona, en la segunda."""
    return [(pieza, i, j, 1.0, 2.0, {}), (silla, i + 1.2, j + 0.25, 0.55, 0.55, {"ancho": 0.45, "esp": True})]


# muebles: (pieza, i, j, a, b, opciones). Cada uno es una capa.
# Dos columnas de escritorios (i = 0 y 3) en tres filas (j = 1, 4, 7), con pasillos en j = 3 y 6 y en i = 2 y 5-7.
# La pared de atrás (j = 0) lleva la pizarra, el estante, el café y el archivo. A la derecha, la sala de reuniones
# (i 8-11, j 0-3) tras el vidrio, con la puerta en i = 9; abajo, la recepción.
MUEBLES = (
    [("mata", 0.05, 0.05, 0.6, 0.6, {"ancho": 0.5}),
     ("pizarra", 1.0, 0.05, 1.3, 0.45, {"ancho": 0.95, "esp": True}),
     ("estante", 3.05, 0.05, 1.5, 0.6, {"ancho": 0.95, "esp": True}),
     ("cafetera", 5.1, 0.05, 0.6, 0.6, {"ancho": 0.5, "esp": True}),
     ("archivero", 6.1, 0.05, 0.6, 0.55, {"ancho": 0.5}),
     ("archivero", 6.75, 0.05, 0.6, 0.55, {"ancho": 0.5}),
     ("dispensador", 0.05, 3.15, 0.55, 0.55, {"ancho": 0.42, "esp": True}),
     ("papelera", 0.15, 6.3, 0.35, 0.35, {"ancho": 0.28})]
    + puesto("escritorio-madera", 0, 1) + puesto("escritorio-gris", 3, 1, "silla-roja-espalda")
    + puesto("escritorio-gris", 0, 4) + puesto("escritorio-gris", 3, 4, "silla-negra-espalda")
    + puesto("escritorio-gris", 0, 7) + puesto("escritorio-gris", 3, 7)
    + [  # sala de reuniones: vidrio en el borde i = 8 y en el borde j = 4 (puerta entre i 9 y 10)
       ("@vidrio", 7.92, 0.0, 0.16, 4.0, {}),
       ("@vidrio", 8.0, 3.92, 1.0, 0.16, {}),
       ("@vidrio", 10.0, 3.92, 2.0, 0.16, {}),
       ("mesa-reuniones", 9.2, 0.6, 1.3, 2.0, {}),
       ("silla-negra", 8.55, 0.8, 0.5, 0.5, {"ancho": 0.42, "esp": True}),
       ("silla-negra", 8.55, 1.8, 0.5, 0.5, {"ancho": 0.42, "esp": True}),
       ("silla-negra-espalda", 10.65, 0.8, 0.5, 0.5, {"ancho": 0.42, "esp": True}),
       ("silla-negra-espalda", 10.65, 1.8, 0.5, 0.5, {"ancho": 0.42, "esp": True}),
       ("mata", 11.3, 0.05, 0.6, 0.6, {"ancho": 0.5}),
       # recepción
       ("recepcion", 9.3, 6.3, 1.8, 1.3, {}),
       ("mata", 11.3, 8.3, 0.6, 0.6, {"ancho": 0.5})])
# bordes que no se cruzan caminando (el vidrio): pares de baldosas vecinas
MUROS = [((7, j), (8, j)) for j in range(4)] + [((i, 3), (i, 4)) for i in (8, 10, 11)]
# cada agente: (dónde se para, qué mira)
PUESTOS = {
    "pm": ((1.5, 2.5), (0.6, 2.2)), "designer": ((4.5, 2.5), (3.6, 2.2)),
    "tech-lead": ((1.5, 5.5), (0.6, 5.2)), "researcher": ((4.5, 5.5), (3.6, 5.2)),
    "analyst": ((1.5, 8.5), (0.6, 8.2)), "archivista": ((6.5, 1.5), (6.7, 0.3)),
    "tutor": ((2.5, 1.5), (1.7, 0.3)), "critico": ((10.5, 3.5), (9.9, 2.4)),
    "secretaria": ((8.5, 7.5), (9.6, 7.0)),
}
INICIO = (7.5, 5.5)


def lienzo_vacio():
    W = int((NI + NJ) / 2 * TW + TW)
    H = int((NI + NJ) / 4 * TW + 2.4 * TW)
    return Image.new("RGBA", (W, H), (0, 0, 0, 0)), (NJ / 2 * TW + TW / 2, 1.9 * TW)


def vidrio(lz, o, i, j, a, b, alto=0.78):
    """Tabique de vidrio dibujado: el del kit traía el tinte del fondo magenta.
    Corre por el lado largo de la huella, en la mitad del lado corto."""
    from PIL import ImageDraw
    capa = Image.new("RGBA", lz.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    if a >= b:  # a lo largo de i
        p0, p1 = ek.punto(i, j + b / 2, o), ek.punto(i + a, j + b / 2, o)
    else:       # a lo largo de j
        p0, p1 = ek.punto(i + a / 2, j, o), ek.punto(i + a / 2, j + b, o)
    H = alto * TW
    up = lambda q: (q[0], q[1] - H)
    d.polygon([p0, p1, up(p1), up(p0)], fill=(196, 226, 242, 105))
    # reflejo diagonal
    n = max(a, b)
    for t in (0.18, 0.26):
        q0 = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t - H * 0.15)
        q1 = (p0[0] + (p1[0] - p0[0]) * (t + 0.12), p0[1] + (p1[1] - p0[1]) * (t + 0.12) - H * 0.85)
        d.line([q0, q1], fill=(255, 255, 255, 120), width=5)
    marco = (150, 158, 168, 255)
    d.line([up(p0), up(p1)], fill=marco, width=6)
    d.line([p0, p1], fill=marco, width=6)
    k = max(1, round(n))
    for s in range(k + 1):
        q = (p0[0] + (p1[0] - p0[0]) * s / k, p0[1] + (p1[1] - p0[1]) * s / k)
        d.line([q, up(q)], fill=marco, width=5)
    lz.alpha_composite(capa)


def libres():
    """Baldosas donde se puede caminar: ninguna huella toca su parte central."""
    out = []
    for i in range(NI):
        for j in range(NJ):
            ok = True
            for _, mi, mj, a, b, _ in MUEBLES:
                if mi < i + 0.82 and mi + a > i + 0.18 and mj < j + 0.82 and mj + b > j + 0.18:
                    ok = False; break
            if ok:
                out.append("%d,%d" % (i, j))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):  # capas de la versión anterior
        if f.startswith("tapa-") or f.startswith("sentado-"):
            os.remove(os.path.join(OUT, f))
    fondo, o = lienzo_vacio()
    ek.piso(fondo, o, NI, NJ, "baldosa")
    for i, j in ALFOMBRA:
        ek.colocar(fondo, o, "alfombra", i, j, 1, 1, ancho=1.0)
    ek.paredes(fondo, o, NI, NJ, estilo="oficina")
    for p, i, j, a, b, op in FONDO:
        ek.colocar(fondo, o, p, i, j, a, b, **op)
    capas = []
    for p, i, j, a, b, op in MUEBLES:
        lz, _ = lienzo_vacio()
        if p == "@vidrio":
            vidrio(lz, o, i, j, a, b)
        else:
            ek.colocar(lz, o, p, i, j, a, b, **op)
        capas.append((lz, (i, j, a, b)))

    # recorte común y escala para que todo quepa en el escenario
    caja = list(fondo.getbbox())
    for lz, _ in capas:
        bb = lz.getbbox()
        caja = [min(caja[0], bb[0]), min(caja[1], bb[1]), max(caja[2], bb[2]), max(caja[3], bb[3])]
    s = min((SW - 10) / (caja[2] - caja[0]), (SH - 6) / (caja[3] - caja[1]))
    offx, offy = (SW - (caja[2] - caja[0]) * s) / 2, (SH - (caja[3] - caja[1]) * s) / 2
    X = lambda x: (x - caja[0]) * s + offx
    Y = lambda y: (y - caja[1]) * s + offy
    P = lambda i, j: (round(X(ek.punto(i, j, o)[0]), 1), round(Y(ek.punto(i, j, o)[1]), 1))

    def guardar(im, nombre):
        bb = im.getbbox(); c = im.crop(bb)
        w, h = max(1, round(c.width * s)), max(1, round(c.height * s))
        c.resize((w, h), Image.LANCZOS).save(os.path.join(OUT, nombre + ".webp"), "WEBP", quality=88, method=6)
        return round(X(bb[0])), round(Y(bb[1])), w, h

    fx, fy, fw, fh = guardar(fondo, "fondo")
    html = ['<img class="office__fondo" src="assets/img/oficina/fondo.webp" width="%d" height="%d" style="left:%dpx;top:%dpx" alt="" draggable="false" />' % (fw, fh, fx, fy)]
    tapas = []
    for n, (lz, (i, j, a, b)) in enumerate(capas):
        x, y, w, h = guardar(lz, "tapa-%d" % n)
        base = [P(i, j + b), P(i + a, j + b), P(i + a, j)]  # donde la huella toca el piso, de izquierda a derecha
        z = round(base[1][1])
        tapas.append([z, base])
        html.append('<img class="office__tapa" src="assets/img/oficina/tapa-%d.webp" width="%d" height="%d" style="left:%dpx;top:%dpx;z-index:%d" alt="" aria-hidden="true" draggable="false" />' % (n, w, h, x, y, z))

    # la línea de apoyo no basta para piezas chicas junto a una larga (la silla quedaba bajo el escritorio):
    # si una huella está entera delante de otra (mayor i o mayor j, solapando en el otro eje), va encima
    hu = [h for _, h in capas]
    def delante(A, B):
        (ai, aj, aa, ab), (bi, bj, ba, bb) = A, B
        si = ai < bi + ba and bi < ai + aa
        sj = aj < bj + bb and bj < aj + ab
        return (ai >= bi + ba - 1e-6 and sj) or (aj >= bj + bb - 1e-6 and si)
    for _ in range(len(tapas)):
        cambio = False
        for x in range(len(tapas)):
            for y in range(len(tapas)):
                if x != y and delante(hu[x], hu[y]) and tapas[x][0] <= tapas[y][0]:
                    tapas[x][0] = tapas[y][0] + 1; cambio = True
        if not cambio:
            break
    html = [h if not h.startswith('<img class="office__tapa"') else re.sub(r"z-index:\d+", "z-index:%d" % tapas[int(re.search(r"tapa-(\d+)", h).group(1))][0], h) for h in html]

    # personajes a la altura de una persona sobre esta rejilla
    tws = TW * s
    alto = 1.0 * tws
    laminas = json.load(io.open(os.path.join(ILU, "mapa.json"), encoding="utf-8"))["personajes"]["laminas"]
    pjs = {}
    for c in list(NOMBRES) + ["favio", "claude"]:
        cel, fig, cx = lamina(c, laminas.get(c, {}).get("espejo", []))
        k = (0.45 if c == "claude" else 1.0) * alto / fig
        fw, fh = round(cel[0].width * k), round(cel[0].height * k)
        tira = Image.new("RGBA", (fw * RET * 8, fh * RET), (0, 0, 0, 0))
        for i, im in enumerate(cel):
            tira.paste(im.resize((fw * RET, fh * RET), Image.LANCZOS), (i * fw * RET, 0))
        tira.save(os.path.join(OUT, "pj-%s.webp" % c), "WEBP", quality=88, method=6)
        pjs[c] = {"fw": fw, "fh": fh, "ax": round(cx * k, 1)}
        log.append("pj %s %dx%d" % (c, fw, fh))

    # sillas donde Favio se puede sentar: centro, hacia dónde mira quien se sienta y su capa
    # Favio sentado: el dibujo trae su propia silla; se escala para que las ruedas coincidan con las de la
    # silla del mueble y en el juego reemplaza a esa capa mientras está sentado
    def base(im):  # centro y ancho de las ruedas: la franja de abajo de la figura
        al = im.split()[3]; bb = al.getbbox(); h = bb[3] - bb[1]
        fr = al.crop((bb[0], bb[3] - max(2, round(h * 0.12)), bb[2], bb[3])).getbbox()
        return bb, bb[0] + fr[0], bb[0] + fr[2]
    sentados = []
    if os.path.exists(SENTADO):
        hoja = Image.open(SENTADO).convert("RGB"); cw4 = hoja.width / 4
        for k in range(4):
            c = kr.llave(hoja.crop((round(k * cw4), 0, round((k + 1) * cw4), hoja.height)))
            sentados.append(c.crop(c.getbbox()))
    TIPO = {"silla-azul-espalda": 0, "silla-roja-espalda": 1, "silla-negra-espalda": 2, "silla-negra": 3}
    def sentar(n, pz):
        lz = capas[n][0]
        bb, x0, x1 = base(lz)
        im = sentados[TIPO[pz]]
        _, s0, s1 = base(im)
        k = (x1 - x0) * s / (s1 - s0)  # px del escenario por px del dibujo
        w, h = round(im.width * k), round(im.height * k)
        nombre = "sentado-%d" % n
        im.resize((w * RET, h * RET), Image.LANCZOS).save(os.path.join(OUT, nombre + ".webp"), "WEBP", quality=88, method=6)
        cx = X((x0 + x1) / 2)  # centro de las ruedas de la silla
        left = cx - ((s0 + s1) / 2) * k
        top = Y(bb[3]) - h
        return {"img": nombre, "box": [round(left, 1), round(top, 1), w, h]}

    sillas = []
    for n, (pz, i, j, a, b, _) in enumerate(MUEBLES):
        if pz.startswith("silla"):
            si = {"pt": P(i + a / 2, j + b / 2), "cas": [int(i + a / 2), int(j + b / 2)],
                  "espalda": "espalda" in pz, "z": tapas[n][0], "n": n}
            if sentados:
                si.update(sentar(n, pz))
            sillas.append(si)

    agentes = {}
    for c, (donde, mira) in PUESTOS.items():
        agentes[c] = {"pt": P(*donde), "mira": P(*mira), "nom": NOMBRES[c]}
    ox, oy = X(o[0]), Y(o[1])
    rej = {"h": [tws / 2, -tws / 2, ox, tws / 4, tws / 4, oy, 0, 0], "d": {}}  # la rejilla del kit es afín
    lib = libres()
    datos = {"S": 1, "OX": 0, "OY": 0, "rej": rej, "libres": lib, "muros": ["%d,%d|%d,%d" % (u[0], u[1], v[0], v[1]) for u, v in MUROS], "inicio": list(INICIO), "tapas": tapas, "sillas": sillas, "pj": pjs, "ag": agentes}

    bloque = ("<!-- oficina:inicio (GENERADO por tools/oficina-producto.py) -->\n"
              '          <div class="office__stage" id="officeStage">\n            '
              + "\n            ".join(html) +
              '\n            <script type="application/json" id="officeData">' + json.dumps(datos, ensure_ascii=False, separators=(",", ":")) + "</script>\n"
              "          </div>\n          <!-- oficina:fin -->")
    p = os.path.join(ROOT, "index.html")
    s_html = io.open(p, encoding="utf-8").read()
    s_html = re.sub(r"<!-- oficina:inicio.*?<!-- oficina:fin -->", lambda m: bloque, s_html, flags=re.S)
    io.open(p, "w", encoding="utf-8").write(s_html)
    log.append("escala %.3f, baldosa %.1f px, %d muebles, %d baldosas libres" % (s, tws, len(capas), len(lib)))
    log.append("OK")
    io.open(os.path.join(ROOT, "tools", "oficina-producto.log"), "w", encoding="utf-8").write("\n".join(log) + "\n")


if __name__ == "__main__":
    main()
