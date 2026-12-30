---
name: video-studio
description: Picks and runs the right open-source video tool for a job - breaking down a viral video, YouTube explainer styles, Roblox/Sims/PS2 cartoons, papercraft, line art, C++ 3D shots, and motion-graphics UI (rolling numbers, springs, drag and drop, toggles, glass). Use for "make it in X style", "how was this video made", "animate a UI", "which tool", or when installing the studio tools.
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
| Numbers, cards, buttons, glass | `ui-kit` | see below |

Everything else, with limits and licences: `references/tools.md`. More installable tools: `scripts/setup.sh --list`.

## UI kit

`ui-kit/src/kit.js` gives motion that depends only on time, so any frame can be drawn on its own:

- `springAt(t, start, {stiffness, damping})` - Motion's spring, for things that arrive
- `tween(t, start, seconds, EASE.out)` - Bezier Easing curves, for things that travel
- `flowAt(element, [[time, value], ...])` - NumberFlow rolling digits
- `reorder(t, order, {card, to, pick, drop})` - a card dragged to a new place while the others move aside
- `bendLens(element, {w, h})` - glass that bends a copy of the background

Copy `src/demo.jsx` to start a new scene. Set the times from the voice's word timings, then:

    scripts/setup.sh ui-kit
    cd ui-kit && node render.cjs out.mp4 --at 1,3      # stills
    node render.cjs out.mp4 --fps 60 --audio mix.wav   # video

Use at most one drag, one counter and one glass element per scene. Flat colours, no gradients.

## Rules

- As root in a container, Chrome needs `--no-sandbox`. If a tool has no option for it, point it at a two-line wrapper script.
- Remake a viral video's structure, never its footage, voice, music or characters.
- React Bits and Animate UI may be used inside a video or site, but their components must not be committed to this repository.
- Check the finished video: size, frame count, loudness near -14 LUFS, and a contact sheet viewed by eye.
- Changing a tool's version means changing its commit in `scripts/setup.sh` and running its test command again.
