---
name: edicion-video-gastronomico
description: Editar los reels gastronómicos / de escapadas de la usuaria (carpeta de Drive con V1, V2, … V19…): textos de palabras clave chicos y fijos con emojis de iPhone, amarillo pastel y efectos de sonido sutiles. Usar siempre que pida "editemos el video VXX" o un video gastronómico.
---

# Edición de videos gastronómicos (estilo aprobado en V19 v2)

Material: carpeta de Drive `1Q47Db_OoZW0VisNqzKwxx7pgSDkXgKSr` (V1…V19, "Referencia", "Referencia para off", "BRIEF OFF").
Referencia de estilo: reel de Instagram `https://www.instagram.com/reel/DggPsl0pnR_/`.
Los videos ya vienen cortados y con la voz en off: **no se recorta ni se reordena nada**. Solo se agregan textos y sonidos.

## Reglas de estilo (lo que la usuaria aprobó; no desviarse)

**Textos**
- Solo en los **momentos importantes** de la voz en off: unos 10-12 textos en un video de ~45 s. Tiene que haber tramos sin texto.
- **Chicos**: Poppins Black de 38 a 46 px sobre un cuadro de 1080×1920. La línea principal mide ~420-500 px de ancho. Nunca más grande que eso.
- Dos líneas: la primera en **blanco** y la segunda en **amarillo pastel `#FFE58F`** (nunca amarillo fuerte). La segunda puede ir más chica (34 px) si es una aclaración larga.
- Contorno oscuro de 3 px y sombra dura hacia abajo (+2, +5) en `#1C1A2E`. Mayúsculas y tracking un poco cerrado.
- **Sin movimiento**: aparece y desaparece de corte. Nada de pop, rebote, escala ni flotación.
- **Emojis de iPhone (Apple) solo en ~4-5 textos**, chicos (58 px), centrados arriba del texto. Pueden ir uno o dos juntos (🥩🔥).
- **Posición según el clip** (`y` = centro del bloque, de 0 a 1). Donde aparece la persona, el texto va en el cielo o el fondo (y ≈ 0.16-0.25) y **nunca tapa la cara**. En las tomas de comida va donde moleste menos (0.30-0.50). No ponerlo por encima de 0.12 ni por debajo de 0.80 (ahí está la interfaz de IG).
- Textos cortos que resuman la voz en off ("BUFFET LIBRE", "SON ILIMITADOS", "HAY ESTACIONAMIENTO"). Corregir los nombres propios mirando carteles del video (ej.: "RODIZIO").

**Sonidos**
- **Pocos y suaves**: unos 8 en 45 s, en volumen 0.12-0.20, por debajo de la voz.
- **PROHIBIDO el clic/tic en cada texto**: a la usuaria no le gustó. Tampoco va un sonido en cada texto ni en cada emoji.
- Base: `blip` / `blip2` (tonales, tipo marimba) en la apertura y en 2-3 textos clave.
- Temáticos cuando acompañan: `sizzle` (parrilla/asado), `splash` (pileta), `ding` (algo sorprendente: "ilimitado", "libre"), `whoosh` (uno o dos cambios de tema), `send` (cierre "mandáselo a…").
- La música de fondo no se agrega salvo que la usuaria la pida (todavía no se decidió).

## Flujo de trabajo

1. Bajar el video de Drive: `curl -sL -o VXX.mov "https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t"` (el ID sale de `search_files` con `parentId = '1Q47Db_OoZW0VisNqzKwxx7pgSDkXgKSr'`).
2. Preparar la carpeta de trabajo en el scratchpad: `scripts/setup.sh <dir> <códigos de emoji>`. Los códigos son los nombres de archivo de emoji-data, ej. `1f969 1f525 1f36e 2600-fe0f 1f4a6 1f4f2`.
3. Transcribir con timestamps por palabra (faster-whisper `medium`, idioma `es`). Pasar el audio como array de numpy, porque la versión de PyAV rompe si recibe la ruta del archivo.
4. Armar una hoja de cuadros a 1 fps para ver dónde aparecen personas y caras.
5. Escribir `plan.json` siguiendo `ejemplo_V19.json` (`"w"` = blanco, `"y"` = amarillo pastel; `ini`/`fin` en segundos alineados con las palabras dichas).
6. Previsualizar: `python3 -I scripts/render.py plan.json x.mp4 --stills 1.0 7.5 …` (genera `still_<t>.jpg`).
7. Renderizar: `python3 -I scripts/render.py plan.json VXX_editado.mp4` (desde la carpeta de trabajo).
8. **Verificar las caras**: sacar cuadros a 3 fps de los tramos con persona y asegurarse de que ningún texto toque la cabeza. Si toca, mover `y`.
9. Entregar con SendUserFile. El conector de Drive no sube archivos de más de ~7 MB: avisarle que lo suba a mano.
