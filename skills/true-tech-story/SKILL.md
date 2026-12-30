---
name: true-tech-story
description: Makes a 20 to 60 second vertical 3D documentary short about a true tech story - hacks, backdoors, outages, scams, lost fortunes, famous bugs. Faceless figures, server rooms, evidence boards, stopwatches and falling towers, built from code with no AI video credits. Use for "true story", "documentary short", "how X got hacked", "the bug that broke Y", or when the user names a tech incident.
---

# True tech story

A calm fact, a hidden threat, a twist, a cold last line. Everything is drawn with three.js and rendered locally.

## Steps

1. **Pick the story.** It needs a date, a number people can feel, one twist and an ending. Shapes and hooks: `references/story-shapes.md`.
2. **Check the facts first.** Write `sources.md`: every date, name, number and claim with two sources, one of them the original report where there is one. If sources disagree, use the careful version or cut the line. About real people, say only what the record says. An alias is not a person: write "the name on the code", not "the hacker".
3. **Script, 60 to 160 words.** Short sentences, one idea each. A new picture for every sentence. End on a cold fact. No "follow for more" in the voice.
4. **Voice.** One take, with word timings: `[["March", 0.0, 0.33], ...]` in `words.json`, sound in `voice.wav`.
5. **Shotlist.** One shot per sentence, 1 to 4 seconds. Scenes and options: `references/scenes.md`. Then cut it to the voice:
   `python3 scripts/time_shots.py PROJECT/shotlist.json PROJECT/words.json`
6. **Look at stills before rendering.** `node engine/render.mjs PROJECT/shotlist.json --stills 0:0.02,3:2` (shot:second). Check the very first frame, faces, and that captions cover nothing important.
7. **Sound.** Write `cues.json` for `../repo-of-the-day/scripts/sound.py` with `"mood": "dark"`. Put one effect on each cut and each key word, and `"stop"` the music just before the twist.
8. **Build and review.**
   `scripts/make.sh PROJECT out.mp4`, then `python3 ../video-studio/scripts/review.py out.mp4 --words PROJECT/words.json`, and score it with `../video-studio/references/review.md`.

First run: `cd engine && npm i --ignore-scripts` (make.sh does this for you). Needs Node 18+, ffmpeg, numpy and Chrome or Chromium.

Without a graphics card, 24 seconds at 60 fps takes about 7 minutes. Set `"fps": 30` for drafts, and use `--only 4,5` to redo single shots.

## Rules

- The first frame is bright, shows a person or the strange thing, and carries a `title` of 3 to 6 words.
- Red means danger, yellow is the key word. Nothing else is coloured for effect. No gradients.
- Every shot moves. Nothing stays longer than 4 to 5 seconds.
- Figures have no faces, and never look like a real person. No company logos on the sets.
- Name the CVE, the date or the document on screen when a claim is big.

## Example

`productions/0tech-ai/2026-12-30-half-a-second/`: the 2024 xz backdoor in 24 seconds, with script, sources, shotlist and cues.

## Credit

The engine and nine of its scenes come from the Fern Style Kit by zesh (@zeshflow), MIT licence, kept in `engine/LICENSE`. The tech scenes, colours, timing and sound are ours. three.js is MIT. Archivo Black and Special Elite are SIL OFL, installed from npm.
