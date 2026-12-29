import numpy as np, wave
sr=48000; N=int(sr*27.4); out=np.zeros(N); rng=np.random.default_rng(7)
def add(t,s,g=1.):
    i=max(0,int(t*sr)); n=min(len(s),N-i); out[i:i+n]+=s[:n]*g
def whoosh(d=.32):
    n=int(d*sr); x=rng.standard_normal(n); a=.02+.35*np.linspace(0,1,n)**2; y=np.zeros(n); lp=0
    for i in range(n): lp+=a[i]*(x[i]-lp); y[i]=lp
    return y*np.sin(np.pi*np.linspace(0,1,n))**2*.6
def blip(f,d=.16): t=np.arange(int(d*sr))/sr; return (np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.exp(-t*22)*.35
def tick(): t=np.arange(int(.03*sr))/sr; return rng.standard_normal(len(t))*np.exp(-t*220)*.35
def thud(): t=np.arange(int(.25*sr))/sr; return np.sin(2*np.pi*(90*t-70*t*t))*np.exp(-t*16)*.8
add(0,thud(),.6)
for t in [.92,3.75,9.9,13.35,17.2,23.75]: add(t-.12,whoosh(),.55); add(t+.05,thud(),.35)
for t in [4.5,11.1,14.5]: add(t-.1,whoosh(.4),.35); add(t+.3,thud(),.25)
for i in range(3): add(.3+i*.12,whoosh(.13),.4)
for t,f in [(4.61,520),(5.04,620),(7.18,740),(11.26,520),(11.59,620),(12.1,740),(15.71,520),(16.2,620),(16.73,740),(17.95,520),(18.62,620),(19.47,740),(20.32,880)]: add(t-.05,blip(f),.45)
for t in [2.3,8.02,12.68,14.75]: add(t,blip(880,.3),.45); add(t+.07,blip(1320,.35),.35)
for k in range(12): add(17.3+k*.08,blip(900+k*45,.07),.2)
add(21.6,blip(440,.3),.5); add(21.72,blip(370,.35),.5)
for i in range(5): add(24.05+i*.1,tick(),1.)
add(24.5,whoosh(.5),.6); add(25.0,blip(1175,.4),.5); add(25.09,blip(1568,.5),.45)
out=np.tanh(out*1.1)*.8; st=np.stack([out,out],1)
w=wave.open('sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
