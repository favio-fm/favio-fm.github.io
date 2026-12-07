"""
Pasa las escenas sin piso (banner/sin-piso/*.png, fondo magenta, hechas con Codex) a PNG/WEBP transparentes
en assets/img/ilustraciones/, centradas en el mismo lienzo que tenían, para no tocar el HTML.

    python tools/sin-piso.py
Log: tools/sin-piso.log
"""
import importlib.util, io, os, glob
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("kr", os.path.join(ROOT, "tools", "kit-recortar.py"))
kr = importlib.util.module_from_spec(spec); spec.loader.exec_module(kr)
DST = os.path.join(ROOT, "assets", "img", "ilustraciones")
log = []
for f in sorted(glob.glob(os.path.join(ROOT, "banner", "sin-piso", "*.png"))):
    n = os.path.splitext(os.path.basename(f))[0]
    W, H = Image.open(os.path.join(DST, n + ".png")).size  # el lienzo de antes
    im = kr.llave(Image.open(f)); im = im.crop(im.getbbox())
    k = min(W * 0.94 / im.width, H * 0.94 / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(im, ((W - im.width) // 2, (H - im.height) // 2), im)
    out.save(os.path.join(DST, n + ".png"), optimize=True)
    out.save(os.path.join(DST, n + ".webp"), "WEBP", quality=88, method=6)
    log.append("%s %dx%d" % (n, W, H))
log.append("OK")
io.open(os.path.join(ROOT, "tools", "sin-piso.log"), "w", encoding="utf-8").write("\n".join(log) + "\n")
