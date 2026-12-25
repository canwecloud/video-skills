import sys, json, numpy as np, soundfile as sf
sys.path.insert(0, 'src')
from script import LINES
from kokoro_onnx import Kokoro
T='/tmp/claude-0/s/195848505290/scratchpad/tts/'
k = Kokoro(T+'kokoro-v1.0.onnx', T+'voices-v1.0.bin')
voice = sys.argv[1]; speed=float(sys.argv[2]); gap=float(sys.argv[3])
sr=24000; out=[]; t=0.25; times=[]
out.append(np.zeros(int(sr*t),dtype=np.float32))
def trim(a, thr=0.008):
    idx=np.where(np.abs(a)>thr)[0]
    return a[max(0,idx[0]-int(.02*sr)): idx[-1]+int(.06*sr)]
for i,l in enumerate(LINES):
    spoken = l.replace("M O B","em oh bee")
    a,_sr = k.create(spoken, voice=voice, speed=speed, lang='en-gb' if voice[0]=='b' else 'en-us')
    a=trim(a.astype(np.float32)); d=len(a)/sr
    times.append({'i':i,'text':l,'start':round(t,3),'end':round(t+d,3)})
    out.append(a); g=gap*(1.6 if l in("Wrong.",) else 1.0)
    out.append(np.zeros(int(sr*g),dtype=np.float32)); t+=d+g
a=np.concatenate(out+[np.zeros(sr,dtype=np.float32)])
sf.write(f'audio/voice_{voice}.wav', a, sr)
json.dump(times, open(f'audio/timing_{voice}.json','w'), indent=1)
print(voice, 'total', round(t,2), 'words', sum(len(l.split()) for l in LINES))
