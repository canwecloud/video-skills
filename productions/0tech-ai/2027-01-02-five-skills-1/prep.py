"""prep.py WORKDIR: collects the demo frames into frames/ and writes clips.json"""
import sys,os,glob,json,shutil,subprocess as sp
R=sys.argv[1];os.makedirs('frames',exist_ok=True);N={}
def vid(src,name,a,b):
    sp.run(['ffmpeg','-y','-v','error','-ss',str(a),'-to',str(b),'-i',src,'-q:v','2',f'frames/{name}%04d.jpg'],check=True);return sorted(os.path.basename(f) for f in glob.glob(f'frames/{name}*.jpg'))
def img(pat,name):
    o=[]
    for f in sorted(glob.glob(pat)):
        n=name+os.path.basename(f);shutil.copy(f,'frames/'+n);o.append(n)
    return o
F=R+'/fern/projects/antwerp/out/'
N['fern']=dict(fps=60,files=vid(F+'shot_05.mp4','fa',0.3,2.6)+vid(F+'shot_07.mp4','fb',0.6,4.7))
N['watch']=dict(fps=30,files=img(R+'/watch/*.jpg','w'));N['ship']=dict(fps=30,files=img(R+'/ship/*.jpg','s'));N['paper']=dict(fps=30,files=img(R+'/paper/*.jpg','p'))
N['stick']=dict(fps=30,files=img(R+'/stick/smoke/fr/*.jpg','k'))
if os.environ.get('TEST'):
    if len(N['watch']['files'])<90:N['watch']=dict(fps=.8,files=img(R+'/tw/*.jpg','tw'))
    if len(N['ship']['files'])<80:N['ship']=dict(fps=1,files=img(R+'/ts/*.jpg','ts'))
    if len(N['stick']['files'])<60:N['stick']=dict(fps=1,files=img(R+'/stick/smoke/stills/*.jpg','ks'))
for n in N['ship']['files']:   # a little brighter, like midday
    sp.run(['ffmpeg','-y','-v','error','-i','frames/'+n,'-vf','eq=gamma=1.14:saturation=1.16:contrast=1.06,unsharp=5:5:0.5','-q:v','2','frames/g'+n],check=True)
N['ship']['files']=['g'+n for n in N['ship']['files']]
json.dump(N,open('clips.json','w'));print({k:len(v['files']) for k,v in N.items()})
for i,(k,t) in enumerate([('fern',1.6),('watch',1.35),('ship',2.2),('stick',.7),('paper',1.25)]):
    v=N[k];f=v['files'][min(len(v['files'])-1,round(t*v['fps']))];sp.run(['ffmpeg','-y','-v','error','-i','frames/'+f,'-vf','scale=300:-1',f'frames/th{i}.jpg'],check=True)
