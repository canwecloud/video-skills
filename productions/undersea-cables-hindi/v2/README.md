# Undersea cables reel v2: realistic 3D, 60 fps
Blender (Cycles) scenes, GSAP text layer, optical-flow 60 fps, colour grade, synthesised sound. Plan and design system: `PLAN.md`.

```bash
python3 tts.py && python3 timeline.py        # Cartesia voice "Anuj"; audio was then sped up 1.12x with atempo
node screens.cjs                             # phone screens
./go.sh "globe hose layers fibre"            # 3D frames, 30 fps, 576x1024 (needs bpy, numpy, pillow; TEX = Earth textures)
./go.sh "hookA hookB repair end" 0.95-1.62,49.3-49.9     # second argument: moments rendered at real 60 fps
./go.sh "anchor repeater" 38.0-38.5,39.4-40.1
python finish/match_half.py                  # even out brightness of the real 60 fps frames
python finish/finish.py                      # 60 fps + upscale + grade -> finish/graded.mkv
node motion/render.cjs                       # text -> motion/overlay.mov (run npm i in motion/ first)
python mix.py && finish/compose.sh           # -> undersea-cables-v2.mp4
python finish/qa.py
```
Preview stills: `./st.sh out.jpg "anchor:0.3,0.6"`. Earth textures: npm package `three-globe` (example/img).
Facts and sources: `../script.md`. Layer order (plastic, copper, steel, gel tube, glass) is the deep-sea lightweight cable.
