# Hermes Wrapped

[English](README.md) | Español

Un recap estilo Spotify Wrapped de un año usando [Hermes Agent](https://github.com/NousResearch/hermes-agent):
tarjetas verticales, un video cortado al beat, un visor con scroll y exports para Instagram,
con cada número leído de la base SQLite del agente.

El repo es el tooling más **un ejemplo completo ya armado** en [`example/`](example/): la edición
2026 real del autor (19 tarjetas, datos, copy, video y exports). Copialo para arrancar la tuya.

![Hoja de contacto de las 19 tarjetas](example/out/00-contact-sheet.png)

> Proyecto personal de aprendizaje. El deck de `example/` es un snapshot real de la base de
> Hermes del autor (16 may → 5 dic 2026), publicado tal cual.
> Los nombres de *Sword Art Online* en las tarjetas (Asuna, Silica, Lisbeth, Leafa, Eugeo,
> Shino/Shinon) son referencias fan a los perfiles de agente; sin afiliación con los dueños
> del copyright.

## El ejemplo 2026

| Métrica | Valor |
|---|---|
| Sesiones | 600 · 12.545 llamadas API · 29 modelos |
| Mensajes | 52.910 — 2.591 del humano, 19.202 assistant, 31.086 tool calls |
| Tokens | 762,0M leídos (43,0M entrada + 719,0M cache) · 7,0M salida · 3,1M reasoning |
| Ritmo | 124 días activos de 204 · 65 sesiones de más de una hora · 608,6 h de conversación |
| Reloj | 29% de los mensajes entre las 00 y las 06; hora pico 00, después 15 |
| Día pico | 21 sep 2026 — 4.307 mensajes, 2.791 tool calls |
| Sesión más larga | 1.423 mensajes · respuesta más larga de 229k caracteres |
| Costumbre | 100 × "che", 190 × "por favor", 159 × "no sé", 77 mensajes de una palabra |
| Flota | 88 subagentes · 100 sesiones hijas · 14 crons · 35 repos locales · 424 skills en disco |
| Costo | USD 0,00 según la DB (`actual_cost_usd` es 0.0 en los free tiers) |

Más: [`example/ig/captions.md`](example/ig/captions.md) tiene el copy listo para pegar (ES + EN).

## Qué hay en el repo

Tooling — cada script recibe el **directorio de edición** como primer argumento (default: `example`):

| Ruta | Qué es |
|---|---|
| `snapshot.py [edicion]` | `~/.hermes/state.db` → `<edicion>/data.json` (solo lectura) |
| `render.sh [edicion]` | Chrome headless: `<edicion>/cards/*.html` → `<edicion>/out/*.png` |
| `make_viewer.py [edicion]` | Visor `<edicion>/cards/index.html` + hoja de contacto |
| `export_instagram.py [edicion]` | Re-renderiza las tarjetas en 4:5 (`ig/*.png`) inyectando CSS, nunca recortando |
| `build_video.py [edicion] [--no-music]` | PNGs + música opcional → MP4 (tempo, holds exactos en frames, loudnorm en dos pasadas) |
| `skill/hermes-wrapped/` | La skill: reglas, trampas y un quickstart "Using this repository" |
| `example/` | La edición 2026 del autor, ya armada (ver abajo) |

`example/` — la edición 2026:

| Ruta | Qué es |
|---|---|
| `example/build.py` | `data.json` → `cards/NN-*.html`; acá viven todo el copy y las constantes relevadas a mano |
| `example/data.json` | El snapshot del que sale cada número de las tarjetas |
| `example/hermes-wrapped-2026.mp4` | 51,3 s, 1080×1920, 30 fps, 19 tarjetas con cortes secos. **Mudo** (ver notas) |
| `example/out/0X-*.png` | Las 19 tarjetas en 1080×1920 — stories y reels |
| `example/out/00-contact-sheet.png` | Las 19 tarjetas en una sola hoja |
| `example/ig/0X-*.png` | Las mismas 19 recompuestas en 1080×1350 — carrusel de feed |
| `example/ig/captions.md` | Orden del carrusel, captions (ES + EN), copy de stories y reel |
| `example/cards/index.html` | Visor con scroll-snap para los PNG (abrilo en el navegador) |
| `example/cards/NN-*.html` | Plantillas de tarjeta generadas por `example/build.py` |
| `example/img/` | 8 fondos generados con Grok Imagine, usados con velo oscuro |

## Pipeline

```bash
# 0. arrancar tu propia edición desde el ejemplo
cp -r example mi-wrapped

# 1. leer la DB (URI read-only) -> mi-wrapped/data.json
python3 snapshot.py mi-wrapped

# 2. templatear las tarjetas (¡primero reescribí el copy en mi-wrapped/build.py!)
python3 mi-wrapped/build.py

# 3. renderizar los PNG 1080x1920 con Chrome headless
./render.sh mi-wrapped

# 4. visor + hoja de contacto
python3 make_viewer.py mi-wrapped

# 5. exports 4:5 para Instagram
python3 export_instagram.py mi-wrapped

# 6. video: con tu propio track, o mudo
WRAPPED_MUSIC=~/Music/track.mp3 python3 build_video.py mi-wrapped
python3 build_video.py mi-wrapped --no-music
```

Cualquier cambio = `build.py → ./render.sh → make_viewer.py → export_instagram.py → build_video.py`
en ese orden, todo con el mismo directorio de edición. Un parche de texto sin re-render entrega
imágenes viejas.

### Requisitos

- Python 3.10+ con Pillow (para `make_viewer.py` y `export_instagram.py`)
- Una base de Hermes Agent en `~/.hermes/state.db` (override: `HERMES_STATE_DB=/ruta/state.db`)
- Chrome o Chromium headless (se detecta solo; override: `CHROME=/ruta/a/chrome`)
- `ffmpeg` y `ffprobe` en el PATH para el video (override: `FFMPEG`, `FFPROBE`)
- Fuentes: se usan Inter y JetBrains Mono si están
  (`WRAPPED_FONT_INTER`, `WRAPPED_FONT_MONO`); si faltan, el CSS cae al stack del sistema
- Un track para el corte con música (`WRAPPED_MUSIC=/ruta/track.mp3`); `--no-music` no necesita nada

`snapshot.py` lee las tablas `sessions`, `messages` y `session_model_usage`. Las queries están
escritas contra el schema de Hermes Agent; mirá el tuyo con `.schema` antes de confiar en ellas.

Una edición es simplemente una carpeta con `data.json`, `build.py` y (opcionalmente) `img/`; cada
salida (`cards/`, `out/`, `ig/`, el MP4) se genera al lado.

## Cómo se mantienen honestos los números

- `data.json` es la única fuente de cada número que se templatiza en una tarjeta, así un valor
  citado dos veces (un gráfico y un footer) no puede contradecirse.
- Un puñado de datos que no viven en la DB — crons, repos locales, skills en disco, la cuenta de
  `delegate_task`, el ranking de top skills — más las citas textuales y las descripciones de cada
  era son constantes en el `build.py` de la edición, relevadas a mano al momento del snapshot.
  Todo el resto se regenera desde la DB.
- `example/build.py` tiene un guard: si `data.json` no es el snapshot 2026, sale con una
  explicación. Así una corrida nueva de `snapshot.py` no puede mezclar en silencio el copy y las
  citas del ejemplo con los números de otro. Copiá la edición, reescribí el copy y borrá el guard.
- El copy del ejemplo está en rioplatense a propósito. Los strings viven en `build.py`; cambialos
  ahí para otro idioma y volvé a correr el pipeline.

## La skill

[`skill/hermes-wrapped/SKILL.md`](skill/hermes-wrapped/SKILL.md) es la parte reutilizable:
el orden del pipeline, las reglas del video (holds exactos en frames, cortes al tempo, `-vn`
antes del AAC, loudnorm en dos pasadas, mapeo explícito de streams), las lecciones de layout
(medir corridas de tinta para detectar huecos, modo `spread` en vez de parches por tarjeta),
la regla del export 4:5 (recomponer, no recortar) y las trampas (dos caminos de conteo para
tool calls, timestamps snowflake, drift de OCR en visión).
[`references/data-sources.md`](skill/hermes-wrapped/references/data-sources.md) lista las
lecturas de la DB sobre las que se apoya. La skill arranca con un quickstart "Using this
repository": le pasás el repo a cualquier agente, le señalás ese archivo y arma tu propia edición.

## Notas

- **Música.** El corte para redes usó "Ignite" de Eir Aoi. El MP4 de `example/` va mudo: el track
  tiene copyright (Sony Music Labels, 2014) y no se redistribuye acá. `build_video.py` detecta
  el tempo del track que le pases y corta las tarjetas a su beat.
- **Arte.** 8 fondos generados con Grok Imagine (`example/img/`), usados con velo oscuro para que
  los números sigan siendo el producto.
- **Datos.** Las tarjetas 2026 citan mensajes reales de la base de Hermes del autor. Nada se
  editó para que quedara mejor.
- ¿Trabajás con agentes de código? Leen [`AGENTS.md`](AGENTS.md).

## Licencia

MIT — ver [LICENSE](LICENSE).
