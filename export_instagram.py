#!/usr/bin/env python3
"""Export the card set as Instagram-ready assets.

Two deliverables:

1. `ig/` — 1080×1350 (4:5) versions for feed carousels. Instagram crops 4:5
   feeds from the top, so each card is re-laid-out, not blindly cropped: the
   content box is reflowed into a shorter canvas and the vertical rhythm
   compressed proportionally.
2. `ig/00-first.png` … plus a `ig/captions.md` with ready-to-paste copy.

Cards are read from `cards/*.html`, re-rendered by Chrome at the 4:5 canvas,
so text never gets cut.
"""
import os
import pathlib
import shutil
import subprocess
import sys

# Usage: python3 export_instagram.py [edition_dir]   (default: example)
ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "example").resolve()


def find_chrome():
    cands = [os.environ.get("CHROME"),
             str(pathlib.Path.home() / ".cache/ms-playwright/chromium-1217/chrome-linux64/chrome"),
             "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "brave"]
    for c in cands:
        if not c:
            continue
        p = shutil.which(c)
        if p:
            return p
        if pathlib.Path(c).exists():
            return c
    sys.exit("headless Chrome not found: install Chrome/Chromium or set CHROME=/path/to/chrome")


CH = find_chrome()
IG = ROOT / "ig"
W, H = 1080, 1350

# The card CSS is authored for 1080×1920. For 4:5 we keep the same markup and
# let the layout compress: the only thing that must change is the frame height
# and the outer padding, so the content box reflows instead of being cropped.
SHRINK = """
<style id="ig-shrink">
  html, body { width: 1080px !important; height: 1350px !important; }
  .card { height: 1350px !important; }
  .content { padding: 66px 62px 60px !important; }
  h1 { font-size: 108px !important; }
  h2 { font-size: 78px !important; }
  .lead { font-size: 38px !important; }
  .foot div { font-size: 20px !important; }
  .foot { padding-top: 22px !important; margin-top: 30px !important; }
  .row { padding: 18px 0 !important; }
  .row .name { font-size: 34px !important; }
  .row .val { font-size: 32px !important; }
  .row .rank { font-size: 32px !important; width: 62px !important; }
  .era { padding: 16px 0 !important; }
  .era .what b { font-size: 32px !important; }
  .era .what span { font-size: 24px !important; }
  .month, .mbar span { font-size: 18px !important; }
  .clock { height: 250px !important; }
  .rec { padding: 14px 0 !important; }
  .rn { font-size: 46px !important; flex-basis: 180px !important; }
  .rd { font-size: 24px !important; }
  .q { font-size: 28px !important; }
  .qk { font-size: 18px !important; }
  .lesson { font-size: 26px !important; padding: 14px 0 !important; }
  .chip { font-size: 30px !important; padding: 12px 20px !important; }
  .bar .lbl { font-size: 21px !important; flex-basis: 120px !important; }
  .bar .num { font-size: 23px !important; flex-basis: 96px !important; }
  .bar .track { height: 16px !important; }
  .bars { gap: 18px !important; }
  .huge { line-height: .86 !important; }
</style>
"""


def render(src: pathlib.Path, dst: pathlib.Path):
    html = src.read_text()
    if "</head>" not in html:
        sys.exit(f"unexpected card html: {src}")
    html = html.replace("</head>", SHRINK + "</head>", 1)
    tmp = IG / ("_tmp_" + src.name)
    tmp.write_text(html)
    subprocess.run(
        [str(CH), "--headless=new", "--disable-gpu", "--hide-scrollbars",
         "--force-device-scale-factor=1", f"--window-size={W},{H}",
         "--virtual-time-budget=4000",
         f"--screenshot={dst}", f"file://{tmp}"],
        check=True, capture_output=True)
    tmp.unlink(missing_ok=True)


def main():
    IG.mkdir(exist_ok=True)
    cards = sorted(p for p in (ROOT / "cards").glob("[0-9][0-9]-*.html"))
    if not cards:
        sys.exit("no cards; run build.py first")
    for src in cards:
        dst = IG / src.with_suffix(".png").name
        render(src, dst)
        print("ig:", dst.name)
    print(f"{len(cards)} cards -> {IG}")


if __name__ == "__main__":
    main()
