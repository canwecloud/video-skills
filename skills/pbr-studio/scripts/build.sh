#!/usr/bin/env bash
# build.sh PATH/main.js  bundles the scene into dist/main.js next to it, so the page opens straight from disk.
set -euo pipefail
dir="$(cd "$(dirname "$1")" && pwd)"; src="$dir/$(basename "$1")"; me="$(cd "$(dirname "$0")/.." && pwd)"; kit="$me/../video-studio/ui-kit"
[ -d "$me/node_modules/three" ] || (cd "$me" && npm i --no-audit --no-fund)
NODE_PATH="$me/node_modules:$kit/node_modules" "$kit/node_modules/.bin/esbuild" "$src" --bundle --minify --format=esm --alias:pbr-studio="$me/studio.js" --alias:fonts="$kit/fonts" --loader:.glb=binary --loader:.woff2=dataurl --outfile="$dir/dist/main.mjs" --log-level=warning
{ printf '(async()=>{'; cat "$dir/dist/main.mjs"; printf '\n})()'; } > "$dir/dist/main.js"
