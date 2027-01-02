# Haunted lab, version 2

Same voice, story and timing as version 1 (folder above), new picture, text layer, effects and sounds. 57 s, 1080x1920, 60 fps.

1. `go.sh`: 3D frames (Blender Cycles through `bpy`), `scene.py`. `scene.py all --dry` writes `anchors/`, the screen positions that labels follow.
   `half.sh` adds true 60 fps frames where things move too fast to interpolate.
2. `finish/finish.py all`: 60 fps and colour grade -> `finish/graded.mkv`.
3. `finish/fx.py`: shutter blur along the motion, camera hits, whip and zoom cuts, tape tears -> `finish/fx.mkv`.
4. `motion/build.py`, then `HF=<hyperframes cli> motion/render.sh`: HyperFrames text and graphics with alpha -> `motion/overlay.mov`. Fonts (Teko, Mukta, Poppins from @fontsource, OFL) go in `motion/assets/fonts/`.
5. `mix.py`: voice, music and effects -> `audio/mix.wav` (everything but the voice is synthesised).
6. `CRF=23 finish/compose.sh`, then `finish/qa.py`. AAC stays at 320k: at 256k the encoder raised the true peak by about 2 dB.
7. `node cover.cjs`: cover.

Facts, sources and what was invented: see the README one folder up.
