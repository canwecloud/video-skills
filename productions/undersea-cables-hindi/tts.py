"""Cartesia TTS per segment with word timestamps. Usage: python3 tts.py [voice_id] [outdir] [seg ...]"""
import json, sys, base64, subprocess, urllib.request, os
VOICE = sys.argv[1] if len(sys.argv) > 1 else "7e8cb11d-37af-476b-ab8f-25da99b18644"  # Anuj - Engaging Narrator
OUT = sys.argv[2] if len(sys.argv) > 2 else "audio"
ONLY = sys.argv[3:]
SEGS = json.load(open("segments.json", encoding="utf-8"))
os.makedirs(OUT, exist_ok=True)
SR = 44100
for s in SEGS:
    if ONLY and s["id"] not in ONLY: continue
    body = {"model_id": "sonic-3", "transcript": s["tts"], "voice": {"mode": "id", "id": VOICE}, "language": "hi",
            "output_format": {"container": "raw", "encoding": "pcm_s16le", "sample_rate": SR}, "add_timestamps": True,
            "generation_config": {"speed": s.get("speed", 1.0)}}
    req = urllib.request.Request("https://api.cartesia.ai/tts/sse", data=json.dumps(body).encode(),
        headers={"X-API-Key": os.environ.get("CARTESIA_API_KEY", "dummy"), "Cartesia-Version": "2025-04-16", "Content-Type": "application/json"})
    pcm = b""; words = []
    with urllib.request.urlopen(req, timeout=120) as r:
        for line in r:
            line = line.decode().strip()
            if not line.startswith("data:"): continue
            d = json.loads(line[5:])
            if d.get("type") == "chunk": pcm += base64.b64decode(d["data"])
            elif d.get("type") == "timestamps":
                w = d["word_timestamps"]; words += list(zip(w["words"], w["start"], w["end"]))
            elif d.get("type") == "error": raise SystemExit(d)
    raw = f"{OUT}/{s['id']}.raw"; open(raw, "wb").write(pcm)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", raw, f"{OUT}/{s['id']}.wav"], check=True)
    os.remove(raw)
    json.dump(words, open(f"{OUT}/{s['id']}.words.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(s["id"], round(len(pcm) / 2 / SR, 2), "s", len(words), "words")
