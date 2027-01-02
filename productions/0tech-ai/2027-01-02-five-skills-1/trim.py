import json,numpy as np,soundfile as sf
w=json.load(open('w0.json'));x,sr=sf.read('v0.wav');D=len(x)/sr
# quiet stretches between words: keep at most CAP seconds, cut in the middle with a 12 ms fade
out=[];pos=0;nw=[];shift=0
for i,(t,a,b) in enumerate(w):
    k=len(out)*.012;nw.append([t,round(a-shift-k,3),round(b-shift-k,3)])
    e=w[i+1][1] if i+1<len(w) else D
    g=e-b;nxt=w[i+1][0] if i+1<len(w) else ''
    cap=.34 if nxt in('One.','Two.','Three.','Four.','Five.','The','Follow') and t[-1] in '.!' else .2
    if t in('One.','Two.','Three.','Four.','Five.'):cap=.12
    if nxt in ('These','Comment'):cap=.26
    if i+1<len(w) and g>cap+.03:
        c=g-cap;m0=b+cap*.6;m1=m0+c
        out.append((pos,m0));pos=m1;shift+=c
out.append((pos,min(D,w[-1][2]+.35)))
f=int(.012*sr);y=np.zeros(0)
for a,b in out:
    s=x[int(a*sr):int(b*sr)].copy();r=np.linspace(0,1,f)
    s[:f]*=r;s[-f:]*=r[::-1]
    y=np.concatenate([y[:-f],y[-f:]+s[:f],s[f:]]) if len(y) else s
    # keep timing: crossfade eats f samples
print(len(y)/sr,shift,len(out))
sf.write('voice.wav',y,sr)
k=0
for q in nw: q[1]=round(q[1],3)
json.dump([dict(text=a,start=b,end=c) for a,b,c in nw],open('words.json','w'))
for n in nw:
    if n[0][-1] in '.!' : print(n,end=' ')
