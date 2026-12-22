# AGENTS.md — hermes-wrapped

Operating manual for coding agents. Humans start at [`README.md`](README.md) (EN) or
[`README_ES.md`](README_ES.md) (ES).

- **Stack**: Python 3, Bash, HTML/CSS.
- **Language**: English for code, identifiers, comments, commits and repo docs. The card copy in
  `build.py` is rioplatense Spanish on purpose — do not translate it unless asked.
- **Branches**: work on `feat/<slug>` or `fix/<slug>` and merge into `main` when done.
- **Commits**: Conventional Commits (`type(scope): summary`, 72 chars max), staged by explicit path.
- **Pipeline order**: any card change is `build.py → ./render.sh → make_viewer.py →
  export_instagram.py → build_video.py`, then verify. Never hand-edit generated PNGs, `cards/*.html`
  or the MP4: the next build overwrites them.
- **Data rule**: figures come from `data.json`; never hand-type a number into card copy. Facts that
  are not in the DB stay as named constants at the top of `build.py` — update them with a comment
  saying where they came from.
- **Read-only DB**: `snapshot.py` opens `~/.hermes/state.db` with `?mode=ro`. Keep it that way.
- **Secrets / local state**: none live here. Do not commit databases, music tracks or `.env`.
- **Done gate**: the README quickstart still runs; 19 PNGs in `out/` and 19 in `ig/`;
  `cards/index.html` has 19 slides; `ffprobe` on the MP4 lists video (h264) and no audio.
