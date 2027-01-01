# Opensky reel, version 2

Same words and voice as `../dan`, new picture and sound: 60 fps, fourteen different transitions, a dot background that plays the music, a stereo house track, clean corners.

1. `reel.py` + `frames.sh OUT 100 24`: every scene alone on a clear background (needs the `dan-video-designer` skill in `KIT`; it has no licence file, so it is not in this repository). About 2 to 3 hours on 4 cores.
2. `make_cues.py`, then `skills/repo-of-the-day/scripts/club.py --cues cues.json --voice ../src/voice.wav --out DIR`: music, effects, mix, and `beat.json`.
3. `comp.py FRAMES DIR/beat.json DIR/mix.wav OUT.mp4`: transitions with motion blur, background, shake, captions, sound. Needs `opencv-python-headless`. `STEP=4` uses a draft with every 4th frame; a sixth value sets the size (.5 = preview).

Logos on the system cards: Simple Icons 9 (CC0). Windows, Apple and Linux marks belong to their owners. Other credits: `../dan/README.md`.
