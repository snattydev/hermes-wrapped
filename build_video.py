#!/usr/bin/env python3
"""Build the Hermes Wrapped video: hard cuts on the beat, optional music.

Usage: python3 build_video.py [edition_dir] [--no-music]
  --no-music : silent video (no track needed)
  WRAPPED_MUSIC=/path/track.mp3 overrides the default ~/Downloads/Ignite.mp3

Cards are static stills; the cut length is tied to the track's beat.

- Card duration = N_BEATS × beat, measured from the track itself.
- Audio is loudness-normalised in two passes (single-pass loudnorm only
  estimates and lands several dB off).
"""
import array
import json
import math
import os
import pathlib
import shutil
import subprocess
import sys

_ARGS = [a for a in sys.argv[1:] if a != "--no-music"]
ROOT = pathlib.Path(_ARGS[0] if _ARGS else "example").resolve()
OUT = ROOT / "out"


def _bin(name, env, local):
    return os.environ.get(env) or shutil.which(name) or str(local)


_LOCAL = pathlib.Path.home() / ".hermes/tools/ffmpeg-9.0.1-linux-x64/bin"
FF = _bin("ffmpeg", "FFMPEG", _LOCAL / "ffmpeg")
FFPROBE = _bin("ffprobe", "FFPROBE", _LOCAL / "ffprobe")
MUSIC = pathlib.Path(os.environ.get("WRAPPED_MUSIC", pathlib.Path.home() / "Downloads/Ignite.mp3"))
NO_MUSIC = "--no-music" in sys.argv   # silent build: no track needed

CARDS = sorted(p for p in OUT.glob("[0-9][0-9]-*.png") if not p.name.startswith("00-"))
assert CARDS, "no cards found"

FPS = 30
MUSIC_START = 49.0   # the intro is quiet; the body opens up here
N_BEATS = 5          # each card stays on screen for this many beats



def beat_seconds():
    """Onset-autocorrelation tempo estimate, no external deps."""
    p = subprocess.run(
        [str(FF), "-v", "quiet", "-ss", f"{MUSIC_START}", "-t", "40", "-i", str(MUSIC),
         "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
        capture_output=True)
    a = array.array("h")
    a.frombytes(p.stdout[: len(p.stdout) // 2 * 2])
    hop = 80  # 10 ms frames
    env = []
    for i in range(0, len(a) - hop, hop):
        s = 0
        for j in range(i, i + hop, 4):
            v = a[j]
            s += v * v
        env.append(math.sqrt(s))
    on = [max(0.0, math.log(env[i] + 1) - math.log(env[i - 1] + 1))
          for i in range(1, len(env))]
    mean = sum(on) / len(on)
    on = [x - mean for x in on]
    best_lag, best_c = 0, -1e18
    for lag in range(25, 120):                      # 0.25 s .. 1.2 s
        c = sum(on[i] * on[i + lag] for i in range(len(on) - lag))
        if c > best_c:
            best_lag, best_c = lag, c
    return best_lag * 0.01


BEAT = beat_seconds()
# Snap the card length to a whole number of frames. `-t 2.7` on a looped still
# yields 82 frames, not 81, and that extra frame per card drifts the cut off the
# beat by almost a full beat over 19 cards.
HOLD_F = round(N_BEATS * BEAT * FPS)
HOLD = round(HOLD_F / FPS, 3)
n = len(CARDS)
total = round(n * HOLD, 3)

print(f"beat {BEAT:.3f}s · {60/BEAT:.1f} bpm · card {HOLD_F}f ({HOLD:.3f}s) · "
      f"{n} cards · total {total:.2f}s · hard cuts, no transitions", file=sys.stderr)

# ── video: static stills, hard cuts on the beat ───────────────────────────
# No transitions and no camera motion: the user asked for both to go. Cuts land
# on the beat, which is enough rhythm for a card deck.
inputs = []
for p in CARDS:
    inputs += ["-loop", "1", "-t", f"{HOLD}", "-i", str(p)]

filters = []
for i in range(n):
    filters.append(
        f"[{i}:v]scale=1080:1920:flags=lanczos,setsar=1,fps={FPS},"
        f"trim=end_frame={HOLD_F},setpts=N/FRAME_RATE/TB,"
        f"format=yuv420p[v{i}]")
filters.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[vfin]")

subprocess.run([str(FF), "-y", *inputs,
                "-filter_complex", ";".join(filters),
                "-map", "[vfin]", "-an",
                "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                str(ROOT / "_video_silent.mp4")], check=True)
print("video ok", file=sys.stderr)

YEAR = json.loads((ROOT / "data.json").read_text())["totals"]["last_ts"][:4]
final = ROOT / f"hermes-wrapped-{YEAR}.mp4"

if NO_MUSIC:
    # silent build: the video encode is already done, just drop the audio track
    subprocess.run([str(FF), "-y", "-i", str(ROOT / "_video_silent.mp4"),
                    "-c:v", "copy", "-an", "-movflags", "+faststart", str(final)], check=True)
    (ROOT / "_video_silent.mp4").unlink(missing_ok=True)
    print("silent video ok", file=sys.stderr)
else:
    if not MUSIC.exists():
        sys.exit(f"music not found: {MUSIC} (set WRAPPED_MUSIC or pass --no-music)")

    # ── audio: trim, two-pass loudnorm, fades ─────────────────────────────
    base_af = (f"atrim=start={MUSIC_START}:duration={total:.3f},asetpts=PTS-STARTPTS,"
               f"aresample=48000")

    p = subprocess.run([str(FF), "-hide_banner", "-i", str(MUSIC), "-vn",
                        "-af", base_af + ",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    blob = p.stderr[p.stderr.rfind("{"): p.stderr.rfind("}") + 1]
    m = json.loads(blob)
    print("loudnorm measured:", m["input_i"], "LUFS -> target -14", file=sys.stderr)

    af = (base_af +
          f",loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}"
          f":measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
          f":linear=true,"
          f"afade=t=in:st=0:d=1.2,afade=t=out:st={total-3.0:.3f}:d=3.0")

    subprocess.run([str(FF), "-y", "-i", str(MUSIC), "-vn", "-af", af,
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    str(ROOT / "_music.m4a")], check=True)
    print("audio ok", file=sys.stderr)

    # ── mux ───────────────────────────────────────────────────────────────
    subprocess.run([str(FF), "-y",
                    "-i", str(ROOT / "_video_silent.mp4"),
                    "-i", str(ROOT / "_music.m4a"),
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "copy",
                    "-shortest", "-movflags", "+faststart", str(final)], check=True)

    for f in ("_video_silent.mp4", "_music.m4a"):
        (ROOT / f).unlink(missing_ok=True)

probe = subprocess.run([str(FFPROBE), "-v", "error",
                        "-show_entries", "format=duration,size",
                        "-show_entries", "stream=codec_name,width,height,r_frame_rate",
                        "-of", "default=noprint_wrappers=1", str(final)],
                       capture_output=True, text=True)
print(probe.stdout)
print("wrote", final)
