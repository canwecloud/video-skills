# Motion layer (GSAP, 1080x1920, 60 fps, transparent)
Final command, from `v2/`, **after the 3D frames exist** (it reads label anchors from `frames/<shot>.json`):

    node motion/render.cjs            # -> motion/overlay.mov  (qtrle argb, lossless, straight alpha, 3389 frames) + motion/accents.json

Composite: `ffmpeg -i base60.mp4 -i motion/overlay.mov -filter_complex "[0][1]overlay=format=auto" ...`

Options: `0-120` or `0,60,300` (frames at 60 fps) · `--png dir` PNG sequence instead · `--out file.mov` · `--pages 1|2` · `--anchors dir` · `--afps 30` (fps of the anchor index) · `--accents` only writes accents.json (sound cues).

- `index.html` styles and fonts · `motion.js` one paused master timeline; all times come from `timeline.json` words · `render.cjs` seeks, captures only the changed regions, reuses the last buffer for identical frames.
- Labels: `label(anchorKey, title, sub, colour, {a, b, side, dx, dy | x, y})` in `motion.js`. Tune `dx/dy/side` if a camera changes; positions are clamped to the safe area. Missing anchors: Plastic/Copper/Steel/Glass show without a leader, other labels are hidden.
- Devanagari is animated per word or by mask, never per letter.
