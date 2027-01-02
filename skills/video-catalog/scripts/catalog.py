#!/usr/bin/env python3
"""Keeps all video style kits behind the one video-catalog skill.

  catalog.py add FILE_OR_FOLDER ...   recognise kits in .zip/.rar files or folders and store them
  catalog.py list                     which of the 18 kits are here
  catalog.py path NAME                the file to read first for a kit

Kits are stored in ~/.cache/video-studio/kits (change with VIDEO_STUDIO_HOME), or read from the
kits/ folder next to SKILL.md when there is one. Nothing inside a kit is run.
"""
import os, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

# name: (a file only this kit has, the file to read first)
KITS = {
    "fern-style": ("engine/fern.js", "SKILL.md"),
    "ghost-cutaway": ("blueprints/school_bus_bunker.json", "SKILL.md"),
    "history-shorts": ("skill/history-shorts/SKILL.md", "skill/history-shorts/SKILL.md"),
    "paper-collage-film": ("references/monalisa", "SKILL.md"),
    "ricksclips-style": ("engine/web/toonbase.js", "CLAUDE.md"),
    "atlas-pitch-drop": ("assets/scene.js", "SKILL.md"),
    "atlas-first-light": ("assets/FirstLight.html", "SKILL.md"),
    "orbit-reveal": ("assets/OFL-Inter.txt", "SKILL.md"),
    "map-timeline": ("assets/sam.webp", "SKILL.md"),
    "stickman-advanced": ("kit/chars_art2.py", "CLAUDE.md"),
    "cutaway-animation-builder": ("skills/cutaway-animation-builder/SKILL.md",) * 2,
    "mechanical-animation-builder": ("skills/mechanical-animation-builder/SKILL.md",) * 2,
    "anatomy-animation-builder": ("skills/anatomy-animation-builder/SKILL.md",) * 2,
    "animation-builder": ("skills/animation-builder/SKILL.md",) * 2,
    "horror-animation": ("universal-prompts/02_creature_materials.md", "MASTER_PROMPT.md"),
    "ai-ugc-creators": ("tools/phone_look.sh", "SKILL.md"),
    "ghost-prompts": ("3d_cartoon_stories", "3d_cartoon_stories"),
    "google-flow": ("tools/flowguard.py", "README.md"),
}
SKIP = {"google-flow": "can get a Google account blocked, see references/kits.md"}
BUNDLED = Path(__file__).resolve().parent.parent / "kits"
STORE = Path(os.environ.get("VIDEO_STUDIO_HOME") or Path.home() / ".cache/video-studio") / "kits"


def find(name):
    for base in (BUNDLED, STORE):
        root = base / name
        # kits.sh stores only the folder that holds SKILL.md, so accept that layout too
        for entry in (KITS[name][1], "SKILL.md"):
            if (root / entry).exists():
                return root, root / entry
    return None


def unpack(src, dest):
    if zipfile.is_zipfile(src):
        with zipfile.ZipFile(src) as z:  # drops absolute paths and ".."
            if sum(i.file_size for i in z.infolist()) > 2_000_000_000:
                raise ValueError("more than 2 GB when unpacked")
            z.extractall(dest)
        return
    for cmd in (["bsdtar", "-xf", src, "-C", dest], ["7z", "x", "-y", f"-o{dest}", src], ["unrar", "x", "-y", src, f"{dest}/"]):
        if shutil.which(cmd[0]) and subprocess.run([str(c) for c in cmd], capture_output=True).returncode == 0:
            return
    raise ValueError("not a zip file (a .rar needs bsdtar, 7z or unrar; or unpack it and give the folder)")


def scan(folder):
    """Every known kit inside folder, as (name, kit folder)."""
    paths = [p for p in Path(folder).rglob("*") if "__MACOSX" not in p.parts and "node_modules" not in p.parts]
    for name, (mark, _) in KITS.items():
        parts = Path(mark).parts
        hits = [p for p in paths if p.parts[-len(parts):] == parts and not p.is_symlink()]
        for p in sorted(hits, key=lambda p: len(p.parts))[:1]:
            yield name, p.parents[len(parts) - 1]


def inside(root, names):
    """Ignore links: a kit must not point at files outside itself."""
    return [n for n in names if n in ("node_modules", "__MACOSX", ".DS_Store") or (Path(root) / n).is_symlink()]


def add(sources):
    bad = 0
    STORE.mkdir(parents=True, exist_ok=True)
    files = []
    for s in map(Path, sources):
        archives = sorted(f for f in s.glob("*") if f.suffix.lower() in (".zip", ".rar")) if s.is_dir() else []
        files += archives or [s]
    for src in files:
        with tempfile.TemporaryDirectory(dir=STORE, prefix=".new-") as tmp:
            try:
                if not src.exists():
                    raise ValueError("not found")
                if src.is_file():
                    unpack(src, tmp)
                found = list(scan(tmp if src.is_file() else src))
                if not found:
                    raise ValueError("no known kit inside")
            except (ValueError, OSError, zipfile.BadZipFile) as e:
                print(f"problem  {src.name}: {e}")
                bad = 1
                continue
            for name, root in found:
                if name in SKIP:
                    print(f"skipped  {name}: {SKIP[name]}")
                elif find(name):
                    print(f"have it  {name}  ({src.name})")
                else:
                    shutil.copytree(root, STORE / name, ignore=inside)
                    print(f"added    {name}")
    return bad


def main(a):
    if a[:1] == ["add"] and a[1:]:
        return add(a[1:])
    if a == ["list"]:
        have = {n: find(n) for n in KITS}
        for n, f in have.items():
            print(f"{'yes' if f else 'skip' if n in SKIP else '-':5}{n:31}{f[0] if f else ''}")
        print(f"{sum(map(bool, have.values()))} of {len(KITS)} kits here")
        return 0
    if len(a) == 2 and a[0] == "path":
        if a[1] not in KITS:
            print("unknown kit, one of: " + ", ".join(KITS), file=sys.stderr)
            return 1
        f = find(a[1])
        print(f[1] if f else f"{a[1]} is not here: catalog.py add ITS_ZIP", file=sys.stdout if f else sys.stderr)
        return 0 if f else 1
    print(__doc__)
    return 1


sys.exit(main(sys.argv[1:]))
