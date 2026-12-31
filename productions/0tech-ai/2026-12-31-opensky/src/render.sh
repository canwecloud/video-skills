#!/usr/bin/env bash
# render.sh OUT.mp4 [render.cjs options]   e.g. render.sh still.png --at 0,3
# First: skills/video-studio/scripts/setup.sh ui-kit (fonts, esbuild) and "npm i" in skills/pbr-studio.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; skills="$here/../../../../skills"
"$skills/pbr-studio/scripts/build.sh" "$here/main.js"
out="$1"; shift; node "$skills/video-studio/ui-kit/render.cjs" "$out" --page "$here/index.html" "$@"
