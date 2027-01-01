"""Haunted lab reel: nine shots in one dark laboratory (Blender Cycles). Shares lib.py and helpers with the undersea-cables reel.
python scene.py <shot,shot|all> [--stills 0..1,..] [--w 576] [--spp 12] [--out dir] [--part i/n]     resumable: frames on disk are skipped"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__)); os.environ["REEL"]=HERE_; sys.path.insert(0,HERE_+"/../undersea-cables-hindi/v2")
from lib import *
import lib as L_
from shots_studio import spr,spl,K,merged,group,tubes
NAMES=["hook","case","shape","empty","blade","fan","wave","test","end"]; RNG={n:(CUT[i],CUT[i+1]) for i,n in enumerate(NAMES)}
T=HERE_+"/tex/"; COLD,WARM,GRN,RED,CYN=(.38,.62,1.),(1.,.60,.26),(.25,1.,.45),(1.,.08,.04),(.10,.70,1.)
X0,X1,Y0,Y1,ZH=-1.6,1.6,-3.6,4.2,2.7; FX,FZ,FR=.55,2.06,.40; DX,DY=.50,3.15
w_=lambda s,x,n=0: word(s,x,n)
# ---------------------------------------------------------------- helpers
def put(o,p,s=1.,rx=0.,ry=0.,rz=0.): o.location=p; o.scale=[max(s,1e-4)]*3; o.rotation_euler=(rx,ry,rz)
def hide(o,h):
    o.hide_render=h
    for c in o.children: hide(c,h)
def lab(m,n,x):
    for q in m.node_tree.nodes:
        if q.label==n: q.outputs[0].default_value=x
def V(k,name,x): v=k.val(x); v.node.label=name; return v
def box(x0,x1,y0,y1,z0,z1,mat,r=.0): o=rbox(x1-x0,z1-z0,y1-y0,r or .004,mat); o.location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2); return o
def lamp(loc,e,col,r=.06): o=point(loc,e,col,r); o.visible_glossy=False; return o
def spot(loc,tgt,e,col,ang=60,blend=.6,r=.05):
    d=bpy.data.lights.new("sp","SPOT"); d.energy=e; d.color=col; d.spot_size=math.radians(ang); d.spot_blend=blend; d.shadow_soft_size=r; o=link("sp",d); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); return o
def flick(t,s=0.):
    """tired fluorescent tube: mostly on, with short drop-outs"""
    a=math.sin(t*13.1+s)+math.sin(t*7.3+2*s)+math.sin(t*23.7+s*3); return .12 if a>1.55 else .55 if a>1.2 else 1.-.06*math.sin(t*61)
def imgmat(img,e=.05,rough=.6,name="im"):
    k=K(name); i=k.n("TexImage"); i.image=bpy.data.images.load(T+img,check_existing=True); k.l(k.n("TexCoord").outputs["UV"],i.inputs[0]); p=k.n("BsdfPrincipled",Roughness=rough); k.l(i.outputs[0],p.inputs["Base Color"]); v=V(k,"E",e); return k.fin(k.adds(p.outputs[0],k.em(i.outputs[0],v)))
def face(w,h,mat,y=0.):
    me=bpy.data.meshes.new("f"); me.from_pydata([(-w/2,y,-h/2),(w/2,y,-h/2),(w/2,y,h/2),(-w/2,y,h/2)],[],[(0,1,2,3)]); u=me.uv_layers.new()
    for l,c in zip(me.loops,((0,0),(1,0),(1,1),(0,1))): u.data[l.index].uv=c
    me.materials.append(mat); return link("face",me)
# ---------------------------------------------------------------- materials
def wallmat():
    k=K("wall"); g=k.n("NewGeometry").outputs["Position"]; s=k.n("SeparateXYZ"); k.l(g,s.inputs[0]); z=s.outputs[2]; n1,n2,n3=k.noise(g,1.3,5.),k.noise(g,7.,5.,.62),k.noise(k.map(g,(5.,5.,.5)),1.6,4.)
    c=k.mixc(k.rng(z,1.145,1.155),(.060,.105,.095),(.30,.29,.245)); c=k.mixc(k.rng(n1,.42,.66,0.,.7),c,(.060,.055,.042)); c=k.mixc(k.mul(k.rng(n3,.50,.66),k.rng(z,2.7,1.,1.,.15),.75),c,(.030,.026,.020)); c=k.mixc(k.rng(z,.42,0.,0.,.8),c,(.014,.014,.012)); c=k.mixc(k.gau(z,1.15,.014),c,(.02,.03,.03))
    chip=k.rng(n2,.63,.66); c=k.mixc(chip,c,(.24,.225,.20)); p=k.n("BsdfPrincipled"); k.l(c,p.inputs["Base Color"]); k.l(k.rng(n2,.3,.7,.42,.75),p.inputs["Roughness"]); k.l(k.bump(k.add(k.mul(n2,.5),k.mul(chip,-.4)),.012,.5),p.inputs["Normal"]); return k.fin(p.outputs[0])
def floormat():
    k=K("floor"); g=k.n("NewGeometry").outputs["Position"]; s=k.n("SeparateXYZ"); k.l(g,s.inputs[0]); q=.40; f=lambda a: k.math("FRACT",k.mul(k.add(a,20.),1/q)); ck=k.n("TexChecker",Scale=1/q); k.l(g,ck.inputs["Vector"]); ck.inputs[1].default_value=(.10,.115,.11,1); ck.inputs[2].default_value=(.030,.036,.036,1)
    e=lambda a: k.math("MINIMUM",f(a),k.math("SUBTRACT",1.,f(a))); gr=k.rng(k.math("MINIMUM",e(s.outputs[0]),e(s.outputs[1])),.006,.018); n=k.noise(g,1.1,5.,flat=True); n2=k.noise(g,6.,5.,.62,flat=True); c=k.mixc(k.rng(n,.45,.68,0.,.75),ck.outputs[0],(.018,.016,.013)); c=k.mixc(gr,(.008,.008,.007),c)
    p=k.n("BsdfPrincipled"); k.l(c,p.inputs["Base Color"]); k.l(k.add(k.rng(n,.38,.62,.10,.42),k.rng(n2,.4,.7,0.,.16)),p.inputs["Roughness"]); k.l(k.bump(k.add(gr,k.mul(n2,.15)),.004,.5),p.inputs["Normal"]); return k.fin(p.outputs[0])
STEEL=lambda c=(.30,.32,.34),r=.34: pbr("steel",c,r,1.,.25,5.,.05)
def ghostmat(col=(.30,.32,.34),nm="ghost",em_=1.):
    """grey presence: soft edges, thins out towards the floor, eaten by drifting noise. A = how much is there"""
    k=K(nm); g=k.n("NewGeometry").outputs["Position"]; o=k.n("TexCoord").outputs["Object"]; s=k.n("SeparateXYZ"); k.l(o,s.inputs[0]); A=V(k,"A",1.); mp=k.n("Mapping"); k.l(o,mp.inputs[0]); mp.label="drift"; nz=k.n("TexNoise",Scale=3.4,Detail=4.); k.l(mp.outputs[0],nz.inputs["Vector"]); lw=k.n("LayerWeight",Blend=.35).outputs["Facing"]
    low=k.rng(s.outputs[2],.05,.85,.0,1.); d=k.rng(k.add(nz.outputs[0],k.mul(k.add(A,-1.),.75)),.18,.46); al=k.mul(d,low,k.rng(lw,.97,.55),k.rng(A,0.,.5)); p=k.n("BsdfPrincipled",Roughness=.9); p.inputs["Base Color"].default_value=(*col,1); em=k.em((.36*em_,.44*em_,.52*em_),k.mul(k.add(.45,k.mul(lw,.5)),V(k,"G",.10))); return k.fin(k.mixs(al,k.clear(),k.adds(p.outputs[0],em)))
# ---------------------------------------------------------------- people: ellipsoids fused into one skin
def folds(o,amt,sc=(7.,7.,1.1),seed=0.,zlo=-9.,zhi=9.):
    """bake the fused skin and press long cloth folds into it"""
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    for v,n in zip(me.vertices,[v.normal.copy() for v in me.vertices]):
        p=v.co; q=Vector((p.x*sc[0]+seed,p.y*sc[1],p.z*sc[2])); k=noise.noise(q)+.5*noise.noise(q*2.1+Vector((3,1,7))); v.co=p+n*amt*k*cl((p.z-zlo)/.1)*cl((zhi-p.z)/.1)
    smooth(o); return o
def body(chains,mat,vox=.016,it=8,name="body"):
    I=[]
    for c in chains:
        for (p,r),(q,s) in zip(c,c[1:]):
            p,q=Vector(p),Vector(q); R=lambda r: Vector(r) if isinstance(r,tuple) else Vector((r,r,r)); r,s=R(r),R(s); n=max(2,int((q-p).length/(.35*min(*r,*s)))+1); I+=[(p.lerp(q,i/n),tuple(r.lerp(s,i/n))) for i in range(n+1)]
    o=merged(I,mat,2,name); m=o.modifiers.new("r","REMESH"); m.mode="VOXEL"; m.voxel_size=vox; m.use_smooth_shade=True; q=o.modifiers.new("s","SMOOTH"); q.iterations=it; q.factor=.5; return o
def man():
    """seated engineer seen from behind, facing +Y. Returns body group and a head that can turn"""
    coat=pbr("coat",(.42,.44,.46),.85,0,.18,5.,.25,18.,sheen=.2); skin=pbr("skin",(.42,.24,.16),.5,0,.12,9.,.06,60.); hair=pbr("hair",(.022,.016,.012),.55,0,.3,20.,.6,70.); dk=pbr("trs",(.020,.022,.030),.85,0,.2,8.,.2,30.)
    b=body([[((0,-.03,.50),(.225,.17,.07)),((0,-.01,.60),(.185,.14,.09)),((0,0,.78),(.155,.115,.10)),((0,.03,1.02),(.168,.112,.11)),((0,.045,1.13),(.15,.095,.07))],[((-.165,.04,1.115),.060),((.165,.04,1.115),.060)],*[[((s*.175,.04,1.105),.061),((s*.245,.16,.86),.050),((s*.17,.47,.80),.042)] for s in(-1,1)],[((0,.045,1.15),(.10,.085,.05)),((0,.055,1.22),(.072,.066,.02))],*[[((s*.09,-.02,.50),(.10,.12,.06)),((s*.12,.16,.47),(.09,.10,.05))] for s in(-1,1)]],coat); folds(b,.017,(11.,11.,5.),2.)
    col=body([[((.085*math.cos(q),.05+.075*math.sin(q),1.20+.018*math.cos(q*2)),(.011,.011,.026)) for q in np.linspace(0,2*math.pi,15)]],coat,.010,3,"collar")
    lg=body([[((s*.10,.02,.50),.080),((s*.12,.44,.52),.062),((s*.12,.46,.10),.045),((s*.12,.56,.05),(.045,.09,.04))] for s in(-1,1)],dk)
    hd=merged([((s*.15,.53,.80),(.035,.06,.022)) for s in(-1,1)],skin,2)
    H=body([[((0,.0,0),.056),((0,.012,.09),.056)],[((0,.012,.17),(.078,.094,.108)),((0,.03,.13),(.068,.082,.08))],*[[((s*.080,.005,.15),(.014,.022,.034)),((s*.084,.0,.16),(.012,.020,.030))] for s in(-1,1)],[((0,.115,.145),(.014,.02,.02)),((0,.105,.18),(.012,.014,.02))]],skin,.009,4,"head")
    R=random.Random(4); hr=body([[((0,-.014,.205),(.086,.098,.088)),((0,-.030,.16),(.083,.084,.085))],[((0,-.05,.10),(.066,.048,.05)),((0,-.045,.13),(.075,.055,.05))],*[[((R.uniform(-.06,.06),R.uniform(-.09,.06),.255+R.uniform(-.02,.02)),.026),((R.uniform(-.07,.07),R.uniform(-.09,.05),.27),.018)] for _ in range(9)]],hair,.008,3,"hair")
    h=group("head",[H,hr]); h.location=(0,.06,1.22); return group("man",[b,col,lg,hd,h]),h
def chair():
    m=pbr("cush",(.030,.036,.045),.7,0,.2,6.,.2,30.); st=STEEL((.10,.105,.11),.4); s=box(-.23,.23,-.22,.22,.40,.46,m,.028); b=box(-.20,.20,-.235,-.19,.60,.88,m,.02); p=cyl(.022,.40,(0,-.01,.22),"Z",st,24); r=cyl(.016,.5,(0,-.235,.62),"Z",st,20); ob=[s,b,p,r]
    for i in range(5): a=i*2*math.pi/5+.3; q=box(-.02,.02,0,.27,.045,.075,st,.008); q.location=(.135*math.sin(a),.135*math.cos(a),.06); q.rotation_euler=(0,0,-a); ob.append(q)
    return group("chair",ob)
def ghost():
    """tall grey figure in a long worn gown, hair hanging over the face, own cold light from behind. Returns group, set(a,t,glow,light)"""
    m=ghostmat(); hm=ghostmat((.030,.032,.036),"ghair",.10); ob=[]
    o=body([[((0,.03,.03),(.25,.19,.05)),((0,.02,.50),(.205,.155,.12)),((0,0,1.00),(.158,.110,.12)),((0,0,1.18),(.150,.100,.10)),((0,0,1.36),(.172,.100,.09)),((0,.01,1.44),(.120,.075,.05)),((0,.0,1.52),(.046,.048,.04))],[((-.165,.01,1.425),.048),((.165,.01,1.425),.048)],*[[((s*.180,.01,1.42),.050),((s*.225,.03,1.14),.043),((s*.215,-.02,.90),.046)] for s in(-1,1)]],m,.014,5,"gown"); folds(o,.085,(10.,10.,.9),5.,0.,1.42); ob.append(o)
    R=random.Random(12)
    for s in(-1,1):   # thin hands with long fingers
        h=body([[((s*.214,-.025,.90),.020),((s*.210,-.035,.82),(.016,.028,.03))],*[[((s*.209,-.055+.018*f,.80),.0085),((s*.203,-.066+.020*f,.72),.0070),((s*.200,-.060+.020*f,.655-.01*(f%2)),.0050)] for f in range(4)]],m,.006,2,"hand"); ob.append(h)
    hd=body([[((0,-.02,1.66),(.072,.090,.105)),((0,-.035,1.60),(.056,.070,.075))],[((0,.0,1.50),.044),((0,-.01,1.60),.044)]],m,.010,4,"ghead"); ob.append(hd); L=[]
    for q in range(1300):  # hair: over the skull, then straight down
        a=R.choice((-1,1))*(.13+(math.pi-.13)*R.random()); e0=R.uniform(.05,.55); dirn=Vector((math.sin(a),-math.cos(a),0)); front=max(0,math.cos(a)); ln=R.uniform(.40,.62)*(1-.10*front); P=[]
        for u in np.linspace(0,1,7): th=lerp(e0*.3,1.50,u); P.append(Vector((0,-.018,1.665))+Vector((dirn.x*(.084+.008*R.random())*math.sin(th),dirn.y*(.104+.008*R.random())*math.sin(th),.120*math.cos(th))))
        p=P[-1].copy(); sw=R.uniform(-1,1); wd=R.uniform(.6,1.25)
        for u in np.linspace(0,1,9)[1:]: z=p.z-ln*u; bd=max(0,1-abs(z-1.42)/.10); P.append(Vector((p.x*(1+.30*u*wd)+.010*math.sin(u*6+q)*u,p.y*(1+.12*u*wd)-.022*bd*(1 if p.y<0 else -1)+.008*math.cos(u*5+q)*u,z)))
        rr=R.uniform(.0012,.0030); L.append((P,(lambda rr: (lambda u: rr*(1-.75*max(0,u-.55)/.45)))(rr),q/1300,0.))
    hr=tubes(L,hm,5,False,"hair"); ob.append(hr); g=group("gh",ob); g.rotation_mode="XYZ"; lt=lamp((.05,.40,2.10),0,(.55,.75,1.),.05); lt.parent=g; l2=lamp((.55,-.25,1.9),0,(.55,.75,1.),.08); l2.parent=g
    def set_(a,t=0.,glow=.05,light=1.):
        for q in (m,hm):
            lab(q,"A",a if q is m else cl(a*1.35-.35)); lab(q,"G",glow)
            for n in q.node_tree.nodes:
                if n.label=="drift": n.inputs["Location"].default_value=(.10*t,.05*t,-.35*t)
        for c in ob: hide(c,a<.015)
        lt.data.energy=9*a*light; l2.data.energy=5*a*light
    return g,set_
# ---------------------------------------------------------------- the lab
def fan(mat=None):
    """extractor fan in a square frame, axis along Y. Returns group, rotor"""
    st=STEEL((.16,.165,.17),.42); bl=pbr("fb",(.05,.052,.055),.45,.6,.3,6.,.05); V_=[];F_=[]
    for b in range(5):
        a0=b*2*math.pi/5; n0=len(V_); nr,na=7,7
        for i in range(nr+1):
            r=.07+(FR-.095)*i/nr; wd=.50*(.65+.5*i/nr)
            for j in range(na+1): u=j/na-.5; a=a0+u*wd*1.35+.18*(i/nr)**2; V_.append((r*math.sin(a),.075*u*2*(1-.45*i/nr)+.012*math.cos(u*3),r*math.cos(a)))
        for i in range(nr):
            for j in range(na): q=n0+i*(na+1)+j; F_.append((q,q+1,q+na+2,q+na+1))
    me=bpy.data.meshes.new("bl"); me.from_pydata(V_,[],F_); me.materials.append(bl); B=link("bl",me); smooth(B); s=B.modifiers.new("s","SOLIDIFY"); s.thickness=.008
    rot=group("rotor",[B,cyl(.085,.10,(0,0,0),"Y",bl,40,bevel=.02)]); ob=[rot]; rg=lambda R,r,y: curve([(R*math.cos(i/64*2*math.pi),y,R*math.sin(i/64*2*math.pi)) for i in range(64)],r,st,8,True)
    ob+=[rg(FR,.022,-.06),rg(FR,.022,.08)]+[rg(FR*q,.005,-.085) for q in(.28,.46,.64,.82,1.)]+[curve([(0,-.085,0),(FR*math.cos(a),-.085,FR*math.sin(a))],.006,st,4) for a in [i*math.pi/4+.2 for i in range(8)]]
    f=FR+.05
    for a in range(4):
        q=rbox(2*f+.06,.065,.20,.008,st); q.rotation_euler=(0,a*math.pi/2,0); q.location=(f*math.sin(a*math.pi/2),0,f*math.cos(a*math.pi/2)); ob.append(q)
    V2=[];F2=[]; M=64
    for i in range(M):
        a=i/M*2*math.pi; c,sn=math.cos(a),math.sin(a); k=(f+.02)/max(abs(c),abs(sn)); V2+=[(FR*.985*c,.06,FR*.985*sn),(k*c,.06,k*sn)]; q=(i+1)%M; F2.append((2*i,2*i+1,2*q+1,2*q))
    mp=bpy.data.meshes.new("pl"); mp.from_pydata(V2,[],F2); mp.materials.append(st); ob.append(link("pl",mp))
    sc=pbr("rust",(.30,.14,.06),.6,.6,.4,20.); ob+=[cyl(.014,.03,(x*f,-.105,z*f),"Y",sc,12) for x in(-1,1) for z in(-1,1)]; return group("fan",ob),rot
def room(moon=1.,tube=1.,cut=False,dens=.06,props=True,fogc=(.0035,.0060,.0085),exposure=.55):
    L_.FOG=(fogc,dens); reset(exposure,"AgX - Medium High Contrast"); S=L_.S; world((.0060,.0100,.0150),1.); S.cycles.max_bounces=4; D={}
    wm,fm=wallmat(),floormat(); e=.12; W_=lambda *a: box(*a,wm); fa=FR+.05
    W_(X0-e,X0,Y0,Y1+e,0,ZH); W_(X1,X1+e,Y0,Y1+e,0,ZH)
    for a in ((X0,-1.36,0,ZH),(-1.36,-.54,2.06,ZH),(-.54,FX-fa,0,ZH),(FX-fa,FX+fa,0,FZ-fa),(FX-fa,FX+fa,FZ+fa,ZH),(FX+fa,X1,0,ZH)): W_(a[0],a[1],Y1,Y1+e,a[2],a[3])
    box(X0-e,X1+e,Y0-e,Y1+e,-.1,0,fm)
    if not cut: box(X0-e,X1+e,Y0,Y1+e,ZH,ZH+.1,pbr("ceil",(.10,.10,.09),.9,0,.5,2.5,.3,9.)); W_(X0-e,X1+e,Y0-e,Y0,0,ZH)
    fr=pbr("frame",(.11,.115,.11),.55,0,.4,5.,.1)
    for a in ((-1.42,-1.35,0,2.11),(-.55,-.48,0,2.11),(-1.42,-.48,2.05,2.12)): box(a[0],a[1],Y1-.03,Y1+.13,a[2],a[3],fr,.006)
    dk=emis("void",(.0008,.0012,.0018),1.); q=face(1.1,2.3,dk); q.location=(-.95,Y1+1.1,1.1)
    dm=pbr("door",(.085,.10,.095),.5,0,.45,3.5,.12); dr=group("door",[box(.0,.80,-.022,.022,0,2.04,dm,.006),box(.10,.70,-.030,-.02,1.15,1.85,dm,.01),box(.10,.70,-.030,-.02,.2,.95,dm,.01),sphere(.028,(.73,-.06,1.02),STEEL(),24)]); dr.location=(-1.35,Y1+.06,.005); dr.rotation_euler=(0,0,.5); D["door"]=dr
    f,r=fan(); f.location=(FX,Y1,FZ); D["fan"],D["rotor"]=f,r
    sky=emis("moon",(.16,.34,.68),.85*moon); q=face(1.1,1.1,sky); q.location=(FX,Y1+.55,FZ); D["sky"]=sky; D["moon"]=spot((FX+.25,Y1+1.5,FZ+.85),(FX-.25,Y1-2.2,.5),1000*moon,(.45,.68,1.),50,.3,.05)
    # fluorescent fitting
    tm=emis("tube",(.72,.95,.90),5.*tube); D["tubem"]=tm; fit=group("fit",[box(-.10,.10,-.62,.62,0,.05,STEEL((.25,.25,.24),.5),.01),cyl(.016,1.16,(-.045,0,-.015),"Y",tm,16),cyl(.016,1.16,(.045,0,-.015),"Y",tm,16)]); fit.location=(.05,1.25,ZH-.10); hide(fit,cut); D["tube"]=area((.05,1.25,ZH-.16),(.05,1.25,0),.22,26*tube,(.72,.95,.88),1.2); D["fit"]=fit
    if props:
        R=random.Random(9); pn=pbr("pipe",(.13,.12,.11),.5,.5,.5,6.,.1)
        if not cut: [curve([(x,Y0,z),(x,Y1,z)],rr,pn,8) for x,z,rr in((-1.42,2.48,.045),(-1.30,2.52,.028),(1.46,2.46,.06))]
        curve([(1.52,Y1-.06,2.4),(1.52,Y1-.06,.0)],.03,pn,8)
        # shelves with bottles and boxes, left wall
        sm_=pbr("shelf",(.075,.080,.085),.5,.5,.4,5.); mt=[pbr(f"bx{i}",c,.7,0,.35,6.,.1) for i,c in enumerate(((.16,.10,.05),(.05,.08,.10),(.14,.13,.11),(.10,.03,.025)))]; gl=[pbr(f"gl{i}",c,.08,0,.1,4.,0,coat=1.) for i,c in enumerate(((.10,.045,.012),(.02,.07,.055),(.10,.12,.13)))]
        for y in(-.35,.55,1.45): [box(X0+.02,X0+.05,y-.02,y+.02,0,1.95,sm_),box(X0+.33,X0+.36,y-.02,y+.02,0,1.95,sm_)]
        for z in(.30,.78,1.26,1.74):
            box(X0+.01,X0+.37,-.37,1.47,z,z+.025,sm_); y=-.28
            while y<1.38:
                wd=R.uniform(.08,.24)
                if R.random()<.45: h=R.uniform(.10,.32); q=box(X0+.05,X0+.30,y,y+wd,z+.026,z+.026+h,R.choice(mt),.006); q.rotation_euler=(0,0,R.uniform(-.12,.12))
                else: wd=R.uniform(.07,.10); rr=wd*.42; h=R.uniform(.12,.22); m=R.choice(gl); cyl(rr,h,(X0+.20,y+rr,z+.026+h/2),"Z",m,24,bevel=.01); cyl(rr*.4,.05,(X0+.20,y+rr,z+.05+h),"Z",m,16)
                y+=wd+R.uniform(.01,.07)
        # desk
        ds=pbr("desk",(.085,.055,.032),.42,0,.45,4.,.08,coat=.15); dl=STEEL((.10,.10,.10),.5); box(DX-.72,DX+.72,DY-.33,DY+.36,.70,.74,ds,.008); [box(DX+x-.02,DX+x+.02,DY+y-.02,DY+y+.02,0,.70,dl) for x in(-.68,.68) for y in(-.29,.32)]; box(DX+.28,DX+.66,DY-.28,DY+.33,.12,.69,pbr("drw",(.07,.075,.075),.5,0,.3,4.),.006)
        # crt
        cm=pbr("crt",(.30,.28,.22),.55,0,.25,5.,.05); c=rbox(.42,.37,.34,.03,cm); sc=imgmat("crt.png",1.6,.15,"crts"); q=face(.33,.27,sc,-.172); bz=rbox(.36,.30,.02,.02,pbr("bzl",(.02,.02,.02),.5)); bz.location.y=-.162; cr=group("crt",[c,q,bz]); cr.location=(DX+.20,DY+.10,.95); cr.rotation_euler=(0,0,-.18); D["crt"]=sc; D["crtl"]=lamp((DX+.13,DY-.28,.98),6.,(.35,1.,.55),.14); box(DX-.10,DX+.33,DY-.24,DY-.08,.742,.765,cm,.008)
        # desk lamp
        la=STEEL((.05,.05,.055),.35); curve([(DX-.52,DY+.16,.75),(DX-.58,DY+.14,1.06),(DX-.40,DY+.02,1.24)],.011,la,8); cyl(.085,.022,(DX-.52,DY+.16,.752),"Z",la,40,bevel=.006); q=cyl(.030,.13,(DX-.37,DY-.01,1.21),"Z",la,40,r2=.085,cap=False); q.rotation_euler=(math.pi+.45,.3,0); bu=sphere(.028,(DX-.36,DY-.02,1.175),emis("bulb",WARM,26.),20); D["bulb"]=bu.data.materials[0]; D["lamp"]=spot((DX-.36,DY-.02,1.165),(DX-.26,DY-.10,.74),45,WARM,125,.5,.03)
        for i in range(7): q=box(DX-.45+R.uniform(0,.16),DX-.20+R.uniform(0,.14),DY-.26,DY-.02,.742+i*.002,.744+i*.002,pbr("pp",(.50,.48,.42),.8,0,.1,5.)); q.rotation_euler=(0,0,R.uniform(-.3,.3))
        cyl(.038,.09,(DX+.60,DY-.18,.79),"Z",pbr("mug",(.35,.06,.04),.25,0,.1,4.,0,coat=.6),32,bevel=.006)
    L_.S["x"]=0; return D
def dust(n=130,e=.10):
    R=random.Random(3); m=halo("dust",(.7,.85,1.),e,1.5); o=merged([((R.uniform(X0,X1),R.uniform(-2.5,4),R.uniform(.2,2.6)),R.uniform(.003,.008)) for _ in range(n)],m); o.visible_shadow=False; o.visible_glossy=False; return lambda t: put(o,(.08*math.sin(t*.4),.06*math.sin(t*.3),.05*math.sin(t*.5)))
def glowm(name,col,e=0.):
    """additive glow: fades to nothing instead of to black"""
    k=K(name); return k.fin(k.adds(k.clear(),k.em(col,V(k,"E",e))))
def quiet(keep=()):
    for m in bpy.data.materials:
        if m.name not in keep: m.cycles.emission_sampling="NONE"
def lights(D,t,k=1.,s=0.):
    f=flick(t,s)*k; D["tube"].data.energy=D.get("te",26)*f; setE(D["tubem"],5*f); return f
def seat(x=DX,y=DY-.78):
    m,h=man(); m.location=(x,y,.02); c=chair(); c.location=(x,y,0); c.rotation_euler=(0,0,.12); return m,h,c
# ---------------------------------------------------------------- shots
CAMP,CAMQ=(1.28,-.95,2.48),(-.16,3.0,.98)
def sh_hook():
    D=room(tube=.5); D["te"]=62; m,h,c=seat(); g,gs=ghost(); g.location=(-.95,3.55,0); g.rotation_euler=(0,.03,.9); d=dust(); quiet(); a,b=RNG["hook"]; w=w_("s1","कोई"); u=w_("s1","फिर")
    def tick(t):
        d(t); D["rotor"].rotation_euler=(0,t*5.5,0); k=1. if t<u-.1 else .30 if t<w-.05 else .85; lights(D,t,k,1.55); h.rotation_euler=(.10+.02*math.sin(t*.9),0,.05*math.sin(t*.6)); m.scale=(1,1,1+.004*math.sin(t*1.8))
        gs(0. if t<w-.10 else .62+.38*sm(pr(t,w,b-.5)),t,.16); D["door"].rotation_euler=(0,0,.35+.5*sm(pr(t,0,b))); z=sm(pr(t,0,b)); look(lerp(Vector(CAMP),Vector((.95,-.35,2.28)),z),lerp(Vector(CAMQ),Vector((-.30,3.2,1.10)),z),27); ANCH["g"]=Vector((-.95,3.5,1.1)); ANCH["gt"]=Vector((-.95,3.5,1.98)); ANCH["gb"]=Vector((-.95,3.5,.12)); ANCH["m"]=Vector((DX,DY-.78,1.0))
    return tick
def sh_case():
    """case file on the desk under the lamp"""
    L_.FOG=None; reset(.35); world((.002,.003,.005),1.); S=L_.S; ds=pbr("desk",(.070,.042,.024),.38,0,.5,3.,.10,coat=.2); o=rbox(5,5,.1,.01,ds); o.location=(0,.05,0)
    fm=pbr("fold",(.42,.29,.14),.75,0,.22,3.5,.12,26.); f=rbox(1.62,2.15,.02,.03,fm); f.location=(0,-.02,0); q=rbox(.55,.16,.018,.03,fm); q.location=(.38,-.02,1.12); pg=imgmat("case.png",.02,.8,"case"); p=face(1.50,2.03,pg,-.034); ph=imgmat("plan.png",.03,.35,"plan"); pc=group("pc",[rbox(.70,.60,.012,.008,pbr("pp",(.70,.67,.58),.6,0,.1,5.)),face(.65,.55,ph,-.007)]); cl_=STEEL((.6,.62,.64),.22); clip=curve([(0,0,0),(0,0,.16),(.05,0,.16),(.05,0,-.05),(-.012,0,-.05),(-.012,0,.12)],.006,cl_,6)
    st=imgmat("stamp.png",.0,.8,"stampm"); k=K("st"); i=k.n("TexImage"); i.image=bpy.data.images.load(T+"stamp.png"); k.l(k.n("TexCoord").outputs["UV"],i.inputs[0]); df=k.n("BsdfDiffuse"); df.inputs[0].default_value=(.55,.02,.015,1); sp=face(1.02,.34,k.fin(k.mixs(k.mul(i.outputs["Alpha"],.92),k.clear(),df.outputs[0]))); sp.visible_shadow=False
    pen=group("pen",[cyl(.030,1.1,(0,0,0),"Z",pbr("pen",(.012,.012,.016),.18,0,0,3,0,coat=1.),32),cyl(.031,.06,(0,0,.2),"Z",cl_,32),cyl(.006,.12,(0,0,-.60),"Z",cl_,24,r2=.028)]); pen.location=(1.02,-.10,-.35); pen.rotation_euler=(0,.22,0); lt=spot((-1.1,-2.2,1.7),(0,0,.1),150,WARM,62,.9,.18); area((2.4,-2.,-1.),(0,0,0),1.6,10,COLD); quiet(); a,b=RNG["case"]; s=a+.16; v=w_("s2","Vic")
    def tick(t):
        k=eo(pr(t,s,s+.13)); sp.location=(.16,-.05-.9*(1-k),-.55); sp.rotation_euler=(0,.16,0); sp.scale=[1+1.2*(1-k)]*3; hide(sp,t<s); e=spr(t,a+.02,5,6); put(pc,(-.30,-.045-.25*(1-e),.30),1,0,-.06+.25*(1-e),0); put(clip,(-.34,-.07,.56),1,0,-.06,0); sh=.02*math.exp(-9*max(0,t-s-.13))*math.sin(60*t)*(t>s+.13); lt.data.energy=150*(.86+.14*flick(t,2.)); z=sm(pr(t,a,b)); look((.35-.5*z+sh,-3.95+.55*z,-.55+.25*z),(.02+sh,0,-.06),42,roll=-.05+.05*z,focus=(0,-.03,.1),fstop=1.8)
    return tick
def sh_shape():
    D=room(tube=.35); D["te"]=34.; m,h,c=seat(); g,gs=ghost(); d=dust(); rim=spot((-1.25,2.3,2.4),(DX,DY-.8,1.1),60,COLD,40,.8,.1); quiet(); a,b=RNG["shape"]; w=w_("s3","आँख"); s=w_("s3","साया"); cd=w_("s3","ठंडा")
    def tick(t):
        d(t); D["rotor"].rotation_euler=(0,t*5.5,0); lights(D,t,1. if t<w-.2 else .45,1.9); sh=.006*math.sin(t*38)*pr(t,cd,cd+.3)*(1-pr(t,w,w+.3)); h.rotation_euler=(.14+sh,sh,.03*math.sin(t*.7)+.22*sm(pr(t,s,b))); m.location.x=DX+sh*.4; m.scale=(1,1,1+.010*math.sin(t*3.4)*pr(t,cd,cd+.5))
        k=sm(pr(t,w-.1,s+.2)); gs(k*.95,t,.14); put(g,(-.92+.06*k,3.62-.38*sm(pr(t,w,b)),0),1,0,.05,.55); z=sm(pr(t,a,b)); f=sm(pr(t,w-.3,w+.5)); look((.98-.10*z,.55+.50*z,1.52),(lerp(.22,-.02,f),3.,1.30),33,focus=Vector((DX,DY-.8,1.3)).lerp(Vector((-.9,3.35,1.5)),f),fstop=1.4); ANCH["g"]=Vector((-.9,3.3,1.5))
    return tick
def sh_empty():
    D=room(tube=.5); D["te"]=26.; g,gs=ghost(); d=dust(160,.14); tl_=spot((.5,1.2,1.5),(-.9,4.,1.2),0,(1.,.90,.74),34,.55,.03); coat=pbr("cc",(.10,.095,.085),.9,0,.3,5.,.3,16.); quiet(); a,b=RNG["empty"]; w=w_("s4","मुड़कर"); n=w_("s4","कोई")
    def tick(t):
        d(t); D["rotor"].rotation_euler=(0,t*5.5,0); lights(D,t,.35 if t<w else .22 if t<n+.5 else .9,4.2); k=eo(pr(t,w-.12,w+.38)); gs(.95*(1-sm(pr(t,w+.02,w+.34))),t*(1+2*k),.12); put(g,(-.86,3.24+.3*k,0),1,0,.05,.5)
        z=pr(t,w+.3,b); tx=lerp(.55,-.93,k)+.05*math.sin(t*1.7)*k; tz=1.25+.04*math.sin(t*2.3); D["door"].rotation_euler=(0,0,.85-.62*sm(pr(t,w+.5,b))); look((.62-.35*sm(z),1.25+.75*sm(z),1.50+.012*math.sin(t*5)),(tx,4.,tz),31,roll=-.10*math.sin(math.pi*k),focus=(-.9,4.,1.2),fstop=2.); tl_.location=(.55-.3*sm(z),1.3+.7*sm(z),1.42); tl_.rotation_euler=(Vector((tx+.02*math.sin(t*3),4.,tz-.05))-tl_.location).to_track_quat("-Z","Y").to_euler(); tl_.data.energy=130*k
    return tick
def sh_blade():
    """fencing foil in the vice, next day"""
    D=room(moon=1.6,tube=1.,props=False,dens=.05); D["te"]=70; wd=pbr("bench",(.16,.095,.05),.5,0,.5,3.,.16); box(-1.3,1.3,.1,.95,.80,.88,wd,.01); [box(x-.04,x+.04,.2,.28,0,.8,wd) for x in(-1.1,1.1)]; ir=pbr("iron",(.030,.060,.085),.42,.3,.5,5.,.12,coat=.2); st=STEEL((.50,.52,.54),.26); R=random.Random(2)
    vg=[box(-.16,.16,.34,.66,.88,.93,ir,.015),box(-.09,.09,.40,.60,.93,1.06,ir,.02),box(-.17,-.022,.40,.60,1.05,1.20,ir,.018),box(.022,.17,.40,.60,1.05,1.20,ir,.018),box(-.030,-.012,.40,.60,1.12,1.205,st,.003),box(.012,.030,.40,.60,1.12,1.205,st,.003),cyl(.024,.30,(.30,.5,1.10),"X",st,32),cyl(.010,.34,(.42,.5,1.10),"Z",st,20),sphere(.022,(.42,.5,1.27),st,20),sphere(.022,(.42,.5,.93),st,20)]
    gp=cyl(.016,.20,(0,.5,1.20),"Z",pbr("grip",(.05,.02,.012),.6,0,.3,20.,.3,40.),20); gd=sphere(.062,(0,.5,1.305),st,48); gd.scale=(1,1,.34); bm=STEEL((.78,.80,.84),.16); N_=30; BL=.92; pts=[(0,.5,1.31+BL*i/N_) for i in range(N_+1)]; bl=curve(pts,.0115,bm,6)
    for i,p in enumerate(bl.data.splines[0].points if bl.data.splines[0].type!="BEZIER" else bl.data.splines[0].bezier_points): p.radius=1-.55*i/N_
    tip=sphere(.0085,(0,.5,1.31+BL),pbr("tip",(.6,.05,.03),.4),16)
    # motion envelope: a thin fan of light where the blade has just been
    k=K("env"); ux,uy=k.uv(); x=k.math("ABSOLUTE",k.add(ux,-.5)); al=k.mul(k.rng(uy,.05,1.,.0,1.),k.add(.018,k.mul(k.gau(x,.475,.03),.9)),V(k,"A",0.)); em=k.em((.62,.80,1.),1.1); envm=k.fin(k.mixs(al,k.clear(),em)); hide(D["fit"],True); me=bpy.data.meshes.new("env"); me.from_pydata([(0,0,0)]*(2*(N_+1)),[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(N_)]); u=me.uv_layers.new(); ids=[(j%2,(j//2)/N_) for j in range(2*(N_+1))]
    for l in me.loops: u.data[l.index].uv=ids[l.vertex_index]
    me.materials.append(envm); ev=link("env",me); ev.visible_shadow=False
    key=spot((-1.3,-1.2,2.5),(0,.5,1.5),230,(1.,.90,.76),34,.8,.12); spot((1.3,2.8,2.3),(0,.5,1.6),260,COLD,40,.8,.1); D["fan"].location.x=FX; d=dust(160,.14); quiet(); a,b=RNG["blade"]; w=w_("s5","कसी"); s=w_("s5","अपने")
    shp=lambda u: u*u*(1.5-.5*u)
    def tick(t):
        d(t); D["rotor"].rotation_euler=(0,t*6,0); D["tube"].data.energy=70*(.97+.03*math.sin(t*50)); A=(.012*sm(pr(t,w-.2,s-.1))+.135*sm(pr(t,s-.1,s+.7))); off=A*math.sin(2*math.pi*8.6*t); P=[(off*shp(i/N_),.5,1.31+BL*i/N_-.35*(off*shp(i/N_))**2) for i in range(N_+1)]; setpts(bl,P); tip.location=P[-1]; lab(envm,"A",.55*cl(A/.1))
        for i in range(N_+1): q=A*shp(i/N_); me.vertices[2*i].co=(-q-.001,.503,1.31+BL*i/N_); me.vertices[2*i+1].co=(q+.001,.503,1.31+BL*i/N_)
        me.update(); z=sm(pr(t,a,b)); r=eo(pr(t,a,w+.2)); jit=.004*math.sin(t*41)*cl(A/.1); look((.74-.34*z+jit,-1.50+.12*z,1.40+.14*z),(.02+jit,.5,lerp(1.28,1.60,r)),36,roll=.03-.05*z,focus=(0,.5,1.5),fstop=1.6); ANCH["tip"]=Vector(P[-1])
    return tick
def sh_fan():
    D=room(moon=2.4,tube=.25,dens=.05,props=False); D["te"]=20.; g,gs=ghost(); pn=pbr("pipe",(.13,.12,.11),.5,.5,.5,6.,.1); [curve([(x,Y0,z),(x,Y1,z)],rr,pn,8) for x,z,rr in((-1.42,2.48,.045),(1.46,2.46,.06))]
    # light shafts through the gaps between the blades
    k=K("ray"); ux,uy=k.uv(); al=k.mul(k.math("POWER",k.math("SUBTRACT",1.,uy),1.6),k.gau(ux,.5,.30),V(k,"A",.05)); rm=k.fin(k.adds(k.clear(),k.em((.45,.70,1.),al))); rs=[]
    Vv=[];F=[];U=[]
    for b in range(5):
        for lay in range(3):
            r0=.14+.10*lay; n0=len(Vv)
            for j in range(9):
                an=(b+.5)*2*math.pi/5+(j/8-.5)*.62
                for q in range(9): v=q/8; R=r0*(1+2.0*v); Vv.append((R*math.sin(an),-3.0*v,R*math.cos(an)-1.05*v*v*0)); U.append((j/8,v))
            for j in range(8):
                for q in range(8): i=n0+j*9+q; F.append((i,i+1,i+10,i+9))
    me=bpy.data.meshes.new("ray"); me.from_pydata(Vv,[],F); u=me.uv_layers.new()
    for l in me.loops: u.data[l.index].uv=U[l.vertex_index]
    me.materials.append(rm); ray=link("ray",me); ray.visible_shadow=False; ray.visible_glossy=False; rayp=group("rayp",[ray]); rayp.location=(FX,Y1-.05,FZ); rayp.rotation_euler=(.33,0,.14)
    wm_=[glowm(f"wv{i}",CYN) for i in range(5)]; wv=[curve([(math.cos(q/72*2*math.pi),0,math.sin(q/72*2*math.pi)) for q in range(72)],.010,x,4,True) for x in wm_]; d=dust(200,.16); quiet(); a,b=RNG["fan"]; no=w_("s6","नहीं"); p=w_("s6","पंखा"); s=w_("s6","आवाज़"); e=w_("s6","कान")
    for o in wv: o.visible_shadow=False
    def tick(t):
        d(t); lights(D,t,.6,5.); on=t>no-.03; an=1.4*(t-a)+(0 if t<p else 0)+ (5.2*(t-no) if on else 0); D["rotor"].rotation_euler=(0,an,0); ray.rotation_euler=(0,an,0); gs(0. if on else .98,t*.6,.0,.25); put(g,(.38,2.95,.0),1.02,0,.03,.15); D["moon"].data.energy=(1000 if on else 700)*(1+.8*math.exp(-6*max(0,t-no))*on); lab(rm,"A",.05 if on else .03); z=sm(pr(t,no-.1,p+.7)); z2=sm(pr(t,p,b)); q=Vector((.15,-.2,1.25)).lerp(Vector((.10,1.75,1.55)),z)+Vector((.18*z2,.25*z2,.05*z2)); look(q,Vector((.42,4.,1.62)).lerp(Vector((FX-.02,4.1,1.98)),z),lerp(31,35,z),roll=.04*z2,focus=(.4,3.,1.6) if not on else (FX,Y1,FZ),fstop=2.)
        for i,o in enumerate(wv): v=((t-s)*.62+i/5)%1; act=cl((t-s)/.5); born=t-v/.62>s-.05; put(o,(FX-.10*v,Y1-.12-2.0*v,FZ-.18*v),.42+.75*v); o.hide_render=not born or t<s; lab(wm_[i],"E",2.2*act*(1-v)**1.3*min(1,v*8))
        ANCH["fan"]=Vector((FX,Y1-.1,FZ))
    return tick
def sh_wave():
    """the lab as an open model: a standing wave between the end walls, strongest at the desk"""
    global DY
    keep=DY; DY=.62; D=room(moon=1.3,tube=1.,cut=True,dens=.010,fogc=(.003,.006,.010),exposure=.45); DY=keep; D["te"]=0; m,h,c=seat(DX,.62-.78); g,gs=ghost(); area((-1.5,-3.,6.5),(0,.4,.5),3.,200,(.55,.72,1.)); ov=spot((.3,.4,4.6),(.3,.4,.5),45,WARM,70,1.,.3)
    NY,NX=72,22; k=K("sheet"); ux,uy=k.uv(); g2=lambda u,n,w: k.rng(k.math("ABSOLUTE",k.math("SUBTRACT",k.math("FRACT",k.add(k.mul(u,n),.5)),.5)),w,w*.35); gr=k.math("MAXIMUM",g2(ux,11.,.045),g2(uy,30.,.06)); H=k.val(0.); at=k.n("Attribute",attribute_name="amp"); ab=at.outputs["Fac"]; col=k.mixc(k.rng(ab,.15,.95),(.03,.35,1.),(1.,.10,.05)); em=k.em(col,k.mul(k.add(.035,k.mul(gr,1.5)),k.add(.35,k.mul(ab,1.6)),V(k,"A",1.))); sm2=k.fin(k.adds(k.mixs(.12,k.clear(),k.clear((.5,.7,.9))),em))
    me=bpy.data.meshes.new("sheet"); yy=np.linspace(Y0+.02,Y1-.02,NY+1); xx=np.linspace(X0+.02,X1-.02,NX+1); G=np.array([(x,y,0) for y in yy for x in xx],float); me.from_pydata(G.tolist(),[],[(j*(NX+1)+i,j*(NX+1)+i+1,(j+1)*(NX+1)+i+1,(j+1)*(NX+1)+i) for j in range(NY) for i in range(NX)]); u=me.uv_layers.new(); at_=me.attributes.new("amp","FLOAT","POINT")
    for l in me.loops: v=l.vertex_index; u.data[l.index].uv=((v%(NX+1))/NX,(v//(NX+1))/NY)
    me.materials.append(sm2); sh=link("sheet",me); smooth(sh); sh.visible_shadow=False; env=np.sin(np.pi*(G[:,1]-Y0)/(Y1-Y0)); rg=emis("fr",RED,0.); ring=curve([(FX+(FR+.11)*math.cos(q/64*2*math.pi),Y1-.14,FZ+(FR+.11)*math.sin(q/64*2*math.pi)) for q in range(64)],.022,rg,6,True); quiet(); a,b=RNG["wave"]; i0=w_("s7","करीब"); fx=w_("s7","बदली"); go=w_("s7","गायब"); inf=w_("s7","infrasound")
    g.location=(-.55,.30,0); g.rotation_euler=(0,0,.5)
    def tick(t):
        A=eo(pr(t,i0-.3,i0+.7))*(1-sm(pr(t,fx+.05,fx+1.0))); s=math.sin(2*math.pi*1.55*(t-i0)); z=1.05+.62*A*env*s*(.93+.07*np.cos(G[:,0]*1.2)); P=G.copy(); P[:,2]=z; me.vertices.foreach_set("co",P.ravel()); at_.data.foreach_set("value",(A*env).astype(np.float32)); me.update(); lab(sm2,"A",cl(A*1.3)); sh.hide_render=A<.01
        D["rotor"].rotation_euler=(0,t*7,0); gs((.92*pr(t,i0+.4,i0+1.2))*(1-sm(pr(t,go-.45,go+.25))),t,.22); ok=t>fx; e=[n for n in rg.node_tree.nodes if n.type=="EMISSION"][0]; e.inputs[0].default_value=(*(GRN if ok else RED),1); setE(rg,(2.2*(.6+.4*math.sin(t*9.7)) if not ok else 2.4)*pr(t,a+.2,a+.5)); ov.data.energy=45*(.6+.4*cl(pr(t,fx,fx+.6))); z_=sm(pr(t,a,b)); an=-.32+.50*z_; R=11.3-.8*z_; look((R*.62*math.sin(an),.2-R*.62*math.cos(an),.6+R*.72),(.05,.15,.55),41); ANCH["peak"]=Vector((.0,.3,1.75)); ANCH["fan"]=Vector((FX,Y1-.2,FZ)); ANCH["g"]=Vector((-.55,.3,1.9))
    return tick
def sh_test():
    """a loudspeaker hidden in the dark, playing a tone nobody hears"""
    D=room(moon=.7,tube=.3,dens=.07,props=False); D["te"]=22.; g,gs=ghost(); g.location=(-1.02,2.3,0); g.rotation_euler=(0,0,.25); bx=pbr("cab",(.016,.016,.018),.55,0,.3,6.,.12,60.); cab=rbox(1.12,1.30,.70,.03,bx); cab.location=(0,.55,.66); st=STEEL((.34,.35,.36),.3); cn=pbr("cone",(.022,.022,.025),.62,0,.2,9.,.1); rb=pbr("rub",(.010,.010,.011),.35,0,.1,5.)
    RO=.42; cp=[(.0,-.02),(.10,-.015)]; co=cyl(.13,.17,(0,0,.0),"Y",cn,96,r2=RO-.06,cap=False); cap=sphere(.135,(0,.02,0),cn,48); cap.scale=(1,.42,1); cone=group("cone",[co,cap]); sur=curve([((RO-.045)*math.cos(q/96*2*math.pi),0,(RO-.045)*math.sin(q/96*2*math.pi)) for q in range(96)],.034,rb,8,True); rim=curve([(RO*math.cos(q/96*2*math.pi),.19,.70+RO*math.sin(q/96*2*math.pi)) for q in range(96)],.022,st,8,True); bk=cyl(RO,.02,(0,.205,.70),"Y",pbr("bk",(.004,.004,.004),.9),64); [cyl(.016,.03,(RO*1.0*math.cos(q),.168,.70+RO*math.sin(q)),"Y",st,12) for q in [i*math.pi/4+.39 for i in range(8)]]
    co.rotation_euler=co.rotation_euler; wm_=[glowm(f"rw{i}",RED) for i in range(5)]; wv=[curve([(math.cos(q/72*2*math.pi),0,math.sin(q/72*2*math.pi)) for q in range(72)],.008,x,4,True) for x in wm_]; spot((-1.3,-1.6,2.3),(0,.3,.7),260,(.80,.90,1.),42,.8,.1); spot((1.45,-.6,.5),(0,.3,.7),120,RED,50,.8,.1); d=dust(160,.14); quiet(); a,b=RNG["test"]; s=w_("s8","ऐसी"); q_=w_("s8","साया"); up=w_("s8","stress")
    for o in wv: o.visible_shadow=False
    def tick(t):
        d(t); D["rotor"].rotation_euler=(0,t*3,0); lights(D,t,.7,8.); k=sm(pr(t,a+.5,s+.3)); x=.030*k*math.sin(2*math.pi*4.3*t); cone.location=(0,.10+x,.70); sur.location=(0,.145+x*.5,.70); gs(.72*sm(pr(t,q_-.3,q_+.5))*(.75+.25*math.sin(t*6)),t,.10)
        for i,o in enumerate(wv): v=((t-s)*.7+i/5)%1; born=t-v/.7>s-.05; put(o,(0,.12-1.3*v,.70+.05*v),.40+.55*v); o.hide_render=t<s or not born; lab(wm_[i],"E",1.8*(1-v)**1.4*min(1,v*8)*(1-.6*sm(pr(t,q_-.3,q_))))
        z=sm(pr(t,a,b)); f=sm(pr(t,q_-.4,q_+.3)); look((.62-.85*z,-3.05+.25*z,1.15+.12*f),(-.02-.16*f,.5,.86+.14*f),32,focus=Vector((0,.15,.7)).lerp(Vector((-1.,2.3,1.5)),f*.75),fstop=1.8); ANCH["sp"]=Vector((0,.1,1.2)); ANCH["g"]=Vector((-1.02,2.3,1.9))
    return tick
def sh_end():
    D=room(tube=.5); D["te"]=62; m,h,c=seat(); g,gs=ghost(); d=dust(); cl2=spot((.95,-.9,2.2),(.72,.06,2.05),0,(.75,.90,1.),44,.7,.06); quiet(); a,b=RNG["end"]; ha=w_("s9","हाँ"); off=w_("s9","बंद"); to=w_("s9","तो?"); ck=w_("s9","check"); s0=off-.1
    def ang(t): return 5.5*t if t<s0 else 5.5*s0+5.5*(1-math.exp(-2.6*(t-s0)))/2.6
    def tick(t):
        d(t); D["rotor"].rotation_euler=(0,ang(t),0); dark=(to-.34<t<to-.02); k=.9 if t<s0 else .35 if not dark else .0; f=lights(D,t,k,.7); setE(D["sky"],0. if dark else .85); D["moon"].data.energy=0 if dark else 500; D["lamp"].data.energy=0 if dark or t>=to-.02 else 45; setE(D["bulb"],0 if dark or t>=to-.02 else 26); lab(D["crt"],"E",.0 if dark else 1.6); D["crtl"].data.energy=0 if dark else 6.
        h.rotation_euler=(.10,0,.05*math.sin(t*.6)+.55*sm(pr(t,ck,ck+.5))*(t<off+.6)); near=t>=to-.02; z=sm(pr(t,a,to)); cp=Vector(CAMP).lerp(Vector((1.05,-.55,2.34)),z); sk=.012*math.exp(-3*max(0,t-to))*near
        if near: put(g,(.72,.06-.10*(t-to),.52),1,.06,.10,.38); gs(1.,t*.4,.0,.45); cl2.data.energy=20*(1. if math.sin(t*31)+math.sin(t*17)>-1.1 else .12)
        else: cl2.data.energy=0; put(g,(-.95,3.55,0),1,0,.03,.9); gs(.9*sm(pr(t,off+.3,off+.7))*(not dark),t,.12)
        look(cp+Vector((sk*math.sin(t*50),0,sk*math.cos(t*43))),Vector(CAMQ).lerp(Vector((-.10,3.0,1.05)),z) if not near else Vector((.42,1.2,1.72)),27); ANCH["g"]=Vector((-.95,3.5,1.1)); ANCH["fan"]=Vector((FX,Y1-.1,FZ))
    return tick
BUILD={n:globals()["sh_"+n] for n in NAMES}
if __name__=="__main__":
    OUT=arg("--out",HERE_+"/frames"); os.makedirs(OUT,exist_ok=True); names=NAMES if sys.argv[1]=="all" else sys.argv[1].split(","); stl=arg("--stills",None); pi,pn_=map(int,arg("--part","0/1").split("/"))
    for n in names:
        a,b=RNG[n]; F=list(range(math.ceil(a*FPS-1e-6),math.ceil(b*FPS-1e-6))); an={}
        if stl: F=[int(round(lerp(a,b,float(q))*FPS)) for q in stl.split(",")]
        fn=lambda i:f"{OUT}/"+(f"{n}_{i:05d}.jpg" if stl else f"{i:05d}.jpg"); todo=[i for i in F if stl or not os.path.exists(fn(i))][pi::pn_]
        if not todo and os.path.exists(f"{OUT}/{n}.json"): continue
        tick=BUILD[n](); t0=time.time(); c=L_.S.cycles; c.use_light_tree=False; c.adaptive_threshold=.12; c.adaptive_min_samples=2; L_.S.world.cycles.sampling_method="NONE"
        if "--threads" in sys.argv: L_.S.render.threads_mode="FIXED"; L_.S.render.threads=int(arg("--threads","1"))
        for i in F:
            tick(i/FPS); bpy.context.view_layer.update(); an[i]={k:[round(c,4) for c in world_to_camera_view(L_.S,L_.CAM,Vector(v))] for k,v in ANCH.items()}
            if i in todo and "--dry" not in sys.argv: L_.S.render.filepath=fn(i); L_.S.frame_current=i; L_.S.cycles.seed=i; bpy.ops.render.render(write_still=True)
        json.dump(an,open(f"{OUT}/{n}.json","w")); print(n,len(todo),"frames",round((time.time()-t0)/max(1,len(todo)),2),"s/frame",flush=True)
