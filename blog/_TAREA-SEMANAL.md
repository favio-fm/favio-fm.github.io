# Tarea semanal del blog

Estas son las instrucciones que sigue la tarea programada cada semana. Corre en la computadora de
Favio (no en la nube), porque las imágenes se generan con su Codex CLI. Favio aprueba cada
artículo: **nada se publica sin que él haga merge del pull request.**

## Qué hace la tarea

1. Lee `blog/_datos.md` (los únicos hechos que se pueden usar) y `blog/_temas.md`.
2. Toma el **primer tema sin marcar** de `_temas.md`. Si no queda ninguno, no escribe nada y
   abre un issue pidiendo temas nuevos.
3. Escribe tres archivos en `blog/_fuentes/` con un nombre corto común (`<nombre>`):
   - `<nombre>.es.md`: el artículo en español.
   - `<nombre>.en.md`: la misma pieza en inglés. No es una traducción palabra por palabra: debe
     sonar natural en inglés, con los mismos hechos.
   - `<nombre>.linkedin.md`: el post para LinkedIn en los dos idiomas, con el enlace para el
     primer comentario (mismo formato que `un-solo-backend.linkedin.md`).
4. Encabezado de cada artículo (igual que `un-solo-backend.es.md`): `titulo`, `descripcion`
   (máx. ~160 caracteres), `fecha` (el próximo lunes, AAAA-MM-DD), `slug` (minúsculas, guiones,
   sin acentos), `par` (el slug del otro idioma), `caso`, `estado: publicado`.
5. Genera la ilustración siguiendo `blog/_estilo-imagenes.md` (Codex CLI, con las dos imágenes de
   referencia adjuntas) y guárdala en `blog/img/<nombre>.png`. Agrega `imagen:` e `imagen_alt:` al
   encabezado de los dos artículos. Mírala antes de seguir: si Favio no se parece a su lámina, si hay
   texto de más o si la escena no cuenta la idea del artículo, se genera de nuevo (máximo 3 intentos;
   si ninguno sirve, se dice en el pull request).
6. Marca el tema con `[x]` en `_temas.md`.
7. Corre `python tools/build-blog.py` y confirma en `tools/build-blog.log` que termina en `OK` y
   que no hay avisos de `PENDIENTE`.
8. Abre un pull request contra `main` titulado `Blog: <título en español>`. En la descripción
   va: el resumen del artículo, los datos usados (con la línea de `_datos.md` de donde salen),
   cualquier `[PENDIENTE: ...]` que haya quedado, y el post de LinkedIn completo para copiarlo.

Hacer merge del pull request publica el artículo en faviofm.com (GitHub Pages).

## Reglas de escritura

- Español de Venezuela con **tuteo, nunca voseo**, sin modismos de España. Primera persona,
  la voz de Favio. Llano y concreto.
- **Solo hechos de `_datos.md`.** Si falta un dato, va `[PENDIENTE: qué falta]` y se dice en el
  pull request. No se inventan cifras, fechas, clientes, citas ni anécdotas.
- Lo que está marcado "por confirmar" en `_datos.md` no se usa.
- Largo: 500 a 800 palabras. Estructura: contexto → problema → decisión → resultado → lo que
  me llevo. Títulos de sección (`##`) que digan algo, no "Introducción".
- Sin patrones de texto hecho por IA: nada de «no es X, es Y», remates sueltos («Así de
  simple.»), rayas (—) en incisos, palabras de folleto (*potenciar, clave, robusto,
  ecosistema*), tríos forzados ni preguntas genéricas al final.
- Post de LinkedIn: 120 a 200 palabras, abre con el resultado concreto, prosa (sin flechas ni
  emojis de viñeta), 3 a 5 hashtags al final, enlace en el primer comentario.
- El blog es para reclutadores y líderes de producto: que se entienda qué decidió Favio, por
  qué y qué cambió gracias a eso.
