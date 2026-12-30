# Undersea internet cables — Hinglish reel for @canwe.space

`undersea-cables-hindi.mp4` — 55.7 s, 1080×1920, 30 fps. Male Hindi narration (Cartesia "Anuj - Engaging Narrator"),
Hindi karaoke captions + English subtitles, synthesized music and SFX (no third-party audio, no credit needed).

Rebuild:

```bash
python3 tts.py                 # narration per segment + word timings (needs Cartesia access)
python3 timeline.py            # audio -> timeline.json + render/timeline.js
cd render && npm i && npx esbuild main.js --bundle --outfile=bundle.js --loader:.json=json
python3 -m http.server 8123 --bind 127.0.0.1 &
for w in 0 1 2 3; do node render.cjs $w 4 & done; wait      # frames/ (three.js via headless Chromium)
cd .. && python3 mix.py        # voice + music + SFX -> audio/mix.wav
ffmpeg -framerate 30 -i render/frames/%05d.jpg -i audio/mix.wav -c:v libx264 -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest undersea-cables-hindi.mp4
```

`render/sheet.sh out.jpg t1 t2 …` renders test stills. Facts and sources are in `script.md`.
