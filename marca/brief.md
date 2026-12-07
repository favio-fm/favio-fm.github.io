# Brief de marca — favio·fm

> Anexo A del manual de marca. Pensado para **copiarse entero** como contexto
> de una IA o como arranque de brief para un diseñador.
> Fuente de valores: `marca/tokens.css`. Manual completo: `marca/manual.html`.

MARCA: favio·fm — Favio Fernández, Product Manager.
Una persona, no una agencia.

## POSICIÓN

Product Manager que diseña el producto que gestiona, y lo lleva a producción.
10+ años (origen 2016). Los años NO se escriben a mano: se derivan del año de origen.

## CONCEPTO

Tres nodos que convergen: Producto · Diseño · Ingeniería.
El símbolo es un "condensador de flujos", heredado de MedicPC (empresa que él
fundó y cuya marca diseñó). Su origen literal es un condensador electrolítico.

## DESCRIPTOR

    // define, diseña y entrega producto

Mono, minúscula, siempre con el `//` delante. Nunca forma parte del lockup.

## COLOR — el ocre tiene DOS versiones, no intercambiables

    #c48e47  --accent      DECORATIVO: barras, nodos, líneas, fills.
                           NUNCA texto (2,87:1 sobre blanco).
    #986524  --accent-ink  TEXTO sobre claro (4,97:1 en blanco).
                           Sobre crema da 4,45 → solo a 18px o más.
    #f4e8d4  --accent-tint relleno suave, hover
    #f0d8a8  --accent-hi   pulso de energía (solo momento oscuro)

    #222222  --text        #4a4a4a --soft       #726d63 --dim (gris CÁLIDO)
    #ffffff  --bg          #f6f2ea --bg-alt     #e8e1d3 --line

OSCURO: bg `#1f1f22` · text `#f5f4f1` · accent `#d8b06a` (aquí decorativo y
texto convergen en un solo valor). El tema oscuro es **la mitad de la marca**,
no un modo opcional: todo lo que se produzca debe funcionar en los dos.

El ocre es **acento, no superficie**. Si al entornar los ojos la pieza se lee
"dorada", sobra ocre.

## TIPOGRAFÍA

    Space Grotesk 500-700 — titulares y lockup.
                            Tracking NEGATIVO: -.045em lockup, -.02em títulos.
    Inter 400-600         — cuerpo. Interlínea 1.65, ~65 caracteres de ancho.
    JetBrains Mono        — kickers, chips, etiquetas, métricas, pie.
                            MAYÚSCULA, tracking .08-.14em.

Sin escala fija en píxeles: el sistema es fluido (`clamp()`). Se fijan roles
y relaciones, no tamaños.

## LOGO

Contorno puro, sin relleno. Anillo + 3 nodos + trazas que convergen en un hub.
Proporción nodo:anillo **1:7,44** (invariante).
Área de respeto: **un diámetro de nodo** por lado (13,4% del ø del anillo).
Mínimos: lockup 17px de cuerpo tipográfico · isotipo 16px.
Por debajo de 24px, trazo reforzado (7,64% del ø en vez de 7,10%).

Lockup: `favio` en `--text` + `fm` en `--accent-ink`, TODO MINÚSCULA,
sin espacio ni punto. Isotipo a 1,29× el cuerpo; separación 0,32× su altura.

**NO:** rellenar el anillo · rotar · deformar · añadir sombra o marco ·
escala de grises · mayúsculas · separar favio/fm · sustituir la tipografía ·
recolorear nodos por separado · usar `--accent` para texto.

## ELEMENTOS DEL SISTEMA

- **Barrita** 54×4px, radio 2, ocre. Encabeza cada sección. Se dibuja de
  izquierda a derecha en 0,7s.
- **Chips píldora** radio 999, mono, borde `--line-2`, texto `--accent-ink`.
- **Viñetas**: flecha `→` en `--accent-ink`, nunca puntos.
- **Filo ocre**: borde izquierdo de 3px + 18px de sangrado, para destacados.
- **Cápsula mono**: rótulo sobre fondo oscuro para etiquetar imágenes
  (`#eccf92` sobre `rgba(20,15,8,.62)`, radio 6, con blur).
- Radios: 12 / 18 / 999. Sombra única, difusa y cálida.

No hay set de iconos, y no se fabrica uno: estos cinco elementos hacen ese trabajo.

## IMAGEN

- **Retrato**: recorte PNG transparente. SIN marco, sombra, borde ni radio.
  Se desvanece solo hacia abajo: `mask-image: linear-gradient(to bottom,
  #000 72%, transparent 99%)`. Oficiales: `favio-hero-light.png` y `-dark.png`.
- **Foto documental**: `saturate(.85) contrast(1.02)`. NUNCA escala de grises.
  Velo ocre en multiply: `linear-gradient(160deg, rgba(196,142,71,.30),
  rgba(20,15,8,.34))`. Se fotografía obra real, nunca banco de imágenes.
- **Capturas de producto**: SIN velo. El velo es lenguaje editorial y
  falsearía el producto. Si llevan datos de ejemplo, se rotulan con la cápsula.

## MOTION

`cubic-bezier(.22,.61,.36,1)`. Estados 0,2s · transformaciones 0,5s ·
revelados 0,7s. **Nada rebota**: sin bounce, sin elastic, sin sobreimpulso.
La barrita se dibuja; no aparece de golpe. Respetar `prefers-reduced-motion`.

## VOZ

Primera persona, con reparto deliberado: **"yo" para la responsabilidad**
("Fundé", "Diseñé", "Bajé el costo ~40%"), **"nosotros" para el resultado**
("lo llevamos a producción").

Figura dominante — afirmación corta + dos puntos + concreción:

    "No me quedo en el plan: lo construimos."
    "Multi-tenant: una instancia por sede, misma base."

Verbos de acción, no sustantivos de currículum: *fundé, dirigí, diseñé, bajé,
coordiné*. Nunca "responsable de" ni "participación en".

Jargón técnico SIEMPRE glosado en la misma frase:

    "Un BFF (backend-for-frontend) como capa única."

Desarma la objeción antes de que el lector la formule:

    "Dicen que tengo experiencia en muchas áreas. La verdad es más simple:
     llevo 10 años haciendo lo mismo en dominios distintos."

Cifras honestas con `~` y rangos. Nunca redondear al alza.

**PROHIBIDO:** superlativos y autoelogio · adjetivos vacíos ("soluciones
innovadoras") · jargón corporativo (sinergia, disruptivo, proactivo) · signos
de exclamación · emojis · promesas de futuro ("transformaré tu...") ·
eufemismos para tapar lo que no se puede mostrar (se dice "Confidencial ·
datos de ejemplo").

El techo emocional de la marca es la gratitud, no el mérito: el único adjetivo
emocional de todo el sitio es *"Tuve la dicha de crear la marca"*.

## PUNTUACIÓN — constitutiva, no decorativa

    ·   interpunto, separador de nivel en kickers y etiquetas
    —   raya, inciso en títulos
    « » comillas angulares, también en inglés
    →   transformación (5 roles → 1 producto) y viñeta
    ↗   enlace externo
    //  prefijo del descriptor y de los pre-títulos

Todo el copy vive en `assets/js/i18n.js` en **UTF-8 sin BOM**. Al corregir
textos, el error típico es "simplificar" las rayas a guiones y los interpuntos
a puntos: eso no arregla, degrada.

## HECHOS CANÓNICOS

| Hecho | Forma canónica | Regla |
|---|---|---|
| Años de experiencia | 10+ · "Diez años" | Origen 2016. Se deriva, no se escribe. |
| Permanencia en MedicPC | "7 años al frente" | **No tocar.** Es un hecho distinto y correcto. |
| Nombre | Favio Fernández | Con tilde. El lockup `faviofm` va aparte, en minúscula. |
| Rol | Product Manager | En inglés, sin traducir, también en copy español. |

## BILINGÜE

Español canónico; el inglés se **reconstruye**, no se traduce literal.
*entregar / llevar a producción* → **ship** · *Norte* → **North star** ·
*defino el alcance* → **I own the scope**.
Cifras, nombres propios y comillas angulares se mantienen literales en ambos.
