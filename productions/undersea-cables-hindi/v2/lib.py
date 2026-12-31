"""Realistic undersea-cable film, built and ray traced with Blender (bpy + Cycles).
python scene.py <shot|all> [--stills t,t] [--w 720] [--spp 16] [--part i/n]   times are global seconds."""
import bpy, sys, json, math, random, os, time
import numpy as np
from mathutils import Vector, Matrix, noise
from bpy_extras.object_utils import world_to_camera_view
HERE=os.path.dirname(os.path.abspath(__file__)); TL=json.load(open(os.environ.get("REEL",HERE)+"/timeline.json")); FPS=30
SEG={s["id"]:s for s in TL["segs"]}
def word(s,w,n=0): return [x for x in SEG[s]["words"] if x[0].startswith(w)][n][1]
st=[s["start"] for s in TL["segs"]]
CUT=[0]+[x-.12 for x in st[1:]]+[TL["dur"]]
SHOT={n:(CUT[i],CUT[i+1]) for i,n in enumerate(["hook","globe","hose","layers","fibre","repeater","anchor","repair","end"])}
arg=lambda k,d: sys.argv[sys.argv.index(k)+1] if k in sys.argv else d
W=int(arg("--w","720")); SPP=int(arg("--spp","16")); TEX=os.environ.get("TEX","tex/")
OUT=arg("--out",HERE+"/frames")
cl=lambda x,a=0.,b=1.: max(a,min(b,x)); pr=lambda t,a,b: cl((t-a)/(b-a)); sm=lambda x:x*x*(3-2*x); eo=lambda x:1-(1-x)**3
lerp=lambda a,b,x:a+(b-a)*x
def kf(t,ks):
    if t<=ks[0][0]: return Vector(ks[0][1])
    for (a,p),(b,q) in zip(ks,ks[1:]):
        if t<=b: return Vector(p).lerp(Vector(q),sm(pr(t,a,b)))
    return Vector(ks[-1][1])
S=None; CAM=None; ANCH={}; CAUS={}   # CAUS: caustic image and sun direction
# ------------------------------------------------ setup
def reset(exposure=0.,look="AgX - Medium High Contrast"):
    global S,CAM
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; r=S.render
    r.engine="CYCLES"; c=S.cycles; c.device="CPU"; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; c.use_denoising=True; c.denoiser="OPENIMAGEDENOISE"
    try: c.denoising_quality="BALANCED"; c.denoising_prefilter="FAST"
    except Exception as e: print("den",e)
    c.max_bounces=5; c.diffuse_bounces=1; c.glossy_bounces=3; c.transmission_bounces=6; c.transparent_max_bounces=12; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4
    r.use_persistent_data=True; r.resolution_x=W; r.resolution_y=W*16//9; r.resolution_percentage=100; r.fps=FPS
    r.image_settings.file_format="JPEG"; r.image_settings.quality=97
    S.view_settings.view_transform="AgX"; S.view_settings.look=look; S.view_settings.exposure=exposure
    S.world=bpy.data.worlds.new("w"); S.world.use_nodes=True
    cd=bpy.data.cameras.new("cam"); CAM=bpy.data.objects.new("cam",cd); S.collection.objects.link(CAM); S.camera=CAM; cd.sensor_fit="VERTICAL"; cd.sensor_height=36; cd.lens=40; cd.clip_end=2000; cd.clip_start=.01
    ANCH.clear(); CAUS.clear()
def world(col,s=1.):
    b=S.world.node_tree.nodes["Background"]; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=s; return b
def look(p,q,lens=None,roll=0,focus=None,fstop=2.8):
    p,q=Vector(p),Vector(q); CAM.location=p; e=(q-p).to_track_quat("-Z","Y"); CAM.rotation_mode="QUATERNION"
    from mathutils import Quaternion
    CAM.rotation_quaternion=e@Quaternion((0,0,1),roll)
    if lens: CAM.data.lens=lens
    CAM.data.dof.use_dof=focus is not None
    if focus is not None: CAM.data.dof.focus_distance=(Vector(focus)-p).length; CAM.data.dof.aperture_fstop=fstop
def link(name,data): o=bpy.data.objects.new(name,data); S.collection.objects.link(o); return o
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
    return o
# ------------------------------------------------ materials
FOG=None   # (colour, density) or, under water, (colour, density, True): colour then follows the view height and materials get caustics
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.t.nodes.new("ShaderNodeOutputMaterial")
    def n(s,k,**i):
        x=s.t.nodes.new("ShaderNode"+k)
        for a,v in i.items():
            if a in x.inputs: x.inputs[a].default_value=v
            else: setattr(x,a,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def math(s,op,a,b=None):
        m=s.n("Math"); m.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): m.inputs[i].default_value=v
            else: s.l(v,m.inputs[i])
        return m.outputs[0]
    def mix(s,f,a,b,mode="MIX"):
        """colour mix; f, a, b are sockets or constants"""
        m=s.n("Mix"); m.data_type="RGBA"; m.blend_type=mode
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)): m.inputs[i].default_value=v
            elif isinstance(v,tuple): m.inputs[i].default_value=(*v[:3],1)
            else: s.l(v,m.inputs[i])
        return m.outputs[2]
    def rng(s,v,a,b,c=0.,d=1.,smooth=True):
        """remap a..b to c..d, clamped"""
        m=s.n("MapRange"); m.interpolation_type="SMOOTHSTEP" if smooth else "LINEAR"; s.l(v,m.inputs[0])
        for i,q in enumerate((a,b,c,d)): m.inputs[i+1].default_value=q
        return m.outputs[0]
    def noise(s,v,scale,detail=4.,rough=.5,dist=0.,color=False,flat=False,live=False):
        """fractal noise, about `scale` features per unit. Reads a baked seamless tile (box projected, or straight down if flat): some 20 times cheaper than the noise node inside bumps. live=True: the real node"""
        if live or detail<1.5 or color:
            x=s.n("TexNoise",Scale=scale,Detail=detail,Roughness=rough,Distortion=dist); s.l(v,x.inputs["Vector"]); return x.outputs[1 if color else 0]
        s.k=getattr(s,"k",0)+1; h=random.Random(s.k*7+int(scale*10)); mp=s.n("Mapping"); s.l(v,mp.inputs[0]); mp.inputs["Scale"].default_value=[scale/8]*3; mp.inputs["Location"].default_value=[h.random() for _ in range(3)]
        if flat: mp.inputs["Rotation"].default_value=(0,0,s.k*.9)
        im=s.n("TexImage"); im.image=tile("rough" if rough>.58 else "soft"); im.projection="FLAT" if flat else "BOX"; im.projection_blend=.35; s.l(mp.outputs[0],im.inputs[0]); c=s.n("SeparateColor"); s.l(im.outputs[0],c.inputs[0]); return c.outputs[s.k%3]
    def img(s,v,name,size,rot=0.):
        """channels of a baked tile, `size` units wide, seen from above"""
        im=s.n("TexImage"); im.image=tile(name); s.l(s.map(v,[1/size]*3,(0,0,rot)),im.inputs[0]); c=s.n("SeparateColor"); s.l(im.outputs[0],c.inputs[0]); return c.outputs
    def map(s,v,scale=(1,1,1),rot=(0,0,0),label=""):
        x=s.n("Mapping"); x.label=label; x.inputs["Scale"].default_value=scale; x.inputs["Rotation"].default_value=rot; s.l(v,x.inputs[0]); return x.outputs[0]
    def bump(s,h,dist,strength=1.,prev=None):
        x=s.n("Bump",Distance=dist)
        if isinstance(strength,(int,float)): x.inputs["Strength"].default_value=strength
        else: s.l(strength,x.inputs["Strength"])
        s.l(h,x.inputs["Height"])
        if prev is not None: s.l(prev,x.inputs["Normal"])
        return x.outputs[0]
    def dot(s,v,w):
        x=s.n("VectorMath"); x.operation="DOT_PRODUCT"; s.l(v,x.inputs[0])
        if isinstance(w,(tuple,Vector)): x.inputs[1].default_value=w
        else: s.l(w,x.inputs[1])
        return x.outputs["Value"]
    def far(s,a,b):
        """1 near the camera, 0 beyond b: fades detail that would alias and flicker"""
        return s.rng(s.n("CameraData").outputs["View Distance"],a,b,1.,0.)
    def caustic(s,col,amt=1.):
        """multiply an albedo by the refracted sun pattern, projected along the sun. Kept in the albedo so the denoiser sees it noise free"""
        if not (FOG and len(FOG)>2 and CAUS): return col
        g=s.n("NewGeometry"); sx,sy=CAUS["slope"]; L=CAUS["L"]; o=[]
        for an,sc in ((0.,1.),(2.2,.61)):
            c,d=math.cos(an)*sc/L,math.sin(an)*sc/L; cb=s.n("CombineXYZ")
            s.l(s.dot(g.outputs["Position"],(c,d,-(c*sx+d*sy))),cb.inputs[0]); s.l(s.dot(g.outputs["Position"],(-d,c,-(-d*sx+c*sy))),cb.inputs[1])
            im=s.n("TexImage"); im.image=CAUS["img"]; s.l(cb.outputs[0],im.inputs[0]); o.append(im.outputs[0])
        c=s.math("MULTIPLY",s.math("ADD",s.math("MULTIPLY",o[0],.6),s.math("MULTIPLY",o[1],.4)),1.02)
        up=s.rng(s.dot(g.outputs["Normal"],CAUS["dir"]),-.1,.55); w=s.math("MULTIPLY",s.math("MULTIPLY",s.far(7.,24.),up),amt)
        f=s.math("ADD",s.math("MULTIPLY",s.math("SUBTRACT",s.math("ADD",c,.16),1.),w),1.); cc=s.n("CombineColor"); [s.l(f,cc.inputs[i]) for i in range(3)]
        return s.mix(1.,col,cc.outputs[0],"MULTIPLY")
    def lite(s,sh,col,metal=0.,rough=.7):
        """full shader for the camera, plain colour for bounced rays: Cycles then skips the textures there"""
        q=s.n("BsdfPrincipled",Metallic=metal,Roughness=rough); q.name="lite"; q.inputs["Base Color"].default_value=(*col,1); mx=s.n("MixShader"); s.l(s.n("LightPath").outputs["Is Camera Ray"],mx.inputs[0]); s.l(q.outputs[0],mx.inputs[1]); s.l(sh,mx.inputs[2]); return mx.outputs[0]
    def end(s,sh,fog=True):
        if FOG and fog:
            c,d=FOG[:2]; x=s.math("MULTIPLY",s.n("CameraData").outputs["View Distance"],d); wet=len(FOG)>2
            if wet: x=s.math("POWER",x,1.45)     # clear water close by, thick far away
            f=s.math("SUBTRACT",1.0,s.math("EXPONENT",s.math("MULTIPLY",x,-1.)))
            lp=s.n("LightPath"); f=s.math("MULTIPLY",f,lp.outputs["Is Camera Ray"])
            e=s.n("Emission",Color=(*c,1),Strength=1.)
            if wet: s.l(waterramp(s.t,s.math("MULTIPLY",s.dot(s.n("NewGeometry").outputs["Incoming"],(0,0,1)),-1.)),e.inputs[0])
            mx=s.n("MixShader"); s.l(f,mx.inputs[0]); s.l(sh,mx.inputs[1]); s.l(e.outputs[0],mx.inputs[2]); sh=mx.outputs[0]
            if not any(n.type=="EMISSION" and n!=e for n in s.t.nodes): s.m.cycles.emission_sampling="NONE"   # fog is not a lamp
        s.l(sh,s.out.inputs[0]); return s.m
_TL={}
def _fbm(g,n,lo,slope):
    """seamless fractal field, mean .5, about the contrast of the noise node"""
    k=np.hypot(np.fft.fftfreq(n,1/n)[:,None],np.fft.rfftfreq(n,1/n)[None,:]); a=np.where(k>0,1/np.maximum(k,1)**slope,0)*(1-np.exp(-(k/lo)**4)); f=np.fft.irfft2(a*np.exp(2j*np.pi*g.uniform(size=a.shape)),s=(n,n)); return .5+.105*(f-f.mean())/f.std()
def tile(name):
    """baked procedural textures, computed once per run and never read from disk"""
    if name in bpy.data.images: return bpy.data.images[name]
    if name not in _TL:
        g=np.random.RandomState(len(name)*13+1); n=1024; y,x=np.meshgrid(np.arange(n)/n,np.arange(n)/n,indexing="ij")
        if name=="soft": c=[_fbm(g,n,7,2.1) for _ in range(3)]
        elif name=="rough": c=[_fbm(g,n,7,1.62) for _ in range(3)]
        elif name=="ripple":   # current ripples: sharp crests, wide troughs, lines that fork and fade
            wa=(_fbm(g,n,2,2.6)-.5)*9; am=np.clip((_fbm(g,n,3,2.6)-.36)/.26,.10,1); p=2*np.pi*27*y+wa*1.5+.9*np.sin(2*np.pi*2*x+wa); w=(.5+.5*np.sin(p+.45*np.sin(p)))**1.6; c=[w*am,am,_fbm(g,n,3,1.9)]
        else:                  # grains: tone of each grain, light and dark specks
            t=g.normal(size=(n,n)); k2=np.fft.fftfreq(n)[:,None]**2+np.fft.rfftfreq(n)[None,:]**2; bl=lambda f,s: np.fft.irfft2(np.fft.rfft2(f)*np.exp(-k2*2*np.pi**2*s*s),s=(n,n)); t=bl(t,1.0); t=t/t.std(); sp=[]
            for m in (900,800):
                o=np.zeros((n,n))
                for s in (1.4,2.2,3.4): q=np.zeros((n,n)); q[g.randint(0,n,m//3),g.randint(0,n,m//3)]=1; o=np.maximum(o,np.clip(bl(q,s)*2*np.pi*s*s*1.9-.55,0,1)*1.8)
                sp.append(np.clip(o,0,1))
            c=[.5+.17*t,*sp]
        _TL[name]=np.dstack([*c,np.ones((n,n))]).astype(np.float32)
    im=bpy.data.images.new(name,1024,1024,float_buffer=True,is_data=True); im.pixels.foreach_set(_TL[name].ravel()); im.update(); return im
def waterramp(tree,z):
    """water colour by view height: dark towards the bed, light towards the surface. Used by the backdrop and by the fog, so they meet without a seam"""
    m=tree.nodes.new("ShaderNodeMapRange"); m.inputs[1].default_value=-1; m.inputs[2].default_value=1; tree.links.new(z,m.inputs[0])
    r=tree.nodes.new("ShaderNodeValToRGB"); tree.links.new(m.outputs[0],r.inputs[0]); E=r.color_ramp.elements; r.color_ramp.interpolation="B_SPLINE"
    E[0].position=.30; E[0].color=(.004,.036,.060,1); E[1].position=1.; E[1].color=(.075,.40,.50,1)
    for p,c in ((.47,(.006,.062,.105)),(.56,(.010,.098,.155)),(.72,(.022,.19,.27))): e=E.new(p); e.color=(*c,1)
    return r.outputs[0]
def pbr(name,col,rough=.5,metal=0.,noise_amt=.25,scale=6.,bump=.15,bscale=40.,coat=0.,dirt=None,trans=0.,sheen=0.,aniso=None):
    """layered surface: colour patches and fine speckle, roughness broken up on its own scale, medium and fine relief, worn edges, grime in hollows, hairline scratches on metal"""
    k=N(name); b=k.n("BsdfPrincipled"); I=b.inputs; I["Metallic"].default_value=metal; I["Coat Weight"].default_value=coat; I["Coat Roughness"].default_value=.08; I["Transmission Weight"].default_value=trans; I["Sheen Weight"].default_value=sheen; I["IOR"].default_value=1.5
    tc=k.n("TexCoord").outputs["Object"]; v=k.map(tc,aniso or (1,1,1)); d=dirt or tuple(c*(1-noise_amt*1.6) for c in col); pt=k.n("NewGeometry").outputs["Pointiness"]; prev=None
    if noise_amt>0 or dirt:
        big=k.noise(v,scale,6.,.55,.35); fine=k.noise(v,scale*7.3,3.,.6)
        f=k.rng(k.math("ADD",k.math("MULTIPLY",big,.78),k.math("MULTIPLY",fine,.22)),.37,.62); c=k.mix(f,d,col)
        c=k.mix(k.rng(pt,.44,.49,.55,0.),c,tuple(x*.45 for x in d)); edge=k.math("MULTIPLY",k.rng(pt,.515,.57),k.rng(fine,.35,.6,.25,1.))
        c=k.mix(k.math("MULTIPLY",edge,.55 if metal>.5 else .22),c,tuple(min(1,x*1.25+.06) for x in col))
        r2=k.noise(v,scale*2.7,5.,.65,.2); ro=k.math("ADD",k.rng(f,0,1,rough+.13,rough-.05,False),k.rng(r2,.3,.7,-.09,.11))
    else: c=None; ro=None
    if metal>.5 and ro is not None:
        for i,(rot,sc) in enumerate((((.2,.5,.35),(1.1,26,26)),((.9,-.35,-.8),(24,1.3,24)))):   # contours of stretched noise = long hairlines
            n=k.noise(k.map(tc,sc,rot),1.6*max(1,scale/5),1.); ln=k.math("MULTIPLY",k.rng(k.math("ABSOLUTE",k.math("SUBTRACT",n,.5)),0.,.012,1.,0.),k.rng(r2,.48,.62)); ro=k.math("ADD",ro,k.math("MULTIPLY",ln,.16)); c=k.mix(k.math("MULTIPLY",ln,.28),c,tuple(min(1,x*1.15+.05) for x in col))
    if ro is not None: k.l(k.math("MINIMUM",k.math("MAXIMUM",ro,.04),1.),I["Roughness"]); k.l(k.caustic(c),I["Base Color"])
    else: I["Base Color"].default_value=(*col,1); I["Roughness"].default_value=max(.03,rough)
    if bump>0:
        near=k.far(3.,14.); prev=k.bump(k.math("ADD",k.math("MULTIPLY",k.noise(v,bscale*.28,4.,.55),.018*min(1,bump*.8)),k.math("MULTIPLY",k.noise(v,bscale,4.,.6),k.math("MULTIPLY",near,.0075*min(1,bump*1.6)))),1.); k.l(prev,I["Normal"])
        if coat: k.l(prev,I["Coat Normal"])
    return k.end(k.lite(b.outputs[0],tuple(.65*x+.35*y for x,y in zip(col,d)),metal,rough) if FOG and trans==0 and c is not None else b.outputs[0])
def emis(name,col,s,fog=False):
    k=N(name); e=k.n("Emission",Color=(*col,1),Strength=s); m=k.end(e.outputs[0],fog); m["e"]=1; return m
def setE(m,s):
    for x in m.node_tree.nodes:
        if x.type=="EMISSION" and not x.inputs[1].is_linked: x.inputs[1].default_value=s; return
def halo(name,col,s,pw=4.5):
    """soft additive glow sphere: brightest where the view ray crosses the middle"""
    k=N(name); lw=k.n("LayerWeight",Blend=.5); f=k.math("POWER",k.math("SUBTRACT",1.,lw.outputs["Facing"]),pw); v=k.n("Value"); v.outputs[0].default_value=s; v.label="S"
    e=k.n("Emission",Color=(*col,1)); k.l(k.math("MULTIPLY",f,v.outputs[0]),e.inputs[1]); tr=k.n("BsdfTransparent"); a=k.n("AddShader"); k.l(e.outputs[0],a.inputs[0]); k.l(tr.outputs[0],a.inputs[1])
    # only visible to camera, so it adds no noise
    lp=k.n("LightPath"); mx=k.n("MixShader"); tr2=k.n("BsdfTransparent"); k.l(lp.outputs["Is Camera Ray"],mx.inputs[0]); k.l(tr2.outputs[0],mx.inputs[1]); k.l(a.outputs[0],mx.inputs[2]); k.m.cycles.emission_sampling="NONE"; return k.end(mx.outputs[0],False)
def setH(m,s):
    for x in m.node_tree.nodes:
        if x.label=="S": x.outputs[0].default_value=s
# ------------------------------------------------ geometry
def sphere(r,loc=(0,0,0),mat=None,seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=seg,ring_count=seg//2); o=bpy.context.object; smooth(o)
    if mat: o.data.materials.append(mat)
    return o
def cyl(r,l,loc=(0,0,0),axis="X",mat=None,seg=64,r2=None,bevel=0.,cap=True):
    bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r if r2 is None else r2,depth=l,location=loc,vertices=seg,end_fill_type="NGON" if cap else "NOTHING"); o=bpy.context.object
    o.rotation_euler={"X":(0,math.pi/2,0),"Y":(math.pi/2,0,0),"Z":(0,0,0)}[axis]; bpy.ops.object.transform_apply(location=False,rotation=True)
    if bevel: m=o.modifiers.new("b","BEVEL"); m.width=bevel; m.segments=3; m.limit_method="ANGLE"
    bpy.ops.object.shade_auto_smooth(angle=math.radians(40)) if hasattr(bpy.ops.object,"shade_auto_smooth") else smooth(o)
    if mat: o.data.materials.append(mat)
    return o
def pipe(ro,ri,x0,x1,mat,inner=None,seg=96,bevel=.012):
    """hollow tube along X with bevelled rims (lathe)"""
    prof=[(x0,ri),(x0,ro),(x1-bevel,ro),(x1,ro-bevel),(x1,ri+bevel),(x1-bevel,ri)]; v=[];f=[]
    for i in range(seg):
        a=i/seg*2*math.pi; v+=[(x,r*math.cos(a),r*math.sin(a)) for x,r in prof]
    n=len(prof)
    for i in range(seg):
        for j in range(n):
            f.append((i*n+j,i*n+(j+1)%n,((i+1)%seg)*n+(j+1)%n,((i+1)%seg)*n+j))
    me=bpy.data.meshes.new("pipe"); me.from_pydata(v,[],f); me.update(); o=link("pipe",me); o.data.materials.append(mat); bpy.context.view_layer.objects.active=o
    for p in me.polygons: p.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(35)); return o
def curve(pts,r,mat,res=6,cyc=False,name="c"):
    cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True; sp=cu.splines.new("POLY"); sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts): p.co=(*q,1)
    sp.use_smooth=True; sp.use_cyclic_u=cyc; o=link(name,cu); cu.materials.append(mat); return o
def setpts(o,pts):
    for p,q in zip(o.data.splines[0].points,pts): p.co=(*q,1)
def area(loc,tgt,size,e,col=(1,1,1),sy=None):
    d=bpy.data.lights.new("a","AREA"); d.energy=e; d.size=size; d.color=col
    if sy: d.shape="RECTANGLE"; d.size_y=sy
    o=link("a",d); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
def point(loc,e,col,r=.1): d=bpy.data.lights.new("p","POINT"); d.energy=e; d.color=col; d.shadow_soft_size=r; o=link("p",d); o.location=loc; return o
def sunl(rot,e,col,ang=.02): d=bpy.data.lights.new("s","SUN"); d.energy=e; d.color=col; d.angle=ang; o=link("s",d); o.rotation_euler=rot; return o
CY=(.12,.75,1.)
# ------------------------------------------------ sea bed kit
SEA=(.006,.065,.115)
def bedh(x,y): return .10*noise.noise((x*.35,y*.35,3))+.5*noise.noise((x*.09,y*.09,9))+.018*math.sin((y+.35*math.sin(x*.8)+.6*noise.noise((x*.5,y*.5,1)))*11)*(.5+noise.noise((x*.3,y*.3,5)))
def cabz(x): return .30*math.sin(x*.3)
CR=.12
def cabpt(x): y=cabz(x); return Vector((x,y,.5*noise.noise((x*.09,y*.09,9))+.10*noise.noise((x*.35,y*.35,3))+CR*.75))
SPPK=.7   # sea and sea-bed shots: textures live in the albedo pass, so fewer samples give the same picture for the old render time
SUNROT=(math.radians(24),math.radians(-16),0)
def _caustic_init(L=4.6,n=384):
    """physically based caustics: a wavy surface refracts a grid of photons that is splatted on the bed. One tile, repeats without a seam"""
    from mathutils import Euler
    d=Euler(SUNROT).to_matrix()@Vector((0,0,1)); im=bpy.data.images.new("cau",n,n,float_buffer=True,is_data=True); g=np.random.RandomState(7); M=n*2; kx=np.fft.fftfreq(M,1/M); ky=np.arange(M//2+1); KX,KY=np.meshgrid(kx,ky,indexing="ij"); K=np.hypot(KX,KY)*2*math.pi/L
    kp=2*math.pi/.95; A=np.where(K>0,np.exp(-(np.log(np.maximum(K,1e-6)/kp)/.52)**2),0)*(np.abs(KX)<M//3)*(KY<M//3); c=A*(g.normal(size=A.shape)+1j*g.normal(size=A.shape))
    c/=np.sqrt(2*np.sum(np.abs(c*K*K)**2))+1e-9         # unit rms curvature, so depth sets how far past focus we are
    CAUS.update(img=im,L=L,dir=d,slope=(d.x/d.z,d.y/d.z),n=n,M=M,c=c,KX=KX*2*math.pi/L,KY=KY*2*math.pi/L,w=np.sqrt(9.8*K)*.42,ph=g.uniform(0,6.283,A.shape))
def _caustic(t):
    C=CAUS; n,M,L=C["n"],C["M"],C["L"]; h=C["c"]*np.exp(1j*(C["w"]*t))*M*M; dep=1.05
    gx=np.fft.irfft2(1j*C["KX"]*h,s=(M,M))*dep; gy=np.fft.irfft2(1j*C["KY"]*h,s=(M,M))*dep; q=np.arange(M)/M*n; s=n/L
    X=(q[:,None]+gx*s).ravel(); Y=(q[None,:]+gy*s).ravel(); ix=np.floor(X).astype(np.int64); iy=np.floor(Y).astype(np.int64); fx=X-ix; fy=Y-iy; o=np.zeros(n*n)
    for a,wa in ((0,1-fx),(1,fx)):
        for b,wb in ((0,1-fy),(1,fy)): o+=np.bincount(((ix+a)%n)*n+(iy+b)%n,wa*wb,n*n)
    o=o.reshape(n,n)*(n*n/M/M); F=np.fft.rfft2(o); k2=np.fft.fftfreq(n)[:,None]**2+np.fft.rfftfreq(n)[None,:]**2; o=np.fft.irfft2(F*(.62*np.exp(-k2*2*math.pi**2*1.3**2)+.38*np.exp(-k2*2*math.pi**2*7.**2)),s=(n,n))
    o=np.minimum(np.maximum(o,0),1e9); o=4.2*o/(o+3.2); px=np.ones((n,n,4),np.float32); px[...,:3]=o.T[...,None]; C["img"].pixels.foreach_set(px.ravel()); C["img"].update()
SAND=((.19,.152,.108),(.45,.375,.265))
def _sandmat():
    k=N("sand"); p=k.n("BsdfPrincipled",Roughness=.93); p.inputs["Specular IOR Level"].default_value=.22; tc=k.n("TexCoord").outputs["Object"]; near=k.far(3.5,13.); mid=k.far(8.,30.)
    rp=k.img(tc,"ripple",4.7,.10); gn=k.img(tc,"grain",1.15,.5); n2=k.noise(tc,7.,5.,.65,flat=True); n1=k.noise(tc,.8,6.,.5,flat=True); wave=rp[0]; c=k.mix(k.rng(k.math("ADD",k.math("MULTIPLY",n1,.72),k.math("MULTIPLY",n2,.28)),.38,.62),*SAND)
    c=k.mix(k.math("MULTIPLY",k.math("MULTIPLY",k.rng(wave,.0,.30,.46,0.),k.rng(rp[1],.25,.8)),mid),c,(.105,.085,.062))      # dark detritus settles in the troughs
    c=k.mix(near,c,k.mix(1.,c,k.mix(gn[0],(.52,.51,.50),(1.48,1.49,1.50)),"MULTIPLY")); c=k.mix(k.math("MULTIPLY",gn[1],k.math("MULTIPLY",near,.45)),c,(.66,.60,.52)); c=k.mix(k.math("MULTIPLY",gn[2],k.math("MULTIPLY",near,.85)),c,(.05,.045,.04))
    k.l(k.caustic(c),p.inputs["Base Color"]); h=k.math("ADD",k.math("MULTIPLY",wave,k.math("MULTIPLY",mid,.024)),k.math("ADD",k.math("MULTIPLY",n2,k.math("MULTIPLY",mid,.040)),k.math("MULTIPLY",k.math("ADD",gn[0],gn[1]),k.math("MULTIPLY",near,.0022)))); k.l(k.bump(h,1.),p.inputs["Normal"])
    d=k.n("BsdfDiffuse",Color=(.26,.22,.165,1)); mx=k.n("MixShader"); k.l(k.n("LightPath").outputs["Is Camera Ray"],mx.inputs[0]); k.l(d.outputs[0],mx.inputs[1]); k.l(p.outputs[0],mx.inputs[2]); return k.end(mx.outputs[0])     # bounced light needs no detail
def _rockmat():
    k=N("rock"); p=k.n("BsdfPrincipled",Roughness=.88); p.inputs["Specular IOR Level"].default_value=.3; g=k.n("NewGeometry"); va=k.n("VectorMath"); va.operation="MULTIPLY_ADD"; k.l(k.n("TexCoord").outputs["Object"],va.inputs[0]); va.inputs[1].default_value=(.6,.6,.45); k.l(k.n("ObjectInfo").outputs["Location"],va.inputs[2]); P=va.outputs[0]; near=k.far(5.,18.)
    n1=k.noise(P,1.7,7.,.62,.6); n2=k.noise(P,9.,6.,.68); c=k.mix(k.rng(n1,.36,.64),(.045,.044,.040),(.155,.140,.118)); c=k.mix(k.rng(n2,.40,.70,0,.55),c,(.23,.21,.18))
    st_=k.noise(k.map(P,(.6,.6,7.),(.25,.18,0)),1.3,3.); c=k.mix(k.rng(st_,.50,.62,0,.45),c,(.036,.034,.032))
    c=k.mix(k.math("MULTIPLY",k.rng(k.noise(P,3.1,4.,.6),.56,.66),.55),c,(.16,.055,.060)); c=k.mix(k.math("MULTIPLY",k.rng(k.noise(k.map(P,(1,1,1),(1,0,0)),4.3,4.,.6),.57,.68),.6),c,(.055,.085,.040))   # crusts of coralline and green algae
    c=k.mix(k.rng(g.outputs["Pointiness"],.40,.49,.7,0.),c,(.018,.020,.018)); c=k.mix(k.rng(g.outputs["Pointiness"],.52,.62,0,.35),c,(.30,.275,.235))
    b=k.bump(k.math("ADD",k.math("ADD",k.math("MULTIPLY",n1,.07),k.math("MULTIPLY",n2,.028)),k.math("MULTIPLY",k.noise(P,44.,4.,.7),k.math("MULTIPLY",near,.006))),1.)
    nz=k.n("SeparateXYZ"); k.l(b,nz.inputs[0]); silt=k.rng(k.math("ADD",nz.outputs[2],k.math("MULTIPLY",k.math("SUBTRACT",n2,.5),.75)),.55,.86); c=k.mix(k.math("MULTIPLY",silt,.86),c,k.mix(n1,(.20,.17,.13),(.36,.31,.235)))
    k.l(k.caustic(c),p.inputs["Base Color"]); k.l(b,p.inputs["Normal"]); return k.end(k.lite(p.outputs[0],(.15,.135,.11)))
def _leafmat(name,root,tip,tl=.45):
    k=N(name); uv=k.n("TexCoord").outputs["UV"]; sp=k.n("SeparateXYZ"); k.l(uv,sp.inputs[0]); rn=k.n("NewGeometry").outputs["Random Per Island"]; c=k.mix(sp.outputs[0],root,tip); c=k.mix(k.math("MULTIPLY",rn,.55),c,tuple(x*.45 for x in tip)); c=k.mix(k.math("MULTIPLY",k.rng(k.noise(k.n("TexCoord").outputs["Object"],19.,3.),.55,.7),.4),c,(.16,.13,.08))
    c=k.caustic(c,.7); a=k.n("BsdfPrincipled",Roughness=.5); k.l(c,a.inputs["Base Color"]); t=k.n("BsdfTranslucent"); k.l(c,t.inputs[0]); m=k.n("MixShader"); m.inputs[0].default_value=tl; k.l(a.outputs[0],m.inputs[1]); k.l(t.outputs[0],m.inputs[2]); return k.end(m.outputs[0])
def _merged(name,V,F,mat,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata(V.reshape(-1,3).tolist(),[],F.tolist()); me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    if uv is not None: u=me.uv_layers.new(); ix=np.zeros(len(me.loops),np.int32); me.loops.foreach_get("vertex_index",ix); u.data.foreach_set("uv",uv.reshape(-1,2)[ix].astype(np.float32).ravel())
    o=link(name,me); me.materials.append(mat); return o
def _grass(G,t):
    """blades bend with a slow swell that travels over the bed"""
    q=np.linspace(0,1,G["n"])[None,:]; x,y,z,h,a,L,w,ph=[c[:,None] for c in G["p"].T]; sw=.10*np.sin(t*1.25+x*.7+y*.4+ph*.5)+.035*np.sin(t*2.9+ph*3.1); r=(L+h*sw)*q**1.7; r2=h*.05*np.sin(t*1.7+ph+q*3.)*q
    cx=x+np.cos(a)*L*q**1.7+h*sw*q**1.7+r2; cy=y+np.sin(a)*L*q**1.7+.4*h*sw*q**1.7; cz=z+h*q*(1-.22*np.abs(r)/h); wd=w*np.sin(np.pi*np.clip(.16+.84*q,0,1))**.6*(1-q**6*.9); tw=a+1.57+ph*.25+q*1.1
    dx,dy=np.cos(tw)*wd,np.sin(tw)*wd; return np.stack([np.stack([cx-dx,cy-dy,cz],-1),np.stack([cx+dx,cy+dy,cz],-1)],2)
def seabed(density=.075,suns=3.2):
    global FOG; FOG=(SEA,density,True); world(SEA,1.); S.world.cycles.sampling_method="NONE"; S.cycles.samples=max(4,round(SPP*SPPK)); _caustic_init(); _caustic(0)
    # backdrop follows the same water colour as the fog; other rays see soft light from above
    b=S.world.node_tree; add=b.nodes.new; tc=add("ShaderNodeTexCoord"); sp=add("ShaderNodeSeparateXYZ"); b.links.new(tc.outputs["Generated"],sp.inputs[0]); b.links.new(waterramp(b,sp.outputs[2]),b.nodes["Background"].inputs[0])
    lp=add("ShaderNodeLightPath"); bg2=add("ShaderNodeBackground"); mr=add("ShaderNodeMapRange"); mr.inputs[1].default_value=-.3; mr.inputs[2].default_value=.95; b.links.new(sp.outputs[2],mr.inputs[0]); rr=add("ShaderNodeValToRGB"); b.links.new(mr.outputs[0],rr.inputs[0]); rr.color_ramp.elements[0].color=(.012,.050,.070,1); rr.color_ramp.elements[1].color=(.095,.42,.60,1); b.links.new(rr.outputs[0],bg2.inputs[0]); bg2.inputs[1].default_value=.72; mx=add("ShaderNodeMixShader")
    b.links.new(lp.outputs["Is Camera Ray"],mx.inputs[0]); b.links.new(bg2.outputs[0],mx.inputs[1]); b.links.new(b.nodes["Background"].outputs[0],mx.inputs[2]); b.links.new(mx.outputs[0],b.nodes["World Output"].inputs[0])
    sunl(SUNROT,suns*1.25,(.66,.92,1.),.05)
    # where the rocks are (needed first: sand piles up against them)
    R=random.Random(4); RK=[]
    for i in range(38):
        x=R.uniform(-14,14); y=R.uniform(-3,20); s=R.uniform(.12,.5)*(1+max(0,y)*.09)
        if abs(y-cabz(x))<.5+s: continue
        sd=R.uniform(0,99); RK.append((x,y,s,sd,(s*R.uniform(.9,1.6),s*R.uniform(.8,1.3),s*R.uniform(.5,.85)),R.uniform(0,6)))
    # sand
    nx,ny=380,320; X,Y=40.,36.; ws=(np.linspace(0,1,ny)**1.7)*Y-6; us=np.linspace(-1,1,nx); xs=X/2*np.abs(us)**1.35*np.sign(us); XX,YY=np.meshgrid(xs,ws); Z=np.array([bedh(x,y) for y in ws for x in xs]).reshape(ny,nx)
    Z+=.05*np.exp(-((np.abs(YY-.30*np.sin(XX*.3))-.2)/.12)**2)
    for x,y,s,_,sc,_ in RK: d=np.hypot(XX-x,YY-y)/(.5*(sc[0]+sc[1])); keep=np.clip((np.abs(YY-.30*np.sin(XX*.3))-.35)/.4,0,1); Z+=s*keep*(.20*np.exp(-((d-.95)/.38)**2)-.05*np.exp(-((d-1.9)/.4)**2))
    ix=np.arange(nx*ny).reshape(ny,nx); o=_merged("bed",np.stack([XX,YY,Z],-1),np.stack([ix[:-1,:-1],ix[:-1,1:],ix[1:,1:],ix[1:,:-1]],-1).reshape(-1,4),_sandmat()); S["cau"]=1; o["cau"]=1
    # rocks: big shape, ridges, then pits
    rk=_rockmat()
    for x,y,s,sd,sc,rz in RK:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5 if y<6 else 4,radius=1,location=(x,y,bedh(x,y)+s*.10)); q=bpy.context.object
        for w in q.data.vertices:
            n=w.co.normalized(); a=n*1.25+Vector((sd,0,0)); f=1+.40*noise.noise(a)+.24*(.5-abs(noise.noise(n*2.3+Vector((0,sd,0)))))*1.4+.09*(.4-abs(noise.noise(n*5.5+Vector((0,0,sd)))))+.03*noise.noise(n*14+Vector((sd,sd,0)))
            f=f*.75+.25*round(f*7)/7; w.co=n*f
        smooth(q); q.scale=sc; q.rotation_euler=(0,0,rz); q.data.materials.append(rk)
    # pebbles and broken shell, merged into one mesh each
    g=np.random.RandomState(11); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); q=bpy.context.object; bv=np.array([v.co for v in q.data.vertices]); bf=np.array([p.vertices for p in q.data.polygons]); bpy.data.objects.remove(q)
    def spots(n,y0,y1):
        o=[]
        while len(o)<n:
            if g.rand()<.62 and RK: x,y,s,*_=RK[g.randint(len(RK))]; a=g.uniform(0,6.28); d=s*(1.1+abs(g.normal())*.8); x+=d*math.cos(a); y+=d*math.sin(a)
            else: x,y=g.uniform(-9,9),y0+(y1-y0)*g.rand()**1.5
            if abs(y-cabz(x))>.17 and y>-4.6: o.append((x,y,bedh(x,y)))
        return np.array(o)
    def rotz(V,a): c,s_=np.cos(a)[:,None],np.sin(a)[:,None]; return np.stack([V[...,0]*c-V[...,1]*s_,V[...,0]*s_+V[...,1]*c,V[...,2]],-1)
    n=1500; C=spots(n,-4.2,8); r=np.clip(np.exp(g.normal(-4.35,.50,n)),.006,.055); sh=np.stack([g.uniform(.9,1.5,n),g.uniform(.7,1.1,n),g.uniform(.4,.75,n)],-1); V=bv[None]*(1+.16*np.sin(bv[None]@np.array([2.1,1.7,2.9])+g.uniform(0,6,n)[:,None])[...,None]); V=rotz(V*sh[:,None]*r[:,None,None],g.uniform(0,6.28,n))+C[:,None]+np.array([0,0,1])*(r*.15)[:,None,None]
    k=N("peb"); p=k.n("BsdfPrincipled",Roughness=.7); rn=k.n("NewGeometry").outputs["Random Per Island"]; cr=k.n("ValToRGB"); cr.color_ramp.interpolation="CONSTANT"; k.l(rn,cr.inputs[0]); E=cr.color_ramp.elements; E[0].color=(.10,.092,.082,1); E[1].position=.86; E[1].color=(.50,.46,.40,1)
    for a_,c_ in ((.25,(.22,.185,.14)),(.5,(.06,.057,.055)),(.68,(.25,.16,.11))): e=E.new(a_); e.color=(*c_,1)
    tcc=k.n("TexCoord").outputs["Object"]; k.l(k.caustic(k.mix(k.rng(k.noise(tcc,48.,3.),.4,.65,0,.5),cr.outputs[0],(.30,.26,.20))),p.inputs["Base Color"]); _merged("peb",V,(bf[None]+np.arange(n)[:,None,None]*len(bv)).reshape(-1,3),k.end(p.outputs[0]))
    n=80; C=spots(n,-4.,5); nu,nv=15,6; th=np.linspace(-1.15,1.15,nu)[None]; rr_=np.linspace(.06,1,nv)[:,None]; rib=1+.05*np.cos(th*20); SV=np.stack([rr_*np.sin(th)*rib,rr_*np.cos(th)*rib-.5,.42*np.sin(rr_*2.3)*np.cos(th*1.1)*(1+.10*np.cos(th*20))],-1).reshape(-1,3); r=g.uniform(.022,.055,n); V=rotz(SV[None]*r[:,None,None],g.uniform(0,6.28,n))+C[:,None]-np.array([0,0,.004]); ii=np.arange(nu*nv).reshape(nv,nu); sf=np.stack([ii[:-1,:-1],ii[:-1,1:],ii[1:,1:],ii[1:,:-1]],-1).reshape(-1,4)
    _merged("shell",V,(sf[None]+np.arange(n)[:,None,None]*nu*nv).reshape(-1,4),pbr("shell",(.66,.55,.45),.42,0,.35,22.,.2,120.,dirt=(.36,.24,.18)))
    # sea grass: flat translucent blades in meadows, swaying
    # each clump also has an empty key curve: hiding it (shots call clear()) removes the clump at the first bedtick
    bl=[]; keys=[]; cen=[(g.uniform(-8,8),g.uniform(1.6,9)) for _ in range(11)]
    for _ in range(105):
        cx_,cy_=cen[g.randint(len(cen))]; x,y=cx_+g.normal()*.8,cy_+g.normal()*.5
        if y-cabz(x)<.75: continue
        H=g.uniform(.20,.62)
        keys.append((x,y,len(bl)))
        for _ in range(g.randint(7,17)): bx,by=x+g.normal()*.06,y+g.normal()*.06; bl.append((bx,by,bedh(bx,by)-.02,H*g.uniform(.5,1.1),g.uniform(0,6.28),H*g.uniform(.05,.45),g.uniform(.006,.012),g.uniform(0,6.28)))
    GR=dict(p=np.array(bl),n=9); nb=len(bl); ii=np.arange(18).reshape(9,2); gf=np.stack([ii[:-1,0],ii[:-1,1],ii[1:,1],ii[1:,0]],-1); guv=np.broadcast_to(np.stack(np.broadcast_arrays(np.linspace(0,1,9)[:,None],np.array([0.,1.])[None,:]),-1)[None],(nb,9,2,2)); gm=_leafmat("weed",(.030,.050,.020),(.13,.21,.055)); GR["o"]=_merged("weed",_grass(GR,0),(gf[None]+np.arange(nb)[:,None,None]*18).reshape(-1,4),gm,guv)
    GR["keys"]=[(curve([(x,y,-9),(x,y,-9.001)],0.,gm,0,name="wkey"),a,b) for (x,y,a),b in zip(keys,[q[2] for q in keys[1:]]+[nb])]
    # corals: branching colonies and tube sponges, one curve object per colour
    def branch(cu,p,d,L,r,dep,rg):
        pts=[]; q=Vector(p); dr=Vector(d)
        for i in range(5): pts.append((q.copy(),r*(1-.09*i))); dr=(dr+Vector((rg.gauss(0,.10),rg.gauss(0,.10),.05))).normalized(); q+=dr*L/4
        sp_=cu.splines.new("POLY"); sp_.points.add(4); sp_.use_smooth=True
        for a_,(c_,r_) in zip(sp_.points,pts): a_.co=(*c_,1); a_.radius=r_
        if dep:
            for i in range(rg.choice((2,2,3))): v=(dr+Vector((rg.gauss(0,.62),rg.gauss(0,.62),rg.uniform(-.1,.3)))).normalized(); branch(cu,pts[-1][0],v,L*rg.uniform(.6,.9),pts[-1][1]*.86,dep-1,rg)
    rg=random.Random(21); far=[q for q in RK if q[1]>1.2 and q[1]<13]
    for ci,(c1,c2) in enumerate((((.50,.115,.070),(.20,.05,.045)),((.52,.33,.13),(.22,.13,.06)),((.30,.12,.26),(.12,.05,.12)))):
        cm=pbr("coral%d"%ci,c1,.75,0,.4,9.,.7,70.,dirt=c2)
        for _ in range(6):
            x,y,s,*_2=rg.choice(far); a=rg.uniform(3.4,6.0); x+=s*1.25*math.cos(a); y+=s*1.1*math.sin(a)
            if y-cabz(x)<.7: continue
            cu=bpy.data.curves.new("coral","CURVE"); cu.dimensions="3D"; cu.bevel_depth=1.; cu.bevel_resolution=2; cu.use_fill_caps=True; cu.materials.append(cm); link("coral",cu); z=bedh(x,y); sz=rg.uniform(.10,.20)*(1+y*.05)
            if ci==2:
                for _3 in range(rg.randint(4,7)): branch(cu,(x+rg.gauss(0,.07),y+rg.gauss(0,.07),z-.03),(rg.gauss(0,.22),rg.gauss(0,.22),1),sz*rg.uniform(1.,2.2),sz*.19,0,rg)
            else:
                for _3 in range(3): branch(cu,(x,y,z-.03),(rg.gauss(0,.45),rg.gauss(0,.45),1),sz*.8,sz*.13,3,rg)
    # light shafts: faint, soft on every side, each breathing on its own
    k=N("ray"); sp=k.n("SeparateXYZ"); k.l(k.n("TexCoord").outputs["UV"],sp.inputs[0]); sn_=k.math("POWER",k.math("SINE",k.math("MULTIPLY",sp.outputs[0],math.pi)),2.2); up=k.math("MULTIPLY",k.math("POWER",sp.outputs[1],1.25),k.math("MULTIPLY",k.rng(sp.outputs[1],.0,.35),k.rng(sp.outputs[1],.62,1.,1.,0.))); al=k.n("Attribute"); al.attribute_type="OBJECT"; al.attribute_name='["s"]'
    ph=k.math("MULTIPLY",al.outputs["Fac"],90.); st_=k.math("ADD",.5,k.math("MULTIPLY",k.math("MULTIPLY",k.math("SINE",k.math("ADD",k.math("MULTIPLY",sp.outputs[0],8.),ph)),k.math("SINE",k.math("ADD",k.math("MULTIPLY",sp.outputs[0],15.),ph))),.5)); e=k.n("Emission",Color=(.30,.78,1.,1)); k.l(k.math("MULTIPLY",k.math("MULTIPLY",k.math("MULTIPLY",sn_,up),al.outputs["Fac"]),k.rng(st_,.1,.9,.25,1.)),e.inputs[1]); tr=k.n("BsdfTransparent"); ad=k.n("AddShader"); k.l(e.outputs[0],ad.inputs[0]); k.l(tr.outputs[0],ad.inputs[1]); rm=k.end(ad.outputs[0],False); rm.cycles.emission_sampling="NONE"
    rays=[]; R=random.Random(9)
    for i in range(7):
        w=R.uniform(.5,1.7); q=_merged("ray",np.array([(-w*1.3,0,0),(w*1.3,0,0),(w*.6,0,16),(-w*.6,0,16)]),np.array([[0,1,2,3]]),rm,np.array([(0,0),(1,0),(1,1),(0,1)])); q.location=(-7+14*(i+R.random())/7,R.uniform(3.5,12),-.3); q.rotation_euler=(0,.30,0); q["s"]=.05; q["b"]=R.uniform(.09,.16); q.visible_shadow=False; q.visible_diffuse=False; q.visible_glossy=False; rays.append(q)
    # marine snow: soft specks, not dots
    k=N("snow"); lw=k.n("LayerWeight",Blend=.5); e=k.n("Emission",Color=(.50,.80,.90,1),Strength=.55); tr=k.n("BsdfTransparent"); mx=k.n("MixShader"); k.l(k.math("MULTIPLY",k.math("POWER",k.math("SUBTRACT",1.,lw.outputs["Facing"]),1.6),.75),mx.inputs[0]); k.l(tr.outputs[0],mx.inputs[1]); k.l(e.outputs[0],mx.inputs[2]); sn=k.end(mx.outputs[0]); sn.cycles.emission_sampling="NONE"; fl=[]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); base=bpy.context.object; smooth(base); base.data.materials.append(sn); base.hide_render=True
    for i in range(170):
        q=link("f",base.data); q.scale=[.0045+.012*R.random()**2.5]*3; q["p"]=(R.uniform(-4,4),R.uniform(-5,6),R.uniform(0,5)); q["k"]=R.random(); q.visible_shadow=False; q.visible_diffuse=False; fl.append(q)
    return dict(bed=o,fl=fl,rays=rays,grass=GR)
def bedtick(b,t):
    _caustic(t); G=b["grass"]; me=G["o"].data
    for key,i,j in G.pop("keys",()):
        if key.hide_render: G["p"][i:j,2]=-60; G["p"][i:j,6]=0
    me.vertices.foreach_set("co",_grass(G,t).astype(np.float32).ravel()); me.update()
    for q in b["fl"]:
        p=q["p"]; k=q["k"]; q.location=(p[0]+.2*math.sin(t*.4+k*9)+t*.05,p[1]+.15*math.cos(t*.3+k*7),(p[2]-t*(.04+.06*k))%5)
    for i,q in enumerate(b["rays"]): q.rotation_euler[1]=.30+.03*math.sin(t*.5+i*1.7); q["s"]=q["b"]*(.62+.38*math.sin(t*.8+i*2.3)); q.update_tag()
def jacket():
    """wet black polyethylene. Coordinates come from x and the surface direction, so the pattern stays on the cable when it is lifted or pulled."""
    k=N("jacket"); p=k.n("BsdfPrincipled"); I=p.inputs; I["IOR"].default_value=1.5; g=k.n("NewGeometry"); sx=k.n("SeparateXYZ"); k.l(g.outputs["Position"],sx.inputs[0]); sn=k.n("SeparateXYZ"); k.l(g.outputs["Normal"],sn.inputs[0]); cv=k.n("CombineXYZ"); k.l(sx.outputs[0],cv.inputs[0]); [k.l(k.math("MULTIPLY",sn.outputs[i],CR),cv.inputs[i]) for i in (1,2)]; v=cv.outputs[0]; near=k.far(4.,16.)
    n1=k.noise(v,5.,6.,.62,.4); n2=k.noise(v,34.,4.,.65); drag=k.noise(k.map(v,(1.2,16,16)),3.,3.); c=k.mix(k.rng(n1,.35,.65),(.0075,.0085,.010),(.022,.024,.027)); c=k.mix(k.rng(drag,.56,.66,0,.5),c,(.045,.047,.048))
    top=k.math("ADD",sn.outputs[2],k.math("ADD",k.math("MULTIPLY",k.math("SUBTRACT",n1,.5),2.6),k.math("MULTIPLY",k.math("SUBTRACT",n2,.5),1.0))); silt=k.rng(top,.72,1.35,0,.62); foot=k.rng(k.math("ADD",sn.outputs[2],k.math("MULTIPLY",k.math("SUBTRACT",n2,.5),.8)),-.25,-.75,0,.6); dirt=k.math("MAXIMUM",silt,foot); c=k.mix(dirt,c,(.20,.175,.13))
    vo=k.n("TexVoronoi",Scale=30.); k.l(v,vo.inputs["Vector"]); msk=k.math("MULTIPLY",k.rng(k.noise(v,2.3,2.),.60,.68),k.rng(vo.outputs[0],.26,.36,1.,0.)); pit=k.rng(vo.outputs[0],.06,.15); c=k.mix(k.math("MULTIPLY",msk,.7),c,k.mix(pit,(.06,.054,.045),(.17,.155,.125)))
    k.l(k.caustic(c,.8),I["Base Color"]); rgh=k.math("MAXIMUM",k.math("MAXIMUM",k.math("MULTIPLY",dirt,1.45),k.math("MULTIPLY",msk,.8)),k.math("ADD",k.rng(n1,.3,.7,.22,.40),k.rng(drag,.5,.65,0,.14))); k.l(k.math("MINIMUM",rgh,.95),I["Roughness"])
    b=k.bump(k.math("ADD",k.math("ADD",k.math("MULTIPLY",n1,.005),k.math("MULTIPLY",k.math("MULTIPLY",msk,pit),.009)),k.math("MULTIPLY",n2,k.math("MULTIPLY",near,k.math("MULTIPLY",k.math("ADD",.35,dirt),.004)))),1.); k.l(b,I["Normal"])
    return k.end(k.lite(p.outputs[0],(.05,.047,.04)))
class Pulse:
    """packet of light running in the cable: a glowing sleeve, a soft halo and a real light"""
    def __init__(s,n=1,e=12,r=CR,col=CY):
        s.it=[]; s.e=e
        for i in range(n):
            m=emis("pm",col,9); h=halo("ph",col,.38); a=sphere(r*1.07,mat=m,seg=24); a.scale=(3.0,1,1); b=sphere(r*4.6,mat=h,seg=32); b.visible_shadow=False; b.scale=(1.7,1,1); s.it.append((a,b,point((0,0,0),e,col,.12),m,h))
    def put(s,i,p,tan,on=1.):
        a,b,l,m,h=s.it[i]; q=Vector((1,0,0)).rotation_difference(Vector(tan)); 
        for o in (a,b): o.location=p; o.rotation_mode="QUATERNION"; o.rotation_quaternion=q; o.hide_render=on<.02
        l.location=Vector(p)+Vector((0,-.12,.3)); l.data.energy=s.e*on; setE(m,9*on); setH(h,.38*on)
def cabtan(x): return (cabpt(x+.1)-cabpt(x-.1)).normalized()
def cable(x0=-17,x1=17,n=240,r=CR,mat=None): return curve([cabpt(lerp(x0,x1,i/n)) for i in range(n+1)],r,mat or jacket(),8)
# ------------------------------------------------ phone
def rbox(w,h,d,r,mat):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(w,d,h); bpy.ops.object.transform_apply(scale=True)
    me=o.data; import bmesh; bm=bmesh.new(); bm.from_mesh(me); ed=[e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co).normalized().y)>.9]; bmesh.ops.bevel(bm,geom=ed,offset=r,segments=12,affect="EDGES",profile=.5); bm.to_mesh(me); bm.free()
    m=o.modifiers.new("b","BEVEL"); m.width=min(.02,d*.3); m.segments=4; m.limit_method="ANGLE"; m.angle_limit=.9; o.data.materials.append(mat); bpy.ops.object.shade_auto_smooth(angle=.6); return o
def phone(img):
    """front faces -Y. Brushed titanium band, black glass with a thin bezel, side keys, camera plate on the back"""
    e=bpy.data.objects.new("phone",None); S.collection.objects.link(e)
    k=N("ti"); p=k.n("BsdfPrincipled",Metallic=1.); tc=k.n("TexCoord").outputs["Object"]; br=k.noise(k.map(tc,(3,3,90)),1.5,3.,.6); n1=k.noise(tc,7.,4.); c=k.mix(k.rng(n1,.35,.65),(.40,.385,.365),(.52,.50,.475)); c=k.mix(k.rng(k.n("NewGeometry").outputs["Pointiness"],.52,.60,0,.5),c,(.74,.72,.69)); k.l(c,p.inputs["Base Color"]); k.l(k.math("ADD",k.rng(br,.3,.7,.20,.34),k.rng(n1,.3,.7,-.03,.05)),p.inputs["Roughness"]); k.l(k.bump(br,.0001,.25),p.inputs["Normal"]); ti=k.end(p.outputs[0])
    gm=pbr("blk",(.004,.004,.005),.05,0,0,3,0,coat=1); body=rbox(.72,1.5,.08,.1,ti); gl=rbox(.694,1.474,.012,.090,gm); gl.location.y=-.041; bk=rbox(.694,1.474,.010,.090,pbr("back",(.055,.060,.070),.42,0,.12,3.,.03,200.,coat=.25)); bk.location.y=.040; ob=[body,gl,bk]
    for x,z,h in ((.361,.25,.20),(-.361,.38,.07),(-.361,.24,.13),(-.361,.07,.13)): q=rbox(.012,h,.026,.004,ti); q.location=(x,0,z); ob.append(q)
    line=pbr("ant",(.16,.16,.16),.5,0,0,3,0)
    for sx in(-1,1):
        for z in(-.56,.56): q=rbox(.0035,.014,.074,.0005,line); q.location=(sx*.3598,0,z); ob.append(q)
    # camera plate
    cp=rbox(.31,.33,.022,.075,bk.data.materials[0]); cp.location=(.17,.052,.55); ob.append(cp)
    for x,z in ((.10,.62),(.10,.48),(.245,.55)): ob+=[cyl(.056,.022,(x,.068,z),"Y",ti,48,bevel=.004),cyl(.046,.024,(x,.069,z),"Y",gm,48)]
    k=N("scr"); im=k.n("TexImage"); im.image=bpy.data.images.load(img); uv=k.n("TexCoord"); k.l(uv.outputs["UV"],im.inputs[0]); em=k.n("Emission",Strength=1.25); k.l(im.outputs[0],em.inputs[0]); gs=k.n("BsdfGlossy",Roughness=.05); fr=k.n("Fresnel",IOR=1.38); mx=k.n("MixShader"); k.l(k.math("MULTIPLY",fr.outputs[0],0. if FOG else .2),mx.inputs[0]); k.l(em.outputs[0],mx.inputs[1]); k.l(gs.outputs[0],mx.inputs[2]); sm_=k.end(mx.outputs[0])
    # rounded screen
    v=[];w,h,r=.332,.722,.076
    for cx,cz,a0 in ((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)):
        for i in range(9): a=math.radians(a0+i*90/8); v.append((cx+r*math.cos(a),-.0482,cz+r*math.sin(a)))
    me=bpy.data.meshes.new("s"); me.from_pydata(v,[],[tuple(range(len(v)))]); u=me.uv_layers.new()
    for lp in me.loops: c=v[lp.vertex_index]; u.data[lp.index].uv=((c[0]/w+1)/2,(c[2]/h+1)/2)
    s=link("scr",me); s.data.materials.append(sm_)
    for q in ob+[s]: q.parent=e
    return e
SUNDIR=Vector((-62,250,17)).normalized()
def _sky():
    """clear dusk sky: horizon to zenith gradient, glow around the sun and along the horizon, thin lit cloud bands. The disc is for the camera only; the sun lamp makes the glitter, so there are no fireflies"""
    n=S.world.node_tree; k=N.__new__(N); k.t=n; bg=n.nodes["Background"]; d=k.n("TexCoord").outputs["Generated"]; sp=k.n("SeparateXYZ"); k.l(d,sp.inputs[0]); z=k.math("MAXIMUM",sp.outputs[2],0.)
    r=k.n("ValToRGB"); k.l(z,r.inputs[0]); r.color_ramp.interpolation="B_SPLINE"; E=r.color_ramp.elements; E[0].position=0.; E[0].color=(.78,.33,.15,1); E[1].position=.80; E[1].color=(.016,.045,.14,1)
    for p,c in ((.05,(.70,.31,.18)),(.13,(.42,.235,.235)),(.27,(.155,.165,.29)),(.5,(.045,.095,.23))): e=E.new(p); e.color=(*c,1)
    a=k.math("MAXIMUM",k.dot(d,SUNDIR),0.); add=lambda c,f,col: k.mix(f,c,col,"ADD")
    hz=k.math("EXPONENT",k.math("MULTIPLY",z,-7.)); c=add(r.outputs[0],k.math("MULTIPLY",k.math("POWER",a,9.),k.math("MULTIPLY",hz,.55)),(1.,.40,.12)); c=add(c,k.math("MULTIPLY",k.math("POWER",a,70.),.50),(1.,.44,.15)); c=add(c,k.math("MULTIPLY",k.math("POWER",a,900.),.75),(1.,.58,.26)); plain=c
    # clouds in a flat layer: direction / height
    dv=k.n("VectorMath"); dv.operation="DIVIDE"; k.l(d,dv.inputs[0]); cb=k.n("CombineXYZ"); hh=k.math("ADD",z,.10); [k.l(hh,cb.inputs[i]) for i in range(3)]; k.l(cb.outputs[0],dv.inputs[1]); nz=k.noise(k.map(dv.outputs[0],(.55,1.25,0),(0,0,.25)),1.15,5.,.58,.5,live=True); cl_=k.math("MULTIPLY",k.rng(nz,.50,.74),k.rng(z,.015,.10)); cc=k.mix(k.math("POWER",a,6.),(.30,.19,.24),(1.15,.48,.22)); c=k.mix(k.math("MULTIPLY",cl_,.62),c,cc)
    disc=k.math("MULTIPLY",k.rng(a,math.cos(.0215),math.cos(.0165)),k.n("LightPath").outputs["Is Camera Ray"]); m=k.mix(1.,c,(0,0,0),"ADD"); dm=k.n("Mix"); dm.data_type="RGBA"; dm.blend_type="ADD"; dm.clamp_result=False; k.l(disc,dm.inputs[0]); k.l(m,dm.inputs[6]); dm.inputs[7].default_value=(9.,5.6,2.6,1); k.l(dm.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1.; g2=k.n("Background"); k.l(plain,g2.inputs[0]); mx=k.n("MixShader"); k.l(k.n("LightPath").outputs["Is Camera Ray"],mx.inputs[0]); k.l(g2.outputs[0],mx.inputs[1]); k.l(bg.outputs[0],mx.inputs[2]); k.l(mx.outputs[0],n.nodes["World Output"].inputs[0])
def ocean():
    global FOG; FOG=None; S.cycles.samples=max(4,round(SPP*SPPK)); _sky()
    o_=sunl((0,0,0),2.3,(1.,.56,.27),.022); o_.data.specular_factor=.5; o_.rotation_euler=SUNDIR.to_track_quat("Z","Y").to_euler()
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; m=o.modifiers.new("o","OCEAN"); m.geometry_mode="GENERATE"; m.repeat_x=5; m.repeat_y=7; m.resolution=11; m.spatial_size=24; m.size=1.; m.wave_scale=.62; m.choppiness=1.15; m.wind_velocity=7; m.random_seed=5; m.use_foam=True; m.foam_layer_name="foam"; m.foam_coverage=.0; o.location=(-48,-14,0)
    k=N("sea"); p=k.n("BsdfPrincipled"); I=p.inputs; I["IOR"].default_value=1.333; g=k.n("NewGeometry"); P=g.outputs["Position"]; vd=k.n("CameraData").outputs["View Distance"]; cam=k.map(P,label="CAU"); cam2=k.map(P,label="CAV"); sz=k.n("SeparateXYZ"); k.l(P,sz.inputs[0])
    # light through the thin crests: teal body colour that rises with height
    c=k.mix(k.rng(sz.outputs[2],-.15,.62),(.0025,.0125,.020),(.012,.105,.115)); fo=k.n("Attribute"); fo.attribute_name="foam"; br=k.noise(cam,3.2,7.,.72,flat=True); f=k.math("MULTIPLY",k.math("MULTIPLY",k.rng(k.math("ADD",fo.outputs["Fac"],k.math("MULTIPLY",k.math("SUBTRACT",br,.5),.9)),.36,.80),.75),k.far(10.,45.)); c=k.mix(f,c,(.62,.62,.62)); k.l(c,I["Base Color"])
    # ripples smaller than a pixel become roughness, so the far sea does not sparkle or flicker
    k.l(k.math("ADD",k.rng(vd,3.,70.,.045,.30),k.math("MULTIPLY",f,.5)),I["Roughness"]); w1=k.noise(k.map(cam,(1,1.5,1)),2.6,4.,.5,flat=True); w2=k.noise(k.map(cam2,(1.5,1,1)),6.,3.,.5,flat=True); b=k.bump(k.math("ADD",k.math("MULTIPLY",w1,k.math("MULTIPLY",k.far(8.,50.),.036)),k.math("MULTIPLY",w2,k.math("MULTIPLY",k.far(3.,22.),.011))),1.); k.l(b,I["Normal"])
    # evening haze hides where the sea ends
    e=k.n("Emission",Color=(.62,.29,.16,1)); mx=k.n("MixShader"); k.l(k.math("MULTIPLY",k.rng(vd,25.,155.,0,.80),k.n("LightPath").outputs["Is Camera Ray"]),mx.inputs[0]); k.l(k.lite(p.outputs[0],(.004,.02,.028),0.,.15),mx.inputs[1]); k.l(e.outputs[0],mx.inputs[2]); m_=k.end(mx.outputs[0]); m_.cycles.emission_sampling="NONE"; o.data.materials.append(m_); smooth(o)
    bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,1630,-.25)); bpy.context.object.data.materials.append(m_)
    return o,m
def octick(o,t):
    o[1].time=t*1.1
    for n in o[0].data.materials[0].node_tree.nodes:
        if n.label=="CAU": n.inputs["Location"].default_value=(t*.30,t*.22,0)
        elif n.label=="CAV": n.inputs["Location"].default_value=(-t*.26,t*.12,0)
