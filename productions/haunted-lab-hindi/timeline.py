"""Speed the takes up (atempo) and write timeline.json. Run once after tts.py; originals stay in audio/raw."""
import json, wave, subprocess, os, shutil
K=1.10; LEAD,GAP,TAIL=.35,.28,1.9; segs=json.load(open("segments.json",encoding="utf-8")); os.makedirs("audio/raw",exist_ok=True); t=LEAD; out=[]
for s in segs:
    i=s["id"]
    for e in ("wav","words.json"):
        if os.path.exists(f"audio/{i}.{e}") and (e!="wav" or not os.path.exists(f"audio/raw/{i}.wav")) : shutil.move(f"audio/{i}.{e}",f"audio/raw/{i}.{e}")
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"audio/raw/{i}.wav","-af",f"asetrate=44100*.955,aresample=44100,atempo={K/.955:.5f}",f"audio/{i}.wav"],check=True)
    w=wave.open(f"audio/{i}.wav"); d=w.getnframes()/w.getframerate(); W=json.load(open(f"audio/raw/{i}.words.json",encoding="utf-8"))
    out.append(dict(id=i,start=round(t,3),end=round(t+d,3),words=[[x[0],round(t+x[1]/K,3),round(t+x[2]/K,3)] for x in W])); t+=d+GAP
tl=dict(fps=30,dur=round(t-GAP+TAIL,3),segs=out); json.dump(tl,open("timeline.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(tl["dur"]); [print(s["id"],s["start"],s["end"]," ".join(f"{a}@{b:.2f}" for a,b,_ in s["words"])) for s in out]
