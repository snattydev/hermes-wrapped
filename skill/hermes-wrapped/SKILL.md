---
name: hermes-wrapped
version: 1.3.0
author: Santi, Shinon
license: MIT
tags: [hermes, recap, wrapped, deck, render, video]
description: "Use for Wrapped/recap asks: deck + MP4 from live state."
---

# Hermes Wrapped (recap deck deliverable)

Build a yearly Wrapped-style recap of Hermes Agent usage: a vertical 1080x1920
card deck (PNG per card), a beat-cut MP4, a scroll viewer and social exports,
with every number read from the agent's SQLite state. Same ground-truth
discipline as any live-state deliverable, but slide-shaped instead of
map-shaped.

The repository ships a complete worked example under `example/`: the author's
2026 edition (`data.json`, `build.py` with its card copy, `cards/`, `out/`,
`ig/`, `img/`, `hermes-wrapped-2026.mp4`, bilingual READMEs). Treat it as the
reference implementation — and copy the folder (`cp -r example my-wrapped`) to
start your own.

## When to Use

- The user asks for a Wrapped / Recap / year-in-review of Hermes (Spotify
  Wrapped, YouTube Music Recap style).
- A previous Wrapped exists and the user wants it updated or extended.
- Someone hands you this repository and asks you to build their own Wrapped:
  read "Using this repository" below first.

## Using this repository (agent quickstart)

1. **Read the state first.** Default DB is `~/.hermes/state.db` (override:
   `HERMES_STATE_DB=/path/state.db`). Inspect it read-only:
   `sqlite3 "file:$HOME/.hermes/state.db?mode=ro" ".tables"` and `.schema
   sessions` / `.schema messages` / `.schema session_model_usage`. Column names
   drift between Hermes versions; adapt queries if yours differ.
2. **Start an edition and snapshot it**: `cp -r example my-wrapped` (or work in
   `example/` to reproduce the shipped deck), then `python3 snapshot.py
   my-wrapped` writes `my-wrapped/data.json` (see `references/data-sources.md`
   for the reads and the outside-the-DB items).
3. **Adapt the copy.** `build.py` inside the edition contains the author's 2026
   copy and a few hand-collected constants (`SUBAGENTS`, `CRONS`, `REPOS`,
   `SKILLS_DISK`, `SKILLS_CREATED`, the top-skills ranking, the era list, the
   quoted messages, the chip examples). Replace them with the user's own
   facts/quotes from the DB; drop any card you cannot source. Do not present
   the example's personal text as if it were the user's. The shipped copy has a
   guard: if `data.json` is not the 2026 snapshot, `build.py` exits with an
   explanation instead of mixing someone else's numbers with the example copy.
   Delete the guard once the copy is the user's own.
4. **Artwork** (`img/`, 8 backgrounds in the example) is optional: generate
   your own or remove the `bg=(...)` arguments.
5. **Run the pipeline in order** (see below) from the repo root — every script
   takes the edition directory as its first argument and lives at the repo root
   (`skill/hermes-wrapped/scripts/render.sh` is a bundled copy of `render.sh`) —
   then verify. Env overrides: `CHROME=/path/to/chrome`, `FFMPEG`/`FFPROBE`,
   `WRAPPED_MUSIC=/path/track.mp3`, `WRAPPED_FONT_INTER`/`WRAPPED_FONT_MONO`,
   `HERMES_STATE_DB`. `build_video.py <edition> --no-music` builds a silent cut
   without needing a track.
6. **Deliver** into a dedicated folder (e.g.
   `~/Documents/hermes-wrapped-<year>/`) and state absolute paths in chat; the
   user opens files themselves.

## Always-on rules

- **One source, zero literals.** Every figure lives in `data.json`, generated
  by one read-only sqlite query; `build.py` templates cards from it. Never
  type a number directly into card copy: the same figure is often quoted
  twice (a list AND a footer), and a hand-typed copy drifts from the
  generated one. If a number has no source query, drop it or go read it.
- **Prose claims are data too.** Hand-written factual claims in card copy —
  superlatives ("el más corto"), counts of keystrokes or characters,
  per-word chip frequencies, category headings — must be re-checked with a
  read-only DB query immediately before the final render. Copy is authored
  ahead of the last data pass and silently drifts (a card shipped claiming
  "tres teclas" for a two-character message, and an "el más corto" that a
  one-character message disproved). Verify the claim, not just the numbers
  around it.
- **Facts outside the DB are named constants.** Crons, local repos, skills on
  disk, delegate counts, rankings — keep each as a single constant at the top
  of `build.py` with a comment saying where it came from, and state in the
  README which figures are constants vs regenerated.
- **No unsourced counts.** If a count has no snapshot source (old chip
  frequencies, per-word totals), show the item without the number.
- When a figure is a subset of one quoted on another card, qualify it in
  the card copy (e.g. "SESIONES HIJAS de N"): a bare subset reads as a
  contradiction in every later review pass, human and vision alike.
- Every deliverable is regenerated together: a text patch to `build.py`
  without re-render + re-encode ships stale PNGs/video. Any change =
  `build.py -> render -> viewer -> exports -> encode` in that order, then
  verify.
- Read-only access only: open the DB with the `?mode=ro` URI. A recap reads
  history; it never mutates state.
- Card copy: write in the user's language and register, humorous,
  self-aware, honest with the numbers (including unflattering ones). No
  emojis unless the user uses them or asks. A signature/credit line goes in
  the footer.
- Artwork: if the environment can generate images (e.g. `tool_search` ->
  `image_generate` or a Grok Imagine tool), ask for several candidates per
  concept, inspect each with `vision_analyze` before using, and put a dark
  veil (rgba black ~0.5) behind the text — the art is background, the numbers
  are the product. Expect some generations to be unusable; batch attempts
  instead of retrying one at a time.

## Pipeline (build order)

An edition directory `<ed>` holds `data.json`, `build.py` and (optionally)
`img/`; every output lands next to them. From the repo root:

```bash
python3 snapshot.py <ed>            # DB -> <ed>/data.json
python3 <ed>/build.py               # -> <ed>/cards/NN-*.html
./render.sh <ed>                    # -> <ed>/out/*.png
python3 make_viewer.py <ed>         # -> <ed>/cards/index.html + contact sheet
python3 export_instagram.py <ed>    # -> <ed>/ig/*.png
WRAPPED_MUSIC=track.mp3 python3 build_video.py <ed>   # or --no-music
```

1. **Collect** (`references/data-sources.md`): batch ALL reads first, never
   interleave reads with writing. `snapshot.py` writes `data.json`.
2. **Build**: the edition's `build.py` writes one HTML file per card to
   `cards/NN-slug.html` at 1080x1920, shared CSS, numbers as `{tokens}` from
   `data.json`. Keep one script generating all cards, not per-card files.
3. **Render**: `./render.sh <ed>` loops headless Chrome over
   `cards/[0-9]*.html` (not `*.html` — the viewer index would render into
   `out/` and contaminate the video list and the contact sheet).
4. **Viewer**: `make_viewer.py <ed>` builds `cards/index.html` (scroll-snap)
   and a PIL contact sheet `out/00-contact-sheet.png`. Its slide list must
   exclude `00-*` files, or re-running it puts the contact sheet inside itself.
5. **Exports**: `export_instagram.py <ed>` re-renders the same cards at 4:5.
6. **Encode**: `build_video.py <ed>` (see Video), `ffprobe` the result to
   confirm duration and frame count. The MP4 is named after the year in
   `data.json` (`hermes-wrapped-<year>.mp4`).
7. **Verify**: `vision_analyze` the contact sheet with a concrete question
   (consistency, defects). Do not ship on one card alone.

## Video

- Static stills, **hard cuts on the beat**: no `zoompan`, no `xfade`
  transitions (both were tried and rejected in review — zoom looks cheap on
  dark UI cards, the transition set looks worse than nothing).
- What makes hard cuts land is the exact frame length: snap every card to an
  integer frame count (`HOLD_F = round(N_BEATS * beat * FPS)`) and let the
  cut fall on the beat.
- One `-loop 1 -t HOLD -i card.png` input per card, then a filter chain per
  card: `scale=1080:1920:flags=lanczos,setsar=1,fps=30,
  trim=end_frame={HOLD_F},setpts=N/FRAME_RATE/TB,format=yuv420p`, concatenated
  with `concat=n=N:v=1:a=0`. Assert `total_frames == N * HOLD_F`.
- **`-t` on a looped still overshoots by one frame per card.** `-loop 1 -t 2.7`
  at 30 fps yields 82 frames, not 81. Across 19 cards that is 19 extra frames
  (~0.63 s) and the last cut drifts almost a full beat off the music. That is
  why the explicit `trim=end_frame=` is there.
- Verify by decoding the whole video to tiny grayscale frames in one pass
  (`-vf scale=54:96,format=gray -f rawvideo -`), diffing consecutive frames,
  and requiring every segment to equal `HOLD_F`. Pick cuts with an adaptive
  threshold (`median + 3*std`); a fixed threshold around 15 misses cuts whose
  neighbouring cards look alike and invents a 410-frame segment.
- Never probe frames with `-ss` before `-i`: it seeks to the nearest keyframe
  and returns the wrong frame, which fakes both motion and missing cuts. Put
  `-ss` after `-i`, or select with `-vf select=eq(n\,N)`.
- Compare decoded pixels, not file hashes: bytes differ from compression noise
  alone. Require `abs(a-b).mean() < 0.5` on an 8-bit luma array.
- If the system ffmpeg is missing, Hermes bundles one under
  `~/.hermes/tools/`; `build_video.py` falls back to it.

## Audio track (user supplies music)

- Pick the window yourself from the user's file: measure loudness per
  ~5 s segment (`volumedetect` or `astats`) and start after the intro.
  Track heads often open 10+ dB quieter than the body; starting at 0 s
  makes half the video feel nearly silent even though the file plays.
- Sync card cuts to the tempo, not a fixed 2.6 s grid: detect BPM by
  autocorrelation of the onset envelope over ~40 s (pure python is enough; no
  numpy or librosa), then set per-card duration = N beats. Cuts off the pulse
  read as amateur no matter how good the cards are.
- Loudness is a two-pass job: run `loudnorm=I=-14:TP=-1.5` once and feed
  its `measured_*` values back into a second pass. A single loudnorm
  pass under-measures a short video and lands several dB below target.
  Verify with the `ebur128` filter on the OUTPUT: I must read ~-14 LUFS,
  never trust the encode command as proof of loudness.
- Mux explicitly: when adding `-i track.mp3` to a video input, pass
  `-map 0:v:0 -map 1:a:0`. Default stream selection can pick the video
  stream twice and drop the audio entirely. After muxing, `ffprobe
  -show_entries stream=codec_name` must list BOTH h264 and aac; a
  duration check alone passes on a silent file.

## Card layout: avoiding clutter and dead space

- One `pill` label at the top, then one big number, then one `lead`
  paragraph. Do NOT stack pill + kicker + date + number: four labels in the
  top third is the clutter pattern reviewers flag. Fold the date into the
  sentence ("mensajes el 21 de septiembre").
- Check for dead vertical space numerically before shipping: scan the luma
  array for ink rows (ink above a threshold), collect contiguous runs, and
  report the gap before each run plus the final bottom margin. Run detection
  gives exact pixel gaps between content blocks; an 80px-band histogram only
  says "somewhere here is empty", not where or how wide. Run it on BOTH the
  9:16 and 4:5 renders: they use different layouts and a clean 9:16 can hide
  a hole (or an extra 50+ px of margin) in the 4:5.
- A flex `spacer` inside a card is the usual culprit for a mid-card hole:
  it stretches to push one block to the bottom and leaves a dead zone behind
  the block above it, and relocating the spacer just moves the hole to a new
  seam. Do not hand-tune per-card heights: add a `spread` mode to the card
  wrapper (`justify-content:space-between`, `.spacer { flex:0 0 0 }`,
  children `flex:0 0 auto`) and turn it on per card. One class fixed 17 of 19
  cards, taking the deck from 570-950px holes to a 266px average.
- The real clutter signature is not "too many elements": it is content packed
  into the top 40-50% with a dead bottom and the footer floating alone. Vision
  QA calls that "minimal and clean" while a human calls it cluttered, so
  measure instead of asking.
- One deliberate exception: keep a gap on the closing card if it separates two
  sections (learnings vs "how it started"). There the air is structure, not a
  hole.
- Fill the hole with data, not decoration: a ranked bar list or two secondary
  figures on a hairline rule. Widening type to absorb space just looks wrong.
- "Esta zona se ve mal" can mean the code's indentation or the card's
  geometry: measure the render's ink rows first (left x of each run, gaps).
  If every element shares the same left edge, the complaint is not
  alignment — fix the vertical rhythm or the source formatting accordingly,
  and keep per-card extra CSS indented to the same level as the sibling
  HTML so both stay scannable.

## Instagram / social exports

- Export 4:5 (1080x1350) by re-rendering the card HTML with an injected
  stylesheet that shrinks the frame and scales type. Never crop the 9:16
  render: it cuts the footer and the last row.
- Verify every export with an ink-at-the-border check (bottom 60 px, top 40
  px). Any ink there means content is clipped.
- Ship a `captions.md` next to the PNGs with a full carousel order, a short
  carousel order, story guidance (leave ~250 px free at the bottom for
  stickers) and a reel caption. That file is the deliverable the human
  actually pastes.

## Pitfalls

- Verify flagged figures against `data.json`, not against the vision
  transcript: the vision model misreads digits and words in dense cards
  (counts, slugs, names), so an OCR-seen "465" may be a correct 485 on disk.
  The vision pass finds layout problems; the data file is the truth for
  values.
- Timestamps in the DB are snowflake milliseconds in some tables; convert to
  local time for hour-of-day and date aggregates, and state the timezone in
  the card.
- Two counting paths give different `tool_calls`: `role='tool'` rows vs
  `tool_calls` inside assistant messages. Pick one and use it for every card;
  a deck with 19.495 on one slide and 31.086 on another gets caught in review.
- `actual_cost_usd` / `estimated_cost_usd` are `0.0` across the table on free
  tiers, so "USD 0,00" is a finding worth a card, not a broken query.
- A music file with an embedded cover stream (common on MP3 from download
  sites) kills AAC encode with `Qavg: nan` unless the filter chain starts with
  `-vn`.
- The scripts are stdlib + Pillow only: do not reach for numpy, librosa or
  playwright. Chrome headless + PIL is the working path, and onset
  autocorrelation over 8 kHz mono PCM in pure python is fast enough for tempo.
- Chrome headless screenshots are static: `--virtual-time-budget=4000` is
  enough for CSS-only cards; any JS-driven card needs a real browser loop.
- The state DB is not immutable: after a snapshot, maintenance can prune or
  re-timestamp rows (months shift, totals drop). A published deck's truth is
  its frozen `data.json`; never re-derive a published card from the live DB
  later.
- Subset wordings need the same care as numbers: "una sola palabra" over
  chips like `2` or `.ñ` is a contradiction a reader catches; qualify it
  ("…o casi") or fix the label.

## Publishing a deck

- Never publish the music cut: recap tracks are usually commercial. Ship a
  silent MP4 (`ffmpeg -i full.mp4 -c:v copy -an -movflags +faststart out.mp4`)
  and keep `build_video.py --no-music` working; the full cut stays local.
- Generated HTML must reference assets relatively (`../img/...`), not
  `file:///home/...`: absolute paths committed to a repo break on every other
  machine.
- State honestly in the README which figures are hand-collected constants in
  `build.py` vs regenerated from `data.json`. Keep the README pair bilingual
  if the project supports it (README.md EN + README_ES.md is the upstream
  convention).
- If a fix lands after publishing, regenerate BOTH copies in one pass: patch
  `build.py` in the repo, run the full pipeline plus `build_video.py
  --no-music`, commit and push; then sync the deliverable folder
  (`rsync -a --delete --exclude .git repo/ <deliverable>/`) and re-run
  `WRAPPED_MUSIC=<track> python3 build_video.py` there for the full cut.
  Fixing only one copy ships a stale video to whichever end got missed.
