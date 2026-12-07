"""
Arma el banner de LinkedIn (1584x396) a partir de la escena pixel generada con Codex.

    python tools/banner-linkedin.py banner/pixel/escena-1.png

Escribe banner/pixel/linkedin-{es,en}-{claro,oscuro}.png y un log en tools/banner-linkedin.log.
El texto se pone aquí (nítido y editable), nunca dentro de la imagen generada.
Zona libre: LinkedIn tapa la esquina inferior izquierda con la foto de perfil, así que el texto
va arriba a la izquierda y la escena a la derecha.
"""
import io, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "banner", "pixel")
W, H = 1584, 396
SG = os.path.join(ROOT, "tools", "fonts", "SpaceGrotesk-VariableFont_wght.ttf")
MONO = r"C:\Windows\Fonts\consola.ttf"
log = []

TXT = {
    "es": ("Product Manager", "& Product Designer", "faviofm.com"),
    "en": ("Product Manager", "& Product Designer", "faviofm.com/en"),
}
TEMA = {
    "claro": {"bg": (246, 242, 234), "grid": (196, 142, 71, 46), "t1": (34, 34, 34), "t2": (74, 74, 74), "acc": (152, 101, 36)},
    "oscuro": {"bg": (31, 31, 34), "grid": (216, 176, 106, 34), "t1": (245, 244, 241), "t2": (207, 201, 189), "acc": (216, 176, 106)},
}


def font(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


def recorte(src):
    """Quita el fondo crema (relleno desde los bordes) y devuelve la escena RGBA recortada a su contenido."""
    im = Image.open(src)
    if im.mode == "RGBA" and im.getextrema()[3][0] == 0:
        # escena armada con escena-kit.py: ya viene transparente, no hay fondo que quitar
        log.append("escena transparente: " + os.path.basename(src))
        return im.crop(im.getbbox())
    im = im.convert("RGB")
    a = np.asarray(im).astype(int)
    h, w, _ = a.shape
    bg = np.median(np.array([a[2, 2], a[2, w - 3], a[h - 3, 2], a[h - 3, w - 3]]), axis=0)
    f = im.copy()
    MAG = (255, 0, 255)
    for x in range(0, w, 24):
        for y in (0, h - 1):
            if tuple(f.getpixel((x, y))) != MAG and np.abs(np.array(f.getpixel((x, y))) - bg).max() <= 22:
                ImageDraw.floodfill(f, (x, y), MAG, thresh=22)
    for y in range(0, h, 24):
        for x in (0, w - 1):
            if tuple(f.getpixel((x, y))) != MAG and np.abs(np.array(f.getpixel((x, y))) - bg).max() <= 22:
                ImageDraw.floodfill(f, (x, y), MAG, thresh=22)
    fa = np.asarray(f).astype(int)
    mask = (fa[:, :, 0] == 255) & (fa[:, :, 1] == 0) & (fa[:, :, 2] == 255)
    alpha = np.where(mask, 0, 255).astype(np.uint8)
    # se recorta 2 px del borde: el antialias crema deja un halo claro sobre el fondo oscuro
    from PIL import ImageFilter
    alpha = np.asarray(Image.fromarray(alpha).filter(ImageFilter.MinFilter(5)))
    rgba = Image.fromarray(np.dstack([a.astype(np.uint8), alpha]), "RGBA")
    bbox = rgba.getbbox()
    log.append("fondo %s, contenido %s" % (bg, bbox))
    return rgba.crop(bbox)


def grid(img, color):
    d = ImageDraw.Draw(img, "RGBA")
    cw, ch = 64, 32
    for y0 in range(-ch, H + ch, ch):
        for x0 in range(-cw, W + cw, cw):
            d.polygon([(x0, y0 + ch // 2), (x0 + cw // 2, y0), (x0 + cw, y0 + ch // 2), (x0 + cw // 2, y0 + ch)], outline=color)


def banner(escena, lang, tema):
    t = TEMA[tema]
    img = Image.new("RGB", (W, H), t["bg"])
    grid(img, t["grid"])
    # escena: alto máximo 330 px, pegada a la derecha
    s = min(350 / escena.height, 880 / escena.width)
    sc = escena.resize((round(escena.width * s), round(escena.height * s)), Image.LANCZOS)
    img = img.convert("RGBA")
    x = W - sc.width - 64
    y = (H - sc.height) // 2
    img.alpha_composite(sc, (x, y))
    img = img.convert("RGB")
    d = ImageDraw.Draw(img)
    l1, l2, l3 = TXT[lang]
    X = 64
    # medido en una captura real del perfil: la foto ocupa un círculo de centro (208, 356) y radio 160,
    # o sea que arranca en y = 196. Todo el texto termina antes de y = 175.
    d.text((X, 26), l1, font=font(SG, 52, 700), fill=t["acc"])
    d.text((X, 84), l2, font=font(SG, 44, 600), fill=t["t1"])
    d.text((X, 150), l3, font=font(MONO, 26), fill=t["t2"])
    dest = os.path.join(OUT, "linkedin-%s-%s.png" % (lang, tema))
    img.save(dest, "PNG", optimize=True)
    log.append("escrito: " + os.path.relpath(dest, ROOT) + "  escena en x=%d..%d" % (x, x + sc.width))


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, "escena-1.png")
    escena = recorte(src)
    for lang in ("es", "en"):
        for tema in ("claro", "oscuro"):
            banner(escena, lang, tema)
    log.append("OK")
    io.open(os.path.join(ROOT, "tools", "banner-linkedin.log"), "w", encoding="utf-8").write("\n".join(log) + "\n")


if __name__ == "__main__":
    main()
