# Undersea cables reel v2: production plan
Instagram Reel for @canwe.space (cloud / internet / AI, Indian audience). Hinglish, male narrator. 1080x1920, **60 fps**, 56.47 s.
Goal: looks like a premium 3D science documentary. Realistic PBR, one clear idea per shot, motion that explains.

| Shot | Time (timeline.json) | Idea |
|---|---|---|
| hookA | 0 - 1.62 s | phone playing a reel hovers over a sunset sea, drops in |
| hookB | 1.62 - 4.86 | phone sinks to the sea bed beside the cable: data comes from down here, not satellite |
| globe | s2 | 99% of international data; Atlantic to India |
| hose | s3 | deep-sea cable is about 2 cm, like a garden pipe |
| layers | s4 | exploded view, order: plastic > copper > steel wires > gel tube > glass fibres |
| fibre | s5 | light pulses in glass, 2,00,000 km/s |
| repeater | s6 | light fades; repeater every 50-100 km restores it |
| anchor | s7 | not sharks: anchors (and fishing nets) break cables, 150-200 a year |
| repair | s8 | ship lifts both ends, joins them, light returns |
| end | s9 | phone rises, Follow @canwe.space; last frame flows into frame 0 |

## Pipeline
`lib.py` (setup, PBR materials, geometry, lights) > `shots_sea.py`, `shots_studio.py` (one builder + `tick(t)` per shot) > `scene.py` renders Cycles at 30 fps, 576x1024 > `finish/` interpolates to 60 fps, upscales, grades > `motion/` GSAP text layer drawn natively at 1080x1920 60 fps > `mix.py` sound > final mp4.

## Design system
- Palette: abyss #04142C, ocean teal #0B5C73, cable light #5FE9FF, keyword yellow #FFD02E, danger #FF5A45, OK green #59F08C, warm sun #FF9D5C.
- Type: Poppins 800/600 + Mukta 800 (Devanagari). Captions near y 1390, headlines y 200-480, nothing important below y 1540 or right of x 960 below y 1100 (Instagram buttons).
- 3D subject sits in y 480-1330 of the 1920 frame, so text never covers it.
- Camera always moves, eased, never linear start/stop. Light pulses are cyan and read as "data".

## Budget
CPU only, 4 cores. A full-size frame may cost at most about 5 s when two render processes share the machine (about 1700 frames). Textures are procedural (Poly Haven / ambientCG are not reachable here).
