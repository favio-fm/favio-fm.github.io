# Estilo de las imágenes del blog

Todas las imágenes del blog (y de lo que se comparta en LinkedIn) van en el mismo estilo que la
oficina de producto: **pixel art isométrico, tipo juego de hotel**, con Favio como personaje.

## Referencias que se adjuntan siempre
- `blog/_referencias/oficina-referencia.webp` (estilo y ángulo)
- `blog/_referencias/favio-personaje.png` (Favio desde el 2026-12-06: igual a la foto del hero)
- Si la escena lleva mascotas: `blog/_referencias/mascota-claude.png` y `blog/_referencias/mascota-codex.png`

Las ilustraciones hechas antes del 2026-12-06 tienen a Favio con lentes oscuros y no se rehacen.
La carpeta `_referencias` empieza con guion bajo, así que GitHub Pages no la publica.

## Reglas
- Ángulo isométrico 2:1, contorno oscuro nítido, sombreado de 2 a 3 tonos, luz desde arriba a la izquierda.
- Fondo crema liso (#f6f2ea) y el ocre de la marca (#c48e47) como color de acento: lo importante
  de la escena (el sistema, la decisión) brilla en ocre.
- Favio aparece una vez, igual que en su lámina: pelo castaño oscuro ondulado hasta las orejas, barba
  corta, lentes de montura metálica fina con cristales TRANSPARENTES (nunca lentes oscuros), sonrisa,
  saco azul marino, camisa blanca, pantalón azul marino, reloj plateado.
- Mascotas (fan art, sin afiliación ni logos de Anthropic u OpenAI): la de Claude (bloque naranja
  #d77757) y la de Codex (robot redondeado azul violeta con cara de terminal). Aparecen en escenas de
  programación o de uso de IA, como compañeros de trabajo de Favio.
- La escena cuenta la idea del artículo con objetos reales del caso, no con metáforas genéricas.
- Texto: solo rótulos de 1 a 3 letras o siglas que sirvan en los dos idiomas (App, PWA, POS, BFF).
  Nada de frases.
- Formato apaisado (1536×1024). Lo importante va dentro de la franja central, con aire arriba y
  abajo, para que también funcione recortada a 1200×630 (tarjeta de LinkedIn).
- Se genera con Codex CLI (`codex exec`, herramienta `image_gen` con la cuenta de ChatGPT).

## Prompt base (en inglés, responde mejor)

```
Isometric pixel art illustration in exactly the same art style, camera angle and level of detail as the
attached office reference image (hotel-game pixel art: crisp dark outlines, 2-3 tone shading, light from
the top left, big heads about one third of the body). Plain flat cream background (#f6f2ea), no room walls,
the scene floats as an isometric diorama on a few floor tiles. Accent color: warm ochre (#c48e47) used only
for the most important element. Include ONE character who looks exactly like the attached character sheet:
medium-length wavy dark brown hair, neatly trimmed dark beard, thin metal glasses with CLEAR transparent
lenses (no sunglasses), friendly smile, navy suit jacket over a white open-collar shirt, navy trousers.
SCENE: [ESCENA]
Only these short labels may appear as text: [ROTULOS]. No other text, no titles, no watermarks.
Landscape 3:2, keep every important element inside the central horizontal band with generous empty cream
margin at the top and bottom.
```
