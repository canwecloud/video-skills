"""python scene.py <shot,shot|all> [--stills 0..1,0..1] [--w 576] [--spp 10] [--out dir] [--dry]
--half 1.0-1.62,39.1-39.7 renders only the real in-between frames (odd 60 fps index) of those seconds as frames/h%05d.jpg
Renders frames/%05d.jpg (resumable) and frames/<shot>.json (screen position of label anchors)."""
from lib import *
import lib as L_
from shots_sea import *
from shots_studio import *
BUILD=dict(hookA=lambda:sh_surface(),hookB=sh_dive,globe=sh_globe,hose=sh_hose,layers=sh_layers,fibre=sh_fibre,repeater=sh_repeater,anchor=sh_anchor,repair=sh_repair,end=lambda:sh_surface(True))
RNG=dict(SHOT); h=RNG.pop("hook"); RNG=dict(hookA=(h[0],h[0]+1.62),hookB=(h[0]+1.62,h[1]),**RNG)
if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True); names=list(BUILD) if sys.argv[1]=="all" else sys.argv[1].split(","); stl=arg("--stills",None)
    for n in names:
        a,b=RNG[n]; F=range(math.ceil(a*FPS-1e-6),math.ceil(b*FPS-1e-6)); an={}
        if stl: F=[int(round(lerp(a,b,float(q))*FPS)) for q in stl.split(",")]
        hf=arg("--half",None)
        if hf:
            H=[k for k in range(1,int(TL["dur"]*60),2) if a<=k/60<b and any(float(x.split("-")[0])<=k/60<=float(x.split("-")[1]) for x in hf.split(",")) and not os.path.exists(f"{OUT}/h{k:05d}.jpg")]
            if not H: continue
            tick=BUILD[n]()
            for k in H: tick(k/60); bpy.context.view_layer.update(); L_.S.render.filepath=f"{OUT}/h{k:05d}.jpg"; L_.S.frame_current=k; L_.S.cycles.seed=k+5000; bpy.ops.render.render(write_still=True)
            print(n,len(H),"half frames",flush=True); continue
        todo=[i for i in F if stl or not os.path.exists(f"{OUT}/{i:05d}.jpg")]
        if not todo and os.path.exists(f"{OUT}/{n}.json"): continue
        t0=time.time(); tick=BUILD[n](); print(n,"build",round(time.time()-t0,1),flush=True); t0=time.time()
        for i in F:
            tick(i/FPS); bpy.context.view_layer.update(); an[i]={k:[round(c,4) for c in world_to_camera_view(L_.S,L_.CAM,Vector(v))] for k,v in ANCH.items()}
            if i in todo and "--dry" not in sys.argv: L_.S.render.filepath=f"{OUT}/"+(f"{n}_{i:05d}.jpg" if stl else f"{i:05d}.jpg"); L_.S.frame_current=i; L_.S.cycles.seed=i; bpy.ops.render.render(write_still=True)
        json.dump(an,open(f"{OUT}/{n}.json","w")); print(n,len(todo),"frames",round((time.time()-t0)/max(1,len(todo)),2),"s/frame",flush=True)
