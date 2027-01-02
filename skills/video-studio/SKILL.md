---
name: video-studio
description: Picks and runs the right open-source video tool for a job, and reviews finished videos - breaking down a viral video, YouTube explainer styles, Roblox/Sims/PS2 cartoons, papercraft, line art, C++ 3D shots, and motion-graphics UI (rolling numbers, charts, springs, drag and drop, toggles, glass), game attack effects and interface sounds. Use for "make it in X style", "how was this video made", "animate a UI", "which tool", "is this video good", or when installing the studio tools.
---

# Video studio

1. Pick **one** tool from the table. Mixing styles in one short looks messy.
2. Install it: `scripts/setup.sh NAME`. Tools go to `~/.cache/video-studio/NAME` at a fixed version.
3. Read that tool's own `SKILL.md`, then follow its steps.
4. Render two or three still frames and look at them before rendering the full video.
5. Add voice, music and effects as in `../repo-of-the-day/SKILL.md`, then run the checks below.

| Job | NAME | Test command (from the tool's folder) |
|---|---|---|
| Work out how a video was made | `rea-video` | `.venv/bin/rea-video decompose in.mp4 -o out --lang en` |
| YouTube explainer look, 133 styles | `explainer-video` | `CHROME_PATH=<chrome> node core/render/render-video.mjs kinetic-stomp-drums --aspect 9:16 --out out.mp4` |
| Cartoon: Roblox, Sims, PS2, Vox, stick figure | `animation-skills` | `python3 skills/roblox/build.py spec.json --snap 1,2.6` |
| Pop-up paper world | `papercraft` | `cd skills/papercraft && ../../.venv/bin/python scripts/capture.py assets --page templates/popup-2d/index.html time=3 --size reel` |
| Ink line drawing | `line-art` | `npx vite --port 5179`, then `CHROME=<chrome> node scripts/capture.ts "http://localhost:5179/examples/walker/?debug&capture" out 90 30 1080 1080` |
| Realistic 3D product shot | `cpp-3d-styles` | `python3 styles.py find "words"`, `extract N dir`, then `tools/print_study.py ID --preview 40` in dir. Needs clang++ |
| Game attack or magic effect: water slash, portal, black hole | `vfx` | `node scripts/vfx.mjs` lists them; `node scripts/vfx.mjs tide-cut out 6`, then `render.cjs` with `--page out/tide-cut.html` |
| Click, whoosh and success sounds | `ui-sounds` | use `"ui:tick"` in the cues of `../repo-of-the-day/scripts/sound.py` |
| Realistic 3D: room, PBR materials, glass, layout check | skill `../pbr-studio` | `node scripts/check_layout.cjs PATH/index.html` |
| Voice has dead air | | `python3 ../repo-of-the-day/scripts/tighten.py voice.pcm words.json OUT_DIR` |
| Voice is dull, noisy or hard to hear | | `python3 ../repo-of-the-day/scripts/clean_voice.py in.mp3 voice.wav`, and `"clear": true` in the cues of `sound.py` |
| Numbers, cards, charts, buttons, glass | `ui-kit` | see below |
| True tech story, documentary look | skill `../true-tech-story` | `node engine/render.mjs PROJECT/shotlist.json --stills 0:1` |
| "How a normal thing becomes a secret thing", cutaway | kit `ghost-cutaway` | `python3 scripts/render.py blueprints/pool_aquarium.json out.mp4 --scale 0.5 --stills 4,14` |
| Paper collage history film | kit `paper-collage-film` | see its `SKILL.md`, "Start a project" |

Everything else, with limits and licences: `references/tools.md`. More installable tools: `scripts/setup.sh --list`.

**Kits** come as .zip files from their makers and are not stored here. Install the ones you have with `scripts/kits.sh --link FILE.zip`. To choose between styles, use the `video-catalog` skill; older test notes: `references/kits.md`.

## Default stack for a new @0tech.ai reel

One look, several engines. Use each for its own job, all moved by the same `seek(t)`:

| Part | Engine |
|---|---|
| 3D room, product, Zero the robot, glass | Three.js through `../pbr-studio` |
| Headlines, shape morphs, drawn lines, curved paths | GSAP, `ui-kit/src/gsap.js` |
| Springs, rolling numbers, cards | Motion and number-flow, `ui-kit/src/kit.js` |
| Many small moves in a row | anime.js, `ui-kit/src/alive.js` |
| Final MP4 | `ui-kit/render.cjs`, which uses FFmpeg |

Every new reel uses GSAP for at least the hook headline and one shape morph. Leave an engine out if the story has no job for it. Voice: `clean_voice.py` and `"clear": true`.

## UI kit

`ui-kit/src/kit.js` gives motion that depends only on time, so any frame can be drawn on its own:

- `springAt(t, start, {stiffness, damping})` - Motion's spring, for things that arrive
- `tween(t, start, seconds, EASE.out)` - Bezier Easing curves, for things that travel
- `flowAt(element, [[time, value], ...])` - NumberFlow rolling digits
- `reorder(t, order, {card, to, pick, drop})` - a card dragged to a new place while the others move aside
- `raceAt(t, values, {start, seconds})` - bars that grow together, winner last
- `bendLens(element, {w, h})` - glass that bends a copy of the background

For many small moves in a row, use an anime.js timeline with `autoplay: false` and `tl.seek(t * 1000)`, as in `src/alive.js`. For split text, shape morphs, drawn lines or a move along a curve, use a paused GSAP timeline and `tl.time(t)`, as in `src/gsap.js`; keep `force3D: false`, or the text edges change between frames. For a Lottie file, load it with `autoplay: false` and call `goToAndStop(t * 1000)`.

Copy `src/demo.jsx` (cards), `src/chart.js` (bar chart), `src/alive.js` (anime.js) or `src/gsap.js` (GSAP) to start a new scene. Headlines use Clash Display, small text General Sans. Set the times from the voice's word timings, then:

    scripts/setup.sh ui-kit
    cd ui-kit && node render.cjs out.mp4 --at 1,3      # stills
    node render.cjs out.mp4 --fps 60 --audio mix.wav   # video

Use at most one drag, one counter and one glass element per scene. Flat colours, no gradients.

## Rules

- `vfx`: skip effects that print the character model note. Do not name or show anime characters; the effect is ours to use, the anime is not.
- Fontshare fonts may be used in videos but never committed. `setup.sh ui-kit` downloads them.
- Real numbers in charts, with source and date on screen.
- As root in a container, Chrome needs `--no-sandbox`. If a tool has no option for it, point it at a two-line wrapper script.
- Remake a viral video's structure, never its footage, voice, music or characters.
- React Bits and Animate UI may be used inside a video or site, but their components must not be committed to this repository.
- Check every finished video: `python3 scripts/review.py video.mp4`, then score it with `references/review.md`. Under 7 in any row means fix it first.
- Changing a tool's version means changing its commit in `scripts/setup.sh` and running its test command again.
