#!/usr/bin/env bash
# Installs style kits from .zip files you already have. Their makers did not all allow re-publishing,
# so the kits stay on your computer and are never committed here.
#   kits.sh ~/Downloads/ghost-cutaway.zip ...           unpack to ~/.cache/video-studio/kits/NAME
#   kits.sh --link ~/Downloads/ghost-cutaway.zip ...    and add them to ~/.claude/skills
# Nothing inside a kit is run. Read its scripts before you use it.
set -euo pipefail
LINK=0; [ "${1:-}" = "--link" ] && { LINK=1; shift; }
[ $# -gt 0 ] || { sed -n '2,6p' "$0"; exit 1; }
DEST="${VIDEO_STUDIO_HOME:-$HOME/.cache/video-studio}/kits"; mkdir -p "$DEST"; fail=0
for zip in "$@"; do
  [ -f "$zip" ] || { echo "not found: $zip" >&2; fail=1; continue; }
  tmp=$(mktemp -d "$DEST/.new.XXXX")
  # zipfile drops absolute paths and ".."
  python3 -I -c 'import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$zip" "$tmp" 2>/dev/null || { echo "not a zip file: $zip" >&2; rm -rf "$tmp"; fail=1; continue; }
  main=$(find "$tmp" -name SKILL.md -not -path '*/__MACOSX/*' | awk -F/ '{print NF " " $0}' | sort -n | head -1 | cut -d' ' -f2-)
  [ -n "$main" ] || { echo "no SKILL.md in $zip" >&2; rm -rf "$tmp"; fail=1; continue; }
  src=$(dirname "$main"); name=$(sed -n 's/^name:[[:space:]]*//p' "$main" | head -1 | tr -cd 'A-Za-z0-9_-')
  [ -n "$name" ] || name=$(basename "$zip" .zip | tr -cd 'A-Za-z0-9_-')
  if [ -e "$DEST/$name" ]; then echo "kept     $name (already in $DEST; remove it to install again)"
  else mv "$src" "$DEST/$name"; echo "ready    $name  $DEST/$name"; fi
  rm -rf "$tmp"
  if [ $LINK = 1 ]; then to="$HOME/.claude/skills/$name"; mkdir -p "$HOME/.claude/skills"
    if [ -e "$to" ] && [ ! -L "$to" ]; then echo "kept your own $to"; else ln -sfn "$DEST/$name" "$to"; fi; fi
done
exit $fail
