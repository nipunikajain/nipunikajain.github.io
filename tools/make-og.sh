#!/bin/sh
# Render a 1200x630 social preview image for an article.
# Usage: tools/make-og.sh <output-name> "<kicker>" "<title>"
#   e.g. tools/make-og.sh kv-caching "Explainer" "What KV caching actually saves"
# Writes assets/og/<output-name>.png. Needs Google Chrome installed.
set -e
cd "$(dirname "$0")/.."
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
enc() { python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$1"; }
URL="file://$(pwd)/tools/og-card.html?kicker=$(enc "$2")&title=$(enc "$3")"
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=1200,630 --virtual-time-budget=4000 \
  --screenshot="$(pwd)/assets/og/$1.png" "$URL" >/dev/null 2>&1
echo "wrote assets/og/$1.png"
