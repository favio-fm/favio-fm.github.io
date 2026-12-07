# -*- coding: utf-8 -*-
"""
Deriva marca/tokens.css y marca/tokens.json desde assets/css/styles.css.

FUENTE UNICA: el CSS del sitio. Este script NO inventa valores, los extrae.
Al cambiar un color se edita el CSS del sitio y se corre esto. Nunca al reves.

    python marca/build-tokens.py
"""
import re, json, io, os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC  = os.path.join(RAIZ, 'assets', 'css', 'styles.css')
OUT  = os.path.join(RAIZ, 'marca')

css = io.open(SRC, encoding='utf-8').read()


def bloque(patron):
    m = re.search(patron + r'\s*\{(.*?)\n\}', css, re.S | re.M)
    if not m:
        raise SystemExit('no se encontro el bloque: ' + patron)
    out = {}
    for linea in m.group(1).splitlines():
        mm = re.match(r'\s*(--[a-z0-9-]+)\s*:\s*([^;]+);', linea)
        if mm:
            out[mm.group(1)] = mm.group(2).strip()
    return out


claro  = bloque(r'^:root')
oscuro = bloque(r'^\.dark, :root\[data-theme="dark"\]')


# ---------- contraste WCAG ----------
def srgb(h):
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lum(rgb):
    f = lambda c: c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    r, g, b = map(f, rgb)
    return .2126 * r + .7152 * g + .0722 * b


def ratio(fg, bg):
    a, b = lum(srgb(fg)), lum(srgb(bg))
    hi, lo = max(a, b), min(a, b)
    return (hi + .05) / (lo + .05)


def nivel(r):
    return 'AAA' if r >= 7 else ('AA' if r >= 4.5 else ('AA-large' if r >= 3 else 'falla'))


pares = [
    ('--text',       claro['--text'],       '--bg',     claro['--bg'],     'cuerpo sobre blanco'),
    ('--text',       claro['--text'],       '--bg-alt', claro['--bg-alt'], 'cuerpo sobre crema'),
    ('--soft',       claro['--soft'],       '--bg',     claro['--bg'],     'texto secundario'),
    ('--dim',        claro['--dim'],        '--bg',     claro['--bg'],     'texto terciario'),
    ('--accent-ink', claro['--accent-ink'], '--bg',     claro['--bg'],     'ocre de TEXTO sobre blanco'),
    ('--accent-ink', claro['--accent-ink'], '--bg-alt', claro['--bg-alt'], 'ocre de TEXTO sobre crema'),
    ('--accent',     claro['--accent'],     '--bg',     claro['--bg'],     'ocre DECORATIVO sobre blanco'),
    ('--accent',     claro['--accent'],     '--bg-alt', claro['--bg-alt'], 'ocre DECORATIVO sobre crema'),
    ('--text',       oscuro['--text'],      '--bg',     oscuro['--bg'],    'cuerpo sobre oscuro'),
    ('--accent-ink', oscuro['--accent-ink'], '--bg',    oscuro['--bg'],    'ocre de texto sobre oscuro'),
    ('--soft',       oscuro['--soft'],      '--bg',     oscuro['--bg'],    'secundario sobre oscuro'),
    ('--dim',        oscuro['--dim'],       '--bg',     oscuro['--bg'],    'terciario sobre oscuro'),
]

contraste = []
print('CONTRASTE MEDIDO')
for tk, fg, bk, bg, nota in pares:
    r = ratio(fg, bg)
    contraste.append({'texto': tk, 'valor_texto': fg, 'fondo': bk, 'valor_fondo': bg,
                      'ratio': round(r, 3), 'nivel': nivel(r), 'nota': nota})
    print('  %-13s %s sobre %-9s %6.3f:1  %-9s (%s)' % (tk, fg, bg, r, nivel(r), nota))

# ---------- salida ----------
cab = ("/* ============================================================\n"
       "   favio·fm — tokens de marca\n"
       "   GENERADO desde assets/css/styles.css por marca/build-tokens.py\n"
       "   No editar a mano: editar el CSS del sitio y regenerar.\n"
       "   ============================================================ */\n\n")

with io.open(os.path.join(OUT, 'tokens.css'), 'w', encoding='utf-8', newline='\n') as f:
    f.write(cab + ':root {\n')
    for k, v in claro.items():
        f.write('  %s: %s;\n' % (k, v))
    f.write('}\n\n.dark, :root[data-theme="dark"] {\n')
    for k, v in oscuro.items():
        f.write('  %s: %s;\n' % (k, v))
    f.write('}\n')

with io.open(os.path.join(OUT, 'tokens.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump({'fuente': 'assets/css/styles.css', 'claro': claro, 'oscuro': oscuro,
               'contraste': contraste}, f, ensure_ascii=False, indent=2)

print('\ntokens.css (%d claros / %d oscuros) y tokens.json regenerados'
      % (len(claro), len(oscuro)))
