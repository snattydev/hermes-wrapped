# AGENTS.md — hermes-wrapped

Operating manual for coding agents. Humans start at [`README.md`](README.md) (EN) or
[`README_ES.md`](README_ES.md) (ES).

- **Layout**: repo root = the pipeline (`snapshot.py`, `render.sh`, `make_viewer.py`,
  `export_instagram.py`, `build_video.py`), the skill under `skill/`, and one fully built worked
  example under `example/` (the author's 2026 edition). Each script takes the edition directory
  as its first argument (default `example`).
- **New work goes in a new edition folder** (`cp -r example my-wrapped`), not in `example/`,
  unless the task is fixing the example itself.
- **Stack**: Python 3, Bash, HTML/CSS.
- **Language**: English for code, identifiers, comments, commits and repo docs. The card copy in
  the edition's `build.py` is rioplatense Spanish on purpose — do not translate it unless asked.
- **Branches**: work on `feat/<slug>` or `fix/<slug>` and merge into `main` when done.
- **Commits**: Conventional Commits (`type(scope): summary`, 72 chars max), staged by explicit path.
- **Pipeline order**: any card change is `<edition>/build.py → ./render.sh <edition> →
  make_viewer.py <edition> → export_instagram.py <edition> → build_video.py <edition>`, then
  verify. Never hand-edit generated PNGs, `cards/*.html` or the MP4: the next build overwrites them.
- **Data rule**: figures come from `data.json`; never hand-type a number into card copy. Facts that
  are not in the DB stay as named constants at the top of `build.py` — update them with a comment
  saying where they came from. `example/build.py` has a guard that stops it when `data.json` is not
  the 2026 snapshot; do not remove it in `example/`.
- **Read-only DB**: `snapshot.py` opens `~/.hermes/state.db` with `?mode=ro`. Keep it that way.
- **Secrets / local state**: none live here. Do not commit databases, music tracks or `.env`.
- **Done gate**: the README quickstart still runs; 19 PNGs in `example/out/` and 19 in
  `example/ig/`; `example/cards/index.html` has 19 slides; `ffprobe` on
  `example/hermes-wrapped-2026.mp4` lists video (h264) and no audio.