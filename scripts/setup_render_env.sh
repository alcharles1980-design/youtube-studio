#!/usr/bin/env bash
# Rebuild the pinned render environment (PILOT_LESSONS 213): ~/.venvs/render with the playwright version in requirements-render.txt and its Chromium.
# usage: bash scripts/setup_render_env.sh          (about 0.4 GB; browsers go to $PLAYWRIGHT_BROWSERS_PATH, default /opt/pw-browsers if writable, else ~/.cache/ms-playwright)
set -euo pipefail
cd "$(dirname "$0")/.."
V="${YS_RENDER_VENV:-$HOME/.venvs/render}"
python3 -m venv "$V"
"$V/bin/pip" install -q -r requirements-render.txt
export PLAYWRIGHT_BROWSERS_PATH="${PLAYWRIGHT_BROWSERS_PATH:-$([ -w /opt/pw-browsers ] && echo /opt/pw-browsers || echo "$HOME/.cache/ms-playwright")}"
"$V/bin/python" -m playwright install chromium
want=$(python3 -c "import json;print(json.load(open('pipeline/render/engine/render_env.json'))['playwright'])")
got=$("$V/bin/python" -c "import importlib.metadata as m;print(m.version('playwright'))")
[ "$want" = "$got" ] || { echo "setup_render_env: playwright $got, render_env.json wants $want" >&2; exit 1; }
echo "render env ready: playwright $got in $V (browsers: $PLAYWRIGHT_BROWSERS_PATH)"
