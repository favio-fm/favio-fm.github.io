"""
Recorta el kit de piezas isométricas (fondo magenta) a PNG transparentes, listos para armar escenas.

    python tools/kit-recortar.py "<carpeta con .jpg/.png en magenta>" [más carpetas...]

Escribe assets/img/kit/<pieza>.png (recortada a su contenido) y tools/kit-recortar.log.
Por qué magenta: no aparece en las piezas, así que el borde sale limpio en fondo claro y oscuro
(el crema de las escenas grandes dejaba halos blancos).
"""
import io, os, sys, glob
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "img", "kit")
MAXW = 900  # ancho máximo guardado; las escenas se arman a menor escala
log = []


def recortar(path):
    im = llave(Image.open(path))
    bbox = im.getbbox()
    if not bbox:
        return None
    im = im.crop(bbox)
    if im.width > MAXW:
        im = im.resize((MAXW, round(im.height * MAXW / im.width)), Image.LANCZOS)
    return im


def llave(img):
    """Quita el fondo magenta y devuelve la imagen RGBA del mismo tamaño (sin recortar)."""
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # cuánto "magenta" tiene cada píxel: rojo y azul altos, verde bajo
    m = np.minimum(r, b) - g
    bg = np.median(m[:8, :8])
    lo = 70.0  # por debajo: color propio de la pieza
    hi = bg - 28  # ruido del JPEG: lo que está cerca del magenta es fondo
    alpha = np.clip((hi - m) / (hi - lo), 0, 1)
    alpha[m < lo] = 1.0
    # quitar el tinte magenta de los bordes semitransparentes
    key = np.array([255, 0, 255], np.float32)
    k = (1 - alpha)[..., None]
    rgb = np.where(alpha[..., None] > 0.02, (a - k * key) / np.maximum(alpha[..., None], 0.02), 0)
    rgb = np.clip(rgb, 0, 255)
    alpha[alpha < 0.06] = 0
    al = Image.fromarray((alpha * 255).astype(np.uint8))
    al = al.filter(ImageFilter.MinFilter(3))  # 1 px menos de borde: sin aura
    im = Image.fromarray(np.dstack([rgb.astype(np.uint8), np.asarray(al)]), "RGBA")
    # motas sueltas del JPEG: solo cuenta lo que sobrevive a una apertura de 7 px
    nucleo = al.point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(15))
    im.putalpha(Image.fromarray(np.minimum(np.asarray(al), np.asarray(nucleo))))
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    for carpeta in sys.argv[1:]:
        for f in sorted(glob.glob(os.path.join(carpeta, "*.jpg")) + glob.glob(os.path.join(carpeta, "*.png"))):
            name = os.path.splitext(os.path.basename(f))[0]
            im = recortar(f)
            if im is None:
                log.append("VACIA: " + name)
                continue
            im.save(os.path.join(OUT, name + ".png"), optimize=True)
            log.append("%s %dx%d" % (name, im.width, im.height))
    log.append("OK")
    io.open(os.path.join(ROOT, "tools", "kit-recortar.log"), "w", encoding="utf-8").write("\n".join(log) + "\n")


if __name__ == "__main__":
    main()
