#!/usr/bin/env bash
# Installs the studio's open-source tools at fixed versions, outside this repository.
#   setup.sh                 the tested set (marked * in --list)
#   setup.sh NAME...         only these tools
#   setup.sh --link NAME...  also link the tool's skills into ~/.claude/skills
#   setup.sh --list
# Package install scripts are never run. Change the folder with VIDEO_STUDIO_HOME.
set -euo pipefail
HOME_DIR="${VIDEO_STUDIO_HOME:-$HOME/.cache/video-studio}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# name | GitHub repo | commit | * = in the default set
TOOLS="
explainer-video|doorlessai/explainer-video|be559f988bb6f46134d199ba865d2df65f42a708|*
rea-video|JuneYaooo/rea-video|52d2e0a2007272dc565961aba6fd198feba99139|*
animation-skills|artemnovitckii/claude-animation-skills|e225238a715e5533c0c8f1579eb159a2b849760a|*
line-art|JDhruv14/line-art-animation|f9be468823ce9efa763be038dca1a90077d2404e|*
papercraft|xikhar/papercraft|d47993ebd53cb26e9ea9ad8af4a145ef8bfe033b|*
cpp-3d-styles|petergpt/cpp-3d-styles|21d98c164488e72c8a36d21b4824247d39ea9118|*
ui-sounds|cabralorenzo/bencho|53e336cf19234bfd145efec7172b885182e14640|*
vfx|csdjk/GameDev-AI|68585ace1370b741e3e985f17eb17b5862d09369|*
shorts-studio|fahniazz/shorts-studio-skills|63b9d9f9f1d3b43b1cd6a882bb12efff76cc15ee|
cinecode|sarpstar/cinecode|610a8504f8348475ba788082deb576d3ea28348b|
popost|PopostAI/popost|740024813b88079b2b418f0738318cf9c0a0d1e2|
hyperframes|heygen-com/hyperframes|48e34ba831812e9a02d7d3ca0078db0e84012c66|
"
rows() { printf '%s\n' "$TOOLS" | sed '/^$/d'; }
if [ "${1:-}" = "--list" ]; then rows | awk -F'|' '{printf "%-2s%-18s https://github.com/%s @ %.7s\n",$4,$1,$2,$3}'; exit 0; fi
LINK=0; [ "${1:-}" = "--link" ] && { LINK=1; shift; }
if [ $# -eq 0 ]; then set -- ui-kit $(rows | awk -F'|' '$4=="*"{print $1}'); fi

npm_ci() { (cd "$1" && npm ci --ignore-scripts --no-audit --no-fund --silent); }
venv() { [ -x "$1/bin/python" ] || python3 -m venv "$1"; "$1/bin/pip" -q --disable-pip-version-check install "${@:2}"; }

# Fontshare fonts: free for commercial video, but they may not be stored in a public repository.
get_fonts() {
  local f=$1/fonts css url n; mkdir -p "$f"
  for n in clash-display:600 general-sans:500 general-sans:700; do
    [ -s "$f/${n/:/-}.woff2" ] && continue
    css=$(curl -fsSL -m 20 "https://api.fontshare.com/v2/css?f[]=${n/:/@}" -g || true); url=$(grep -oE "//cdn[^']+woff2" <<<"$css" | head -1 || true)
    if [ -n "$url" ] && curl -fsSL -m 20 -o "$f/${n/:/-}.woff2" "https:$url"; then continue; fi
    echo "Fontshare not reachable: using Inter or Anton for ${n/:/ }" >&2
    case $n in clash*) cp "$1"/node_modules/@fontsource/anton/files/anton-latin-400-normal.woff2 "$f/${n/:/-}.woff2" ;; *) cp "$1"/node_modules/@fontsource-variable/inter/files/inter-latin-wght-normal.woff2 "$f/${n/:/-}.woff2" ;; esac
  done
}

install_one() {
  local name=$1 row repo sha dir
  if [ "$name" = ui-kit ]; then npm_ci "$HERE/ui-kit"; get_fonts "$HERE/ui-kit"; (cd "$HERE/ui-kit" && npm run --silent build); echo "ready  ui-kit"; return; fi
  row=$(rows | grep "^$name|") || { echo "unknown tool: $name (see --list)" >&2; return 1; }
  IFS='|' read -r _ repo sha _ <<<"$row"; dir="$HOME_DIR/$name"
  if [ "$(cat "$dir/.version" 2>/dev/null)" != "$sha" ]; then
    # Build in a new folder, then swap, so a failed download never leaves half a tool.
    local tmp="$HOME_DIR/.$name.new"; rm -rf "$tmp"; mkdir -p "$tmp"
    if [ "$name" = vfx ]; then   # 540 MB in full; only the effects folder is needed
      git -C "$tmp" init -q; git -C "$tmp" remote add origin "https://github.com/$repo"; git -C "$tmp" sparse-checkout set --no-cone /skills/ '/website/**/*.ts' '/website/**/*.css' '/website/**/*.json' '/website/**/*.glsl' '/website/**/*.bin'
      git -C "$tmp" fetch -q --depth 1 --filter=blob:none origin "$sha"; git -C "$tmp" checkout -q FETCH_HEAD
      echo '{"private":true,"type":"module"}' > "$tmp/package.json"
      (cd "$tmp" && npm i --ignore-scripts --no-audit --no-fund --silent --save-exact three@0.187.0 vite@8.4.1)
    else
      curl -fsSL --retry 3 "https://codeload.github.com/$repo/tar.gz/$sha" | tar xz -C "$tmp" --strip-components=1
    fi
    case $name in
      explainer-video|line-art) npm_ci "$tmp" ;;
      animation-skills)
        npm_ci "$tmp/kit"; mkdir -p "$tmp/kit/vendor"
        curl -fsSL https://registry.npmjs.org/gsap/-/gsap-3.12.5.tgz | tar xz -C "$tmp/kit/vendor" --strip-components=2 package/dist/gsap.min.js ;;
    esac
    echo "$sha" > "$tmp/.version"; rm -rf "$dir"; mv "$tmp" "$dir"
  fi
  case $name in
    rea-video) [ -x "$dir/.venv/bin/rea-video" ] || venv "$dir/.venv" "$dir" ;;
    ui-sounds) [ -f "$dir/wav/tick.wav" ] || node "$HERE/scripts/ui-sounds.cjs" "$dir/sounds/sounds.ts" "$dir/wav" ;;
    papercraft) [ -x "$dir/.venv/bin/python" ] || venv "$dir/.venv" playwright numpy pillow ;;
  esac
  if [ $LINK = 1 ]; then
    mkdir -p "$HOME/.claude/skills"
    if [ -f "$dir/SKILL.md" ] && [ ! -d "$dir/skills" ]; then set -- "$dir"; else set -- "$dir"/skills/*/; fi
    for s in "$@"; do s=${s%/}; [ -f "$s/SKILL.md" ] || continue
      local to="$HOME/.claude/skills/$(basename "$s")"
      if [ -e "$to" ] && [ ! -L "$to" ]; then echo "kept your own $to"; else ln -sfn "$s" "$to"; fi
    done
  fi
  echo "ready  $name  $dir"
}
mkdir -p "$HOME_DIR"; pids=(); fail=0
for t in "$@"; do install_one "$t" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p" || fail=1; done
[ $fail = 0 ] || { echo "Some tools did not install; run the same command again." >&2; exit 1; }
