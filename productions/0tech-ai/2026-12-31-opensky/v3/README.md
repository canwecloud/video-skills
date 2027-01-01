# Opensky reel, version 3

Same words and voice as `../dan` and `../v2`. New: Roboto everywhere, a flat background (one dark colour, one flat circle), real PBR objects, and hand-over transitions (one thing stays or turns into the next, the old thing falls away). Music sits 10 dB under the voice. 1080x1920, 60 fps, H.264.

1. `titles.cjs`: cards and screens in Roboto, to `tex/`.
2. `reel.py` + `frames.sh OUT 100 24`: every scene alone on a clear background (needs the `dan-video-designer` skill in `KIT`; it has no licence file, so it is not in this repository). About 3 to 5 hours on 4 cores; run again after a stop, finished frames are kept. Get the models first with the skill's `scripts/get_models.py`: classic_laptop, metal_trash_can, magnifying_glass_01, vintage_wooden_drawer_01, CashRegister_01, sledgehammer_01, WetFloorSign_01.
3. `make_cues.py`, then `skills/repo-of-the-day/scripts/club.py --cues cues.json --voice ../src/voice.wav --out DIR`: music, effects, mix, and `beat.json`.
4. `comp.py FRAMES DIR/beat.json DIR/mix.wav OUT.mp4`: transitions with motion blur, background, captions (`titles_type.py`), sound. Needs `opencv-python-headless`. `STEP=4` uses a draft with every 4th frame; a sixth value sets the size (.5 = preview).

Credits: 3D models from Poly Haven (CC0). Roboto: SIL Open Font License, in `fonts/`. Logos on the system cards: Simple Icons 9 (CC0); Windows, Apple and Linux marks belong to their owners. Other credits: `../dan/README.md`.
