#!/usr/bin/env bash
# Render every card HTML of an edition to a 1080x1920 PNG with headless Chrome.
# Usage: ./render.sh [edition_dir]   (default: example; run from the repo root)
# Renders only numbered cards so the viewer index never lands in out/.
set -euo pipefail

EDITION="${1:-example}"
if [ ! -d "$EDITION/cards" ]; then
  echo "no cards/ in $EDITION (run build.py inside the edition first)" >&2
  exit 1
fi
EDITION="$(cd "$EDITION" && pwd)"

CH="${CHROME:-}"
if [ -z "$CH" ]; then
  for c in google-chrome google-chrome-stable chromium chromium-browser brave; do
    if command -v "$c" >/dev/null 2>&1; then CH="$(command -v "$c")"; break; fi
  done
fi
if [ -z "$CH" ]; then
  CH="$HOME/.cache/ms-playwright/chromium-1217/chrome-linux64/chrome"
  [ -x "$CH" ] || { echo "headless Chrome not found: install Chrome/Chromium or set CHROME=/path/to/chrome" >&2; exit 1; }
fi

mkdir -p "$EDITION/out"
for f in "$EDITION"/cards/[0-9]*.html; do
  base=$(basename "$f" .html)
  "$CH" --headless=new --disable-gpu --hide-scrollbars \
        --force-device-scale-factor=1 --window-size=1080,1920 \
        --virtual-time-budget=4000 \
        --screenshot="$EDITION/out/$base.png" "file://$f" >/dev/null 2>&1
  echo "rendered $base.png"
done
