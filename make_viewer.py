#!/usr/bin/env python3
"""Build a scroll-snap viewer page and a contact sheet for an edition.

Usage: python3 make_viewer.py [edition_dir]   (default: example)
"""
import json
import pathlib
import sys
from PIL import Image

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "example").resolve()
try:
    TITLE = "Hermes Wrapped " + json.loads((ROOT / "data.json").read_text())["totals"]["last_ts"][:4]
except Exception:
    TITLE = "Hermes Wrapped"
# skip the contact sheet itself, and keep the deck in card order
SLIDES = sorted(p for p in (ROOT / "out").glob("*.png") if not p.name.startswith("00-"))

boxes = "".join(
    f'<section class="slide"><img src="../out/{p.name}" alt="{p.stem}"></section>'
    for p in SLIDES)

html = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITLE}</title>
<style>
  html,body {{ margin:0; background:#05060f; color:#fff; font-family:system-ui,sans-serif; }}
  .feed {{ scroll-snap-type:y mandatory; overflow-y:auto; height:100vh; }}
  .slide {{ scroll-snap-align:start; height:100vh; display:flex; align-items:center; justify-content:center; }}
  .slide img {{ max-height:96vh; max-width:min(96vw, 540px); border-radius:20px;
                box-shadow:0 30px 80px rgba(90,70,255,.28); }}
  .hint {{ position:fixed; bottom:14px; left:50%; transform:translateX(-50%);
           font:500 12px/1 system-ui,sans-serif; letter-spacing:.22em; text-transform:uppercase;
           color:rgba(255,255,255,.35); pointer-events:none; }}
</style></head>
<body>
<div class="feed">{boxes}</div>
<div class="hint">scroll</div>
</body></html>"""
(ROOT / "cards" / "index.html").write_text(html)

# contact sheet: 4 columns
cols, pad = 4, 28
thumb_w = 380
ims = [Image.open(p) for p in SLIDES]
thumb_h = int(thumb_w * ims[0].height / ims[0].width)
rows = (len(ims) + cols - 1) // cols
W = cols * thumb_w + pad * (cols + 1)
H = rows * thumb_h + pad * (rows + 1)
sheet = Image.new("RGB", (W, H), (8, 9, 20))
for i, im in enumerate(ims):
    t = im.convert("RGB").resize((thumb_w, thumb_h), Image.LANCZOS)
    x = pad + (i % cols) * (thumb_w + pad)
    y = pad + (i // cols) * (thumb_h + pad)
    sheet.paste(t, (x, y))
sheet.save(ROOT / "out" / "00-contact-sheet.png", optimize=True)
print("viewer:", ROOT / "cards" / "index.html")
print("sheet:", ROOT / "out" / "00-contact-sheet.png", sheet.size)
