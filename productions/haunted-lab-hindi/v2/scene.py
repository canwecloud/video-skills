"""Haunted lab, version 2: every shot moves. Uses the room, people and materials of ../scene.py and adds a swinging lamp, flying paper,
floor mist, living cloth and hair, a fan that comes apart, air particles, a lab that assembles itself and 36 figures in front of a speaker.
python v2/scene.py <shot,shot|all> [--stills 0..1,..] [--w 720] [--spp 3] [--out dir] [--part i/n] [--dry]     resumable"""
import os,sys
H2=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H2+"/..")
import scene as B0
from scene import *
import lib as L_
B0.T=H2+"/tex/"
NAMES=["hook","case","shape","empty","blade","fan","parts","wave","test","end"]
C=CUT; SPLIT=w_("s6","नया")-.12
RNG=dict(hook=(C[0],C[1]),case=(C[1],C[2]),shape=(C[2],C[3]),empty=(C[3],C[4]),blade=(C[4],C[5]),fan=(C[5],SPLIT),parts=(SPLIT,C[6]),wave=(C[6],C[7]),test=(C[7],C[8]),end=(C[8],C[9]))
AMB=(1.,.66,.34)
# ---------------------------------------------------------------- moving things
def hand(t,a=.006): return Vector((a*(math.sin(t*2.1)+.5*math.sin(t*5.3+1)),a*.5*math.sin(t*1.7+2),a*(math.sin(t*1.5+.5)+.5*math.sin(t*4.1))))
def pendant(loc=(.18,2.35,2.70),L=.66,e=120.,col=AMB):
    """enamel lamp on a cable; the whole thing swings from the ceiling, so every shadow in the room moves with it"""
    en=pbr("enamel",(.05,.10,.09),.28,.2,.3,8.,.06,coat=.6); ins=pbr("inner",(.75,.70,.60),.5,0,.1,5.,0); bm=emis("pbulb",col,30.)
    sh=cyl(.20,.15,(0,0,-L-.05),"Z",en,64,r2=.045,cap=False); s2=cyl(.194,.143,(0,0,-L-.052),"Z",ins,64,r2=.040,cap=False); ob=[curve([(0,0,0),(0,0,-L)],.007,pbr("cab",(.01,.01,.01),.5,0,0,3,0),6),sh,s2,cyl(.045,.07,(0,0,-L+.05),"Z",en,32),sphere(.040,(0,0,-L-.075),bm,24)]
    d=bpy.data.lights.new("ps","SPOT"); d.energy=e; d.color=col; d.spot_size=math.radians(128); d.spot_blend=.45; d.shadow_soft_size=.035; o=link("ps",d); o.location=(0,0,-L-.13); ob.append(o); q=lamp((0,0,-L-.16),e*.018,col,.05); ob.append(q); g=group("pend",ob); g.location=loc
    def f(t,on=1.,a=.26,w=2.35,ph=0.,kick=None):
        k=a+(0 if kick is None else .30*math.exp(-.7*max(0,t-kick))*(t>kick)); g.rotation_euler=(k*math.sin(w*t+ph),.55*k*math.sin(w*t*.93+ph+1.1),0); d.energy=e*on; q.data.energy=e*.018*on; setE(bm,30*on+.02)
    return f
def sheets(n,seed,src,wind,t0,spread=.5,life=3.2,size=1.):
    """loose paper lifted by the draught: src start, wind direction, t0 first take-off"""
    R=random.Random(seed); mt=pbr("sheet",(.62,.59,.50),.8,0,.12,5.,0); P=[]
    for i in range(n):
        a,b=.148*size,.21*size; V_=[];F=[]; c=R.uniform(-2.2,2.2); tw=R.uniform(-1.5,1.5)
        for y in range(7):
            for x in range(5): u,v=x/4-.5,y/6-.5; V_.append((u*2*a*.5,v*2*b*.5,c*.5*(u*a)**2*6+tw*u*v*.05+c*.06*v*v))
        for y in range(6):
            for x in range(4): q=y*5+x; F.append((q,q+1,q+6,q+5))
        me=bpy.data.meshes.new("sh"); me.from_pydata(V_,[],F); me.materials.append(mt); o=link("sh",me); smooth(o)
        P.append((o,Vector(src)+Vector((R.uniform(-.25,.25),R.uniform(-.12,.12),.004*i)),Vector(wind)+Vector((R.uniform(-1,1),R.uniform(-.4,.6),R.uniform(-.3,1.)))*spread,t0+R.uniform(0,.9),[R.uniform(2,6)*R.choice((-1,1)) for _ in range(3)],R.uniform(0,6)))
    def f(t):
        for o,p,v,s,r,h in P:
            u=max(0,t-s); o.hide_render=u>life+2; e=1-math.exp(-1.5*u); q=p+Vector((v.x*e*1.1+.16*math.sin(u*2.6+h)*min(1,u),v.y*e*1.3,v.z*e*.9-.42*u*u*.5*min(1,u)+.05*math.sin(u*4+h)*min(1,u))); q.z=max(q.z,.012); k=min(1,u*3); o.location=q; gr=q.z<.02; w=min(u,2.4)
            o.rotation_euler=(.9*math.sin(w*r[0]*.5)*k*(not gr),.8*math.sin(w*r[1]*.45+h)*k*(not gr),h+w*r[2]*.35)
    return f
def mist(e=.03,col=(.45,.68,.85),z=(.06,.16,.28),warm=None):
    """low ground fog: additive drifting sheets, soft at the edges"""
    k=K("mist"); g=k.n("NewGeometry").outputs["Position"]; A=V(k,"E",e); o=[]; ux,uy=k.uv(); ed=k.mul(k.rng(ux,0.,.12),k.rng(ux,1.,.88),k.rng(uy,0.,.1),k.rng(uy,1.,.97)); M=[]
    for s,d in ((1.3,3.),(2.9,2.)):
        mp=k.n("Mapping"); mp.label="drift"; k.l(g,mp.inputs[0]); n=k.n("TexNoise",Scale=s,Detail=d,Distortion=.7); k.l(mp.outputs[0],n.inputs["Vector"]); M.append(mp); o.append(n.outputs[0])
    m=k.fin(k.adds(k.clear(),k.em(col,k.mul(k.rng(k.add(k.mul(o[0],.65),k.mul(o[1],.35)),.44,.68),ed,A))))
    for q in z:
        me=bpy.data.meshes.new("ms"); me.from_pydata([(X0,Y0,q),(X1,Y0,q),(X1,Y1,q),(X0,Y1,q)],[],[(0,1,2,3)]); u=me.uv_layers.new()
        for l,c in zip(me.loops,((0,0),(1,0),(1,1),(0,1))): u.data[l.index].uv=c
        me.materials.append(m); x=link("ms",me); x.visible_shadow=False; x.visible_glossy=False; x.visible_diffuse=False
    def f(t,a=1.):
        lab(m,"E",e*a)
        for i,p in enumerate(M): p.inputs["Location"].default_value=(.10*t*(1-2*i),.22*t*(1+i*.5),.13*t)
    return f
class Swarm:
    """many small balls in one mesh; set(points, radii, colour value 0..1)"""
    def __init__(s,n,mat,seg=1,name="swarm"):
        import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=seg,radius=1); s.b=np.array([v.co[:] for v in bm.verts]); fc=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); s.n=n; m=len(s.b)
        me=bpy.data.meshes.new(name); me.from_pydata(np.zeros((n*m,3)).tolist(),[],(fc[None]+np.arange(n)[:,None,None]*m).reshape(-1,3).tolist()); me.materials.append(mat); s.at=me.attributes.new("c","FLOAT","POINT"); s.o=link(name,me); smooth(s.o); s.me=me; s.o.visible_shadow=False
    def set(s,P,r,c=None):
        s.me.vertices.foreach_set("co",(P[:,None]+s.b[None]*np.broadcast_to(np.asarray(r,float).reshape(-1,1,1),(s.n,1,1))).ravel())
        if c is not None: s.at.data.foreach_set("value",np.repeat(c,len(s.b)).astype(np.float32))
        s.me.update()
def heat(name,lo=(.03,.35,1.),hi=(1.,.10,.04),e=1.6,base=.35):
    """ball colour from the swarm value: cold blue to hot red, glowing with it"""
    k=K(name); c=k.n("Attribute",attribute_name="c").outputs["Fac"]; lw=k.n("LayerWeight",Blend=.5).outputs["Facing"]; return k.fin(k.em(k.mixc(k.rng(c,.1,.9),lo,hi),k.mul(k.add(base,k.mul(c,e)),k.add(1.15,k.mul(lw,-.85)),V(k,"A",1.))))
def swayer(g):
    """gown and hair breathe and trail; returns f(t, strength, lean)"""
    L=[]
    for o in g.children:
        if o.type=="MESH" and o.name.split(".")[0] in("gown","body","hair") and not o.modifiers: P=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",P); L.append((o,P.reshape(-1,3).copy(),o.name.startswith("hair")))
    def f(t,a=1.,lean=(0.,0.)):
        for o,P,h in L:
            z=P[:,2]; q=P.copy(); w=np.clip((1.58-z)/.62,0,1)**1.6*.75 if h else np.clip(1-z/1.40,0,1)**1.5*1.5; ph=z*(5.2 if h else 3.1)
            q[:,0]+=a*w*(.060*np.sin(ph+2.1*t)+.028*np.sin(ph*2.1+3.7*t+P[:,1]*9))+lean[0]*w; q[:,1]+=a*w*(.050*np.sin(ph*.9+1.6*t+1)+.022*np.sin(P[:,0]*14+3.1*t))+lean[1]*w; o.data.vertices.foreach_set("co",q.ravel()); o.data.update()
    return f
def tone(g,c=.13):
    """darker, dirtier cloth; the head disappears behind the hair"""
    hm=bpy.data.materials["ghair"]
    for o in g.children:
        if o.type=="MESH" and o.name.startswith("ghead"): o.data.materials.clear(); o.data.materials.append(hm)
    for n in bpy.data.materials["ghost"].node_tree.nodes:
        if n.type=="BSDF_PRINCIPLED": n.inputs["Base Color"].default_value=(c,c*1.05,c*1.10,1)
def ghost2():
    g,gs=ghost()
    tone(g)
    return g,gs,swayer(g)
def man2():
    """the engineer with real strands of hair, a back seam, a half belt and buttons"""
    m,h=man(); old=[o for o in h.children if o.name.startswith("hair")]
    for o in old: bpy.data.objects.remove(o,do_unlink=True)
    hm=pbr("hair2",(.0075,.0055,.0045),.50,0,.25,20.,0,70.); cap=body([[((0,-.014,.192),(.087,.101,.101)),((0,-.032,.15),(.082,.087,.088))],[((0,-.045,.10),(.062,.050,.045)),((0,-.04,.14),(.072,.060,.05))]],hm,.008,5,"cap"); R=random.Random(7); L=[]
    for q in range(2600):
        a=R.uniform(-math.pi,math.pi); fr=max(0,math.cos(a)); th=math.acos(1-R.random()*(1.25 if fr<.15 else .55)); ln=R.uniform(.35,.62); jj=R.uniform(.3,1.3); az=a+R.uniform(-.12,.12); P=[]
        if fr>.55: th=min(th,.75)
        for u in np.linspace(0,1,5): T_=th+ln*u; A_=az+.35*u*(.5-R.random()*.1); rr=1.05+.085*math.sin(math.pi*min(1,u*.8))*jj; P.append((.087*rr*math.sin(T_)*math.sin(A_),-.016+.103*rr*math.sin(T_)*math.cos(A_),.186+.106*rr*math.cos(T_)))
        rr=R.uniform(.0016,.0032); L.append((P,(lambda rr: (lambda u: rr*(1-.7*u)))(rr),0.,0.))
    st=tubes(L,hm,4,False,"strands"); group("hp",[cap,st],h); ct=bpy.data.materials["coat"]; bt=pbr("btn",(.05,.045,.04),.3,0,0,3,0,coat=.6)
    for o in (rbox(.19,.030,.012,.006,ct),cyl(.008,.006,(-.078,-.010,0),"Y",bt,16),cyl(.008,.006,(.078,-.010,0),"Y",bt,16)): o.location=Vector(o.location)+Vector((0,-.126,.80)); o.parent=m
    sm_=pbr("seam",(.16,.17,.18),.9,0,0,3,0); o=curve([(0,-.112-.012*math.sin((z-.55)*5),z) for z in np.linspace(.56,1.12,14)],.0022,sm_,3); o.parent=m; return m,h
def seat2(x=DX,y=DY-.78):
    m,h=man2(); m.location=(x,y,.02); c=chair(); c.location=(x,y,0); c.rotation_euler=(0,0,.12); return m,h,c
def breathe(m,h,t,turn=0.,nod=.10): m.scale=(1,1,1+.007*math.sin(t*1.9)); m.rotation_euler=(.012*math.sin(t*.9),.010*math.sin(t*.7+1),.02*math.sin(t*.6)); h.rotation_euler=(nod+.03*math.sin(t*1.1),.02*math.sin(t*.8),.07*math.sin(t*.63)+turn)
def crtpulse(D,t): D["crtl"].data.energy=6.*(1+.10*math.sin(t*37)+.25*(t*1.2%1<.12)); lab(D["crt"],"E",1.5+.25*math.sin(t*44))
def gpath(t,K_):
    """the figure never walks: it is simply nearer after each drop of the light. Returns position, turn, dark?"""
    p=K_[0][1:]; dk=False
    for q in K_:
        if t>=q[0]: p=q[1:]
        if q is not K_[0] and q[0]-.07<=t<q[0]+.02: dk=True
    return p[0],p[1],dk
# ---------------------------------------------------------------- shots
P0,Q0=Vector((1.30,-1.05,2.34)),Vector((-.10,3.0,1.06))
def lights(D,t,k=1.,s=0.):
    f=flick(t,s)*k; D["tube"].data.energy=D.get("te",26)*f; setE(D["tubem"],D.get("tg",1.5)*f); return f
def labset(e=95.,te=9.,tube=.25,dens=.055,loc=(.18,2.35,2.70),L=.66):
    D=room(tube=tube,dens=dens); D["te"]=te; f=pendant(loc,L,e); return D,f
def sh_hook():
    D,pf=labset(); m,h,c=seat2(); g,gs,gw=ghost2(); d=dust(170,.13); ms=mist(.022); a,b=RNG["hook"]; w=w_("s1","कोई"); u=w_("s1","फिर"); s=w_("s1","देख"); pp=sheets(9,5,(DX-.28,DY-.12,.76),(-.5,-2.0,.95),.25); quiet(); KG=[(0,(-.95,3.50,0),.9),(s-.02,(-.72,2.95,0),.55),(s+.36,(-.28,2.50,0),.35)]
    def tick(t):
        d(t); pp(t); ms(t); D["rotor"].rotation_euler=(0,t*6.5,0); gp,gr,dk=gpath(t,KG); on=(1. if t<u-.1 else .55 if t<w-.05 else .9)*flick(t,1.55)*(.04 if dk or w-.16<t<w-.06 else 1); pf(t,on,kick=u); lights(D,t,on,1.55); breathe(m,h,t); crtpulse(D,t)
        put(g,gp,1,0,.03,gr); gs(0. if t<w-.10 or dk else 1.,t,.10,.50); gw(t,1.1); D["door"].rotation_euler=(0,0,.25+.75*sm(pr(t,u,b))); z=sm(pr(t,-.6,b+.3)); look(P0.lerp(Vector((.98,.10,1.92)),z)+hand(t,.008),Q0.lerp(Vector((-.02,3.,1.16)),z),lerp(26,29,z),roll=.045*math.sin(t*.9)*z)
        ANCH["g"]=Vector(gp)+Vector((0,0,1.1)); ANCH["gt"]=Vector(gp)+Vector((0,0,1.84)); ANCH["gb"]=Vector(gp)+Vector((0,0,.10)); ANCH["m"]=Vector((DX,DY-.78,1.36))
    return tick
def sh_case():
    """evidence board: the file slides in, photos land, red string runs between pins, a real stamp comes down"""
    L_.FOG=None; reset(.35); world((.002,.003,.005),1.); ds=pbr("desk",(.070,.042,.024),.38,0,.5,3.,.10,coat=.2); o=rbox(7,7,.1,.01,ds); o.location=(0,.05,0); a,b=RNG["case"]; s=a+.62
    fm=pbr("fold",(.42,.29,.14),.75,0,.22,3.5,.12,26.); f=rbox(1.62,2.15,.02,.03,fm); q=rbox(.55,.16,.018,.03,fm); q.location=(.38,0,1.14); p=face(1.50,2.03,imgmat("case.png",.02,.8,"case"),-.014); fg=group("file",[f,q,p]); cl_=STEEL((.6,.62,.64),.22)
    st=imgmat("stamp.png",.0,.8,"stampm"); k=K("st"); i=k.n("TexImage"); i.image=bpy.data.images.load(B0.T+"stamp.png",check_existing=True); k.l(k.n("TexCoord").outputs["UV"],i.inputs[0]); df=k.n("BsdfDiffuse"); df.inputs[0].default_value=(.55,.02,.015,1); sp=face(1.02,.34,k.fin(k.mixs(k.mul(i.outputs["Alpha"],.92),k.clear(),df.outputs[0]))); sp.visible_shadow=False; sp.location=(.16,-.050,-.55); sp.rotation_euler=(0,.16,0)
    wd=pbr("hndl",(.22,.075,.025),.22,0,.4,5.,.05,coat=.8); tool=group("tool",[rbox(1.10,.40,.10,.02,wd),cyl(.075,.34,(0,-.20,0),"Y",wd,48,r2=.055),sphere(.125,(0,-.42,0),wd,40)]); rb=rbox(1.06,.36,.035,.01,pbr("rubber",(.25,.02,.015),.6,0,.1,5.,0)); rb.location=(0,.065,0); rb.parent=tool
    wh=pbr("pola",(.72,.70,.64),.45,0,.08,5.,0,coat=.2); pin=pbr("pin",(.65,.02,.015),.18,0,0,3,0,coat=1.); PH=[]
    for n,(img,x,z,r,sc,t0) in enumerate((("plan.png",-.36,.52,-.07,.80,.04),("ph0.jpg",.74,.78,.13,.74,.16),("ph1.jpg",-.66,-.42,.10,.66,.30),("ph2.jpg",.82,-.20,-.12,.62,.42))):
        e=group("ph",[rbox(.74,.72,.012,.010,wh),face(.64,.54,imgmat(img,.06,.3,f"im{n}"),-.008)]); e.children[1].location.z=.045; pb=group("pn",[sphere(.030,(0,-.050,.31),pin,20),cyl(.007,.06,(0,-.02,.31),"Y",cl_,10)],e); PH.append((e,Vector((x,-.05-.012*n,z)),r,sc,a+t0))
    tip=lambda e: Vector((e[1].x-.31*e[3]*math.sin(-e[2])*-1,e[1].y-.045,e[1].z+.31*e[3]*math.cos(e[2]))); rd=pbr("yarn",(.60,.012,.010),.8,0,.2,30.,.3,90.); SL=[]
    for (i0,i1,t0) in ((0,1,.62),(0,2,.78),(1,3,.92),(2,3,1.1)):
        A,B_=tip(PH[i0]),tip(PH[i1]); o=curve([A.lerp(B_,u)+Vector((0,-.01,-.05*math.sin(math.pi*u))) for u in np.linspace(0,1,24)],.0075,rd,4); o.data.bevel_factor_mapping_end="SPLINE"; SL.append((o,a+t0))
    lt=spot((-1.1,-2.4,1.8),(0,0,.1),190,WARM,64,.9,.10); r2=spot((2.2,-1.6,-1.4),(.2,0,0),60,COLD,60,.9,.3); d=merged([((random.Random(i).uniform(-1.3,1.3),random.Random(i+99).uniform(-2.6,-.2),random.Random(i+7).uniform(-1.8,1.8)),.0045) for i in range(110)],halo("dst",(1.,.8,.55),.25,1.5)); d.visible_shadow=False; quiet()
    def tick(t):
        e=spr(t,a-.14,7,6); put(fg,(-.25*(1-e),-.02,-2.2*(1-e)),1,0,.55*(1-e)-.02,0); hide(sp,t<s+.09)
        for ob,P,r,sc,t0 in PH: e=eo(pr(t,t0,t0+.26)); w=math.sin(t*30)*.03*math.exp(-9*max(0,t-t0-.26)); put(ob,P+Vector((1.5*(1-e)*(1 if P.x>0 else -1),-.8*(1-e),.5*(1-e))),sc,(.9+w*3)*(1-e)+w,r+1.1*(1-e)*(1 if P.x>0 else -1),0); hide(ob,t<t0)
        for o,t0 in SL: o.data.bevel_factor_end=max(.001,sm(pr(t,t0,t0+.30))); o.hide_render=t<t0
        dn=pr(t,s-.22,s+.07)**2.2; up=sm(pr(t,s+.16,s+.55)); put(tool,(.16+.9*(1-dn)+1.7*up,-.15-.95*(1-dn)-1.0*up,-.55-.75*(1-dn)-.5*up),1,-.3*(1-dn)+.5*up,.16+.5*up,0); hide(tool,t>s+.56 or t<s-.3)
        sh=.030*math.exp(-9*max(0,t-s-.08))*math.sin(70*t)*(t>s+.08); lt.data.energy=190*(.88+.12*flick(t,2.)); lt.location.x=-1.1+.35*math.sin(t*1.6); d.location=(.1*math.sin(t*.6),0,.08*t%1*.3); z=sm(pr(t,a-.3,b+.2)); look(Vector((.95-1.25*z+sh,-3.1-.35*math.sin(math.pi*z),-.85+1.05*z+sh))+hand(t,.01),(.10-.06*z+sh,0,-.10+.10*z),36,roll=-.13+.17*z,focus=(0,-.03,.05),fstop=2.2)
    return tick
def sh_shape():
    D,pf=labset(85,8,loc=(-.02,3.15,2.70),L=.50); m,h,c=seat2(); g,gs,gw=ghost2(); d=dust(170,.14); ms=mist(.022); rim=spot((-1.25,2.3,2.4),(DX,DY-.8,1.1),45,COLD,40,.8,.1); a,b=RNG["shape"]; w=w_("s3","आँख"); s=w_("s3","साया"); cd=w_("s3","ठंडा"); pp=sheets(5,11,(DX-.3,DY-.1,.76),(-.9,-1.2,.8),cd); quiet()
    KG=[(0,(-.98,3.55,0),.6),(s-.25,(-.84,3.05,0),.45),(s+.18,(-.40,2.78,0),.30)]
    def tick(t):
        d(t); pp(t); ms(t,1+.8*pr(t,w,b)); D["rotor"].rotation_euler=(0,t*6.5,0); gp,gr,dk=gpath(t,KG); on=(1. if t<w-.2 else .55)*flick(t,1.9)*(.03 if dk or w-.24<t<w-.14 else 1); pf(t,on,a=.20,kick=w-.2); lights(D,t,on,1.9); sh=.007*math.sin(t*38)*pr(t,cd,cd+.3)*(1-pr(t,w,w+.3)); breathe(m,h,t,.26*sm(pr(t,s,b)),.13+sh*2); m.location.x=DX+sh*.5; crtpulse(D,t)
        gs(0. if dk else .97*sm(pr(t,w-.14,w+.7)),t,.12,.5); put(g,gp,1,0,.05,gr); gw(t,1.2); z=sm(pr(t,a-.2,b+.2)); f=sm(pr(t,w-.3,w+.4)); an=lerp(.56,-.02,z); r=lerp(1.66,1.62,z); look(Vector((DX+r*math.sin(an),DY-.78-r*math.cos(an),lerp(1.26,1.60,z)))+hand(t,.006),(lerp(.36,-.02,f),lerp(2.6,3.,f),lerp(1.22,1.28,f)),34,roll=-.06*math.sin(math.pi*z),focus=Vector((DX,DY-.8,1.3)).lerp(Vector((gp[0],gp[1],1.5)),f),fstop=1.6); ANCH["g"]=Vector(gp)+Vector((0,0,1.5))
    return tick
def sh_empty():
    D,pf=labset(80,6); g,gs,gw=ghost2(); d=dust(220,.20); ms=mist(.03); tl_=spot((.5,1.2,1.5),(-.9,4.,1.2),0,(1.,.90,.74),34,.55,.03); a,b=RNG["empty"]; w=w_("s4","मुड़कर"); n=w_("s4","कोई"); pp=sheets(12,21,(-.9,3.5,2.3),(.5,-.9,.1),w-.5,.7); quiet()
    def tick(t):
        d(t); pp(t); ms(t); D["rotor"].rotation_euler=(0,t*6.5,0); on=.35 if t<w else .10; pf(t,on*flick(t,4.2),a=.35); lights(D,t,on,4.2); k=eo(pr(t,w-.12,w+.34)); crtpulse(D,t); gs(.97*(1-sm(pr(t,w+.04,w+.34))),t*(1+2*k),.12,.6); put(g,(-.80,3.00+.5*k,0),1,0,.05,.5); gw(t,1+2*k,(.25*k,.4*k))
        z=pr(t,w+.3,b); sw=.16*math.sin((t-w)*2.1)*pr(t,w+.3,w+.7); tx=lerp(.75,-.93,k)+sw; tz=1.22+.05*math.sin(t*2.3); D["door"].rotation_euler=(0,0,.95-.92*sm(pr(t,n+.05,n+.28))+.02*math.sin(t*60)*math.exp(-9*max(0,t-n-.28))*(t>n+.28)); j=.012*math.exp(-7*max(0,t-n-.27))*(t>n+.27)
        cam=Vector((.70-.55*sm(z),1.05+1.05*sm(z),1.48))+hand(t,.012)+Vector((j*math.sin(t*70),0,j*math.cos(t*61))); look(cam,(tx,4.,tz),30,roll=-.16*math.sin(math.pi*k)+.03*math.sin(t*2),focus=(-.9,4.,1.2),fstop=2.2); tl_.location=cam+Vector((-.05,.05,-.10)); tl_.rotation_euler=(Vector((tx+.05*math.sin(t*3),4.,tz-.05+.03*math.sin(t*4.1)))-tl_.location).to_track_quat("-Z","Y").to_euler(); tl_.data.energy=150*k*(.25 if n+.27<t<n+.34 else 1)
    return tick
def rev(prof,mat,seg=48,name="rev"):
    """surface of revolution about Z from (radius, height) pairs"""
    V_=[(r*math.cos(i/seg*2*math.pi),r*math.sin(i/seg*2*math.pi),z) for r,z in prof for i in range(seg)]; F=[(j*seg+i,j*seg+(i+1)%seg,(j+1)*seg+(i+1)%seg,(j+1)*seg+i) for j in range(len(prof)-1) for i in range(seg)]; me=bpy.data.meshes.new(name); me.from_pydata(V_,[],F); me.materials.append(mat); o=link(name,me); return smooth(o)
def sh_blade():
    """the foil, next day: the camera circles it while a glass of water starts to shiver first"""
    tick0=B0.sh_blade(); a,b=RNG["blade"]; w=w_("s5","कसी"); s=w_("s5","अपने"); pf=pendant((-.55,1.9,2.70),.60,90.); pf(a); ms=mist(.03)
    gx,gy,gz=-.30,.27,.882; kg=K("glass"); lw=kg.n("LayerWeight",Blend=.25).outputs["Facing"]; gg=kg.n("BsdfGlossy",Roughness=.04); gm=kg.fin(kg.mixs(kg.rng(lw,.35,1.,.06,.85),kg.clear((.90,.96,.97)),gg.outputs[0])); gl=rev([(.0,.004),(.040,.004),(.046,.16),(.050,.16),(.044,0),(0.,0.)],gm); gl.location=(gx,gy,gz); gl.visible_shadow=False; k=K("water"); g2_=k.n("BsdfGlossy",Roughness=.03); l2_=k.n("LayerWeight",Blend=.3).outputs["Facing"]; wm=k.fin(k.mixs(k.rng(l2_,.1,1.,.22,.9),k.clear((.50,.74,.80)),g2_.outputs[0])); NR,NA=26,48; ww=rev([(.0425*(i/NR)+1e-5,0) for i in range(NR+1)],wm,NA,"water"); ww.location=(gx,gy,gz+.115); wb=rev([(.0395,.006),(.0425,.114)],wm,48); wb.location=(gx,gy,gz); rr=np.repeat(np.arange(NR+1)/NR,NA); base=np.empty((NR+1)*NA*3); ww.data.vertices.foreach_get("co",base); base=base.reshape(-1,3)
    bo=[pbr(f"bk{i}",c,.6,0,.2,6.,.1) for i,c in enumerate(((.20,.03,.02),(.03,.07,.12)))]
    for i in range(2): q=rbox(.26,.035,.19,.004,bo[i]); q.location=(.34,.36,.90+.036*i) if 0 else (-.62,.52,.90+.036*i); q.rotation_euler=(0,0,.2-.35*i)
    quiet()
    def tick(t):
        tick0(t); pf(t,.9,a=.22); ms(t); A=.0016*sm(pr(t,a+.5,w))+.0052*sm(pr(t,s-.2,s+.6)); q=base.copy(); q[:,2]=A*np.cos(rr*19-t*31)*(1-.35*rr)+.4*A*np.cos(rr*34-t*52); ww.data.vertices.foreach_set("co",q.ravel()); ww.data.update(); sh=cl(A/.006)
        z=sm(pr(t,a-.1,b+.25)); r=eo(pr(t,w-.25,w+.45)); an=lerp(-.62,.50,z); R=lerp(.98,1.95,r); j=.005*sh; look((R*math.sin(an)+j*math.sin(t*67),.5-R*math.cos(an),lerp(1.16,1.50,r)+j*math.cos(t*59)),(lerp(-.19,.0,r),.5-.16*(1-r),lerp(1.03,1.62,r)),36,roll=.05-.10*z,focus=Vector((gx,gy,1.0)).lerp(Vector((0,.5,1.6)),r),fstop=lerp(5.,1.6,r))
    return tick
def sh_fan():
    tick0=B0.sh_fan(); a,b=RNG["fan"]; no=w_("s6","नहीं"); g=bpy.data.objects["gh"]; gw=swayer(g); ms=mist(.028); pp=sheets(16,31,(FX-.1,Y1-.5,1.5),(-.35,-2.6,.55),no-.05,.8); tone(g,.2)
    quiet()
    def tick(t):
        tick0(t); gw(t,1.2); ms(t,1+.8*(t>no)); pp(t); u=pr(t,a,no); z=sm(pr(t,no-.05,b+.05)); j=.02*math.exp(-6*max(0,t-no))*(t>no); p=Vector((.62-.32*sm(u),-.15+.75*sm(u),1.10)).lerp(Vector((FX-.10,2.55,1.98)),z**1.3)+Vector((j*math.sin(t*64),0,j*math.cos(t*57)))+hand(t,.006); look(p,Vector((.42,4.,1.50)).lerp(Vector((FX,4.2,2.06)),z),lerp(33,35,z),roll=.10*math.sin(math.pi*z)-.05*(1-u),focus=(.4,3.,1.5) if t<no else (FX,Y1,FZ),fstop=2.2); ANCH["fan"]=Vector((FX,Y1-.1,FZ))
    return tick
def sh_parts():
    """the new fan floats out of the wall, comes apart, goes back together and starts to push the air"""
    L_.FOG=None; reset(.55); world((.0035,.006,.010),1.); a,b=RNG["parts"]; v=w_("s6","आवाज़"); k_=w_("s6","कान"); ch=[]; gr0=B0.group; B0.group=lambda n,o,p=None: (ch.extend(o) if n=="fan" else None,gr0(n,o,p))[1]; F_,rot=B0.fan(); B0.group=gr0; st=bpy.data.materials["steel"]
    GR=dict(rot=[ch[0]],ring=[ch[1]],back=[ch[2],ch[20]]+ch[16:20],guard=ch[3:16],scr=ch[21:25]); cu=pbr("copper",(.80,.34,.13),.28,1.,.2,8.,.1); dk=pbr("motor",(.040,.046,.055),.38,.7,.3,6.,.06,coat=.3); red=pbr("label",(.50,.03,.02),.35,0,.1,5.,0,coat=.4)
    mo=[cyl(.115,.24,(0,0,0),"Y",dk,48,bevel=.012),cyl(.02,.5,(0,-.12,0),"Y",STEEL((.7,.72,.75),.15),24),cyl(.118,.05,(0,.02,0),"Y",red,48)]
    for i in range(20): q=box(-.005,.005,-.10,.10,.112,.150,dk,.001); q.rotation_euler=(0,i*2*math.pi/20,0); q.location=(.131*math.sin(i*2*math.pi/20),0,.131*math.cos(i*2*math.pi/20)); mo.append(q)
    coil=[]
    for i in range(8): an=i*math.pi/4; coil.append(curve([((.085+.030*math.cos(u))*math.sin(an+.22*math.sin(u)),.055*math.sin(u)*1.5,(.085+.030*math.cos(u))*math.cos(an+.22*math.sin(u))) for u in np.linspace(0,2*math.pi,26)[:-1]],.0115,cu,6,True))
    br=[]; fr=FR+.05
    for r in (.0,math.pi/2): q=rbox(2*fr,.06,.03,.008,st); q.rotation_euler=(0,r+math.pi/4,0); br.append(q)
    br.append(cyl(.14,.04,(0,0,0),"Y",st,48,bevel=.006)); gm,gc,gb=group("motor",mo,F_),group("coil",coil,F_),group("brk",br,F_)
    OFF=dict(scr=-1.30,guard=-.98,ring=-.66,rot=-.34,back=.0,coil=.42,motor=.78,brk=1.16); base={o:o.location.copy() for L in GR.values() for o in L}
    bg=K("bg"); ux,uy=bg.uv(); rr=bg.add(bg.mul(bg.add(ux,-.5),bg.add(ux,-.5)),bg.mul(bg.add(uy,-.5),bg.add(uy,-.5))); bgm=bg.fin(bg.em(bg.mixc(bg.rng(rr,.0,.10),(.006,.017,.027),(.0006,.0010,.002)),V(bg,"E",1.))); q=face(16,16,bgm); q.location=(0,6,0)
    for l in ((area((-2.2,-2.4,2.6),(0,0,0),1.4,190,(.62,.82,1.))),(area((2.6,.8,-.6),(0,0,0),1.6,210,(1.,.30,.10))),(area((0,2.4,2.8),(0,0,0),1.2,160,CYN))): pass
    N_=1500; R=np.random.RandomState(4); th=R.uniform(0,2*np.pi,N_); rad=.25+1.55*np.sqrt(R.uniform(0,1,N_)); dep=R.uniform(0,3.3,N_); hm=heat("air",(.05,.45,1.),(1.,.20,.05),.75,.16); sw=Swarm(N_,hm,2); wm_=[glowm(f"wv{i}",CYN) for i in range(6)]; wv=[curve([(math.cos(q/96*2*math.pi),0,math.sin(q/96*2*math.pi)) for q in range(96)],.008,x,4,True) for x in wm_]; gs_=group("air",[sw.o]+wv); quiet(("none",))
    for o in wv: o.visible_shadow=False
    def tick(t):
        ex=spr(t,a+.22,6.,5.)*(1-sm(pr(t,v-.50,v-.06))); hit=math.exp(-10*max(0,t-v+.06))*(t>v-.06); on=sm(pr(t,v-.06,v+.5)); an=2.2*(t-a)+7.5*max(0,t-v+.06)
        for n,L in GR.items():
            for i,o in enumerate(L): o.location=base[o]+Vector((0,OFF[n]*ex,0))+(Vector((base[o].x*.35*ex,0,base[o].z*.35*ex)) if n=="scr" else Vector((0,0,0)))
        for o in GR["scr"]: o.rotation_euler=(0,9*ex,0)
        rot.rotation_euler=(0,an,0); gc.location=(0,.02+OFF["coil"]*ex,0); gm.location=(0,.10+OFF["motor"]*ex,0); gb.location=(0,.20+OFF["brk"]*ex,0); gc.rotation_euler=(0,-.8*ex,0); gb.rotation_euler=(0,.5*ex,0)
        z=sm(pr(t,a,a+.9)); z2=sm(pr(t,v-.5,v+.1)); tx,tz=lerp(0,.80,z)*(1-z2)+.10*z2,lerp(0,-.50,z)*(1-z2)+(-.16+.20*pr(t,v,b))*z2; vb=.006*on*math.sin(t*95); F_.rotation_euler=(tx,0,tz+.25*(t-a)*(1-z2)*ex); F_.location=(vb,0,.06*math.sin(t*1.3)+.05*hit); gs_.rotation_euler=F_.rotation_euler; gs_.location=F_.location
        ph=2*np.pi*(dep*.95-1.9*(t-v)); act=np.clip(((t-v)*2.1-dep)*2.5,0,1)*on; s=np.sin(ph)*act; P=np.stack([(rad*(1+.10*dep))*np.cos(th+.05*t),-(dep+.16*np.cos(ph)*act)-.1,(rad*(1+.10*dep))*np.sin(th+.05*t)],1); sw.set(P,(.0075+.012*np.clip(s,0,1))*(.35+.65*sm(pr(t,a,a+.6))),np.clip(s,0,1)); lab(hm,"A",.45+.9*on)
        for i,o in enumerate(wv): u=((t-v)*.63+i/6)%1; born=t-u/.63>v-.08; put(o,(0,-.15-3.2*u,0),.44+.95*u); o.hide_render=t<v or not born; lab(wm_[i],"E",1.0*(1-u)**1.2*min(1,u*8))
        d=lerp(1.75,3.4,sm(pr(t,a-.05,a+.62))); d=lerp(d,2.75,z2); d=lerp(d,2.25,sm(pr(t,k_-.2,b+.3))); look(Vector((.0+.5*math.sin((t-a)*.55)*z,-d,.10+.25*z*(1-z2)))+hand(t,.006)+Vector((vb*1.5,0,hit*.02*math.sin(t*60))),(0,0,.02),34,roll=.05*math.sin((t-a)*1.1),focus=(0,-.3,0),fstop=3.5)
        M=F_.matrix_world if 0 else Matrix.LocRotScale(F_.location,F_.rotation_euler,None)
        for n in ("guard","rot","coil","motor","brk"): ANCH[n]=M@Vector(({"guard":-.34,"rot":.34,"coil":-.12,"motor":.14,"brk":-.34}[n],OFF[n]*ex+(.10 if n=="motor" else 0),0))
        ANCH["fan"]=Vector(F_.location)
    return tick
def sh_wave():
    """the lab drops together like a model; then the air inside it starts to swing, hardest at the desk; the figure comes apart"""
    before=None; tick0=B0.sh_wave(); a,b=RNG["wave"]; i0=w_("s7","करीब"); fx=w_("s7","बदली"); go=w_("s7","गायब"); g=bpy.data.objects["gh"]; gw=swayer(g); top=[o for o in bpy.context.scene.objects if o.parent is None and o.type in("MESH","CURVE","EMPTY") and o.name.split(".")[0] not in("sheet","gh","face")]; R=random.Random(5); IN=[]
    tone(g,.22)
    bpy.context.view_layer.update()
    for o in top:
        bb=[o.matrix_world@Vector(c) for c in o.bound_box] if o.type!="EMPTY" else [o.matrix_world.translation]; cz=sum(p.z for p in bb)/len(bb); cy=sum(p.y for p in bb)/len(bb); IN.append((o,o.location.copy(),.05+.28*(cy-Y0)/(Y1-Y0)+.06*max(0,cz)+R.uniform(0,.05),cz<0))
    NX,NY,NZ=8,26,5; rs=np.random.RandomState(3); G=np.stack(np.meshgrid(np.linspace(X0+.22,X1-.22,NX),np.linspace(Y0+.2,Y1-.2,NY),np.linspace(.35,2.35,NZ),indexing="ij"),-1).reshape(-1,3)+rs.uniform(-.07,.07,(NX*NY*NZ,3)); hm=heat("airw",(.04,.40,1.),(1.,.10,.03),.9,.22); sw=Swarm(len(G),hm); env=np.sin(np.pi*(G[:,1]-Y0)/(Y1-Y0))
    gown=next(o for o in g.children if o.name.startswith("gown")); P=np.empty(len(gown.data.vertices)*3,np.float32); gown.data.vertices.foreach_get("co",P); P=P.reshape(-1,3); pk=rs.choice(len(P),1500); D0=P[pk]; hd=rs.normal(0,1,(260,3)); hd=hd/np.linalg.norm(hd,axis=1)[:,None]*(.10,.11,.16)+(0,-.02,1.60); D0=np.vstack([D0,hd]); cs,sn=math.cos(.5),math.sin(.5); D0=np.stack([D0[:,0]*cs-D0[:,1]*sn-.55,D0[:,0]*sn+D0[:,1]*cs+.30,D0[:,2]],1); am=heat("ash",(.30,.42,.52),(.75,.95,1.),.9,.7); ash=Swarm(len(D0),am); rn=rs.uniform(0,1,(len(D0),4)); quiet()
    def tick(t):
        tick0(t); gw(t,1.)
        for o,p,dl,fl in IN: e=eo(pr(t,a-.22+dl,a+.26+dl)); o.location=p+Vector((0,0,(-1 if fl else 1)*3.0*(1-e)))
        A=eo(pr(t,i0-.3,i0+.7))*(1-sm(pr(t,fx+.05,fx+1.0))); s=math.sin(2*math.pi*1.55*(t-i0)); Q=G.copy(); Q[:,1]+=.30*A*env*s; Q[:,2]+=.05*np.sin(t*1.3+G[:,0]*3+G[:,1]); w=np.clip(A*env,0,1); sw.set(Q,(.011+.020*w*(.6+.4*abs(s)))*sm(pr(t,a+.1,i0+.2)),w); lab(hm,"A",.25+.9*cl(A))
        u=np.clip((t-(go-.42)-.55*(1-D0[:,2]/1.8)-.12*rn[:,0])/.95,0,1); on=u>0; X=D0+np.stack([u*(.5+.9*rn[:,1])*.8+.10*np.sin(6*u+9*rn[:,2])*u,-.5*u*rn[:,3],u*u*(.5+1.1*rn[:,2])],1); ash.set(X,np.where(on,(.004+.009*rn[:,3])*(1-u)**.8,0.),1-u); ash.o.hide_render=t<go-.45
        z=sm(pr(t,a-.25,b+.25)); an=lerp(-.50,.36,z); R_=lerp(11.9,11.0,z); el_=lerp(.84,.93,math.sin(math.pi*z)); look((R_*math.cos(el_)*math.sin(an),.2-R_*math.cos(el_)*math.cos(an),.6+R_*math.sin(el_)),(.0,.20,.62),lerp(40,42,z),roll=.04*math.sin(t*.8)); ANCH["peak"]=Vector((.0,.3,1.95))
    return tick
def sh_test():
    """36 small figures in front of a loudspeaker that plays a tone nobody hears"""
    tick0=B0.sh_test(); a,b=RNG["test"]; s=w_("s8","ऐसी"); q_=w_("s8","साया"); up=w_("s8","stress"); g=bpy.data.objects["gh"]; gw=swayer(g); tone(g,.2)
    k=K("pawn"); oc=k.n("ObjectInfo").outputs["Color"]; al=k.n("ObjectInfo").outputs["Alpha"]; lw=k.n("LayerWeight",Blend=.35).outputs["Facing"]; p=k.n("BsdfPrincipled",Roughness=.24); p.inputs["Coat Weight"].default_value=.7; k.l(oc,p.inputs["Base Color"]); pm=k.fin(k.adds(p.outputs[0],k.em(oc,k.mul(al,k.add(.25,k.mul(lw,1.6))))))
    hdp=[(.046*math.sin(x),.285+.046*-math.cos(x)) for x in np.linspace(.45,math.pi,12)]; prof=[(0,0),(.075,0),(.078,.012),(.062,.030),(.044,.075),(.036,.14),(.040,.185),(.052,.205),(.046,.222),(.024,.236)]+hdp; b0=rev(prof,pm,32,"pawn"); pn=[b0]
    for i in range(35): o=bpy.data.objects.new("pawn",b0.data); bpy.context.scene.collection.objects.link(o); pn.append(o)
    R=random.Random(8); PP=[]
    for i,o in enumerate(pn): x,y=(i%6-2.5)*.30,-.42-(i//6)*.30; PP.append((o,Vector((x+R.uniform(-.03,.03),y+R.uniform(-.03,.03),0)),R.uniform(.35,1.),R.uniform(0,6),a+.05+.018*((i%6)+(i//6)*2)+R.uniform(0,.05)))
    ms=mist(.02,z=(.03,.08)); spot((.3,-2.2,2.5),(0,-1.1,0),120,(.75,.90,1.),60,.9,.12); quiet()
    def tick(t):
        tick0(t); gw(t,1.); ms(t); D_=sm(pr(t,s+.2,up+.5))
        for o,p,lv,ph,t0 in PP:
            dl=(-.2-p.y)*.22; x=sm(pr(t,s+dl+.25,up+.25+dl))*lv; e=spr(t,t0,8,9); buzz=.006*x*math.sin(t*71+ph); put(o,(p.x+buzz,p.y,.9*(1-e) if e<1 else .02*(1-e)),1,.10*x*math.sin(t*5+ph),.08*x*math.sin(t*6.3+ph),0); o.hide_render=t<t0; c=Vector((.10,.32,.42)).lerp(Vector((.95,.10,.03)),x); o.color=(*c,.10+.75*x)
        z=sm(pr(t,a-.1,s+.9)); z2=sm(pr(t,up-.3,b+.4)); f=sm(pr(t,q_-.4,q_+.3)); cam=Vector((-.95,-2.70,.30)).lerp(Vector((.55,-3.25,1.55)),z).lerp(Vector((-.35,-3.05,1.95)),z2); th=.006*D_*(1-f)*math.sin(t*27); look(cam+hand(t,.006)+Vector((th,0,th)),Vector((.05,.2,.42)).lerp(Vector((0,-.1,.56)),z).lerp(Vector((-.10,.1,.66)),f),lerp(28,31,z),roll=.06*(1-z)-.04*z2,focus=Vector((-.3,-1.4,.25)).lerp(Vector((0,0,.5)),z),fstop=2.6)
    return tick
def sh_end():
    D,pf=labset(); m,h,c=seat2(); g,gs,gw=ghost2(); d=dust(170,.13); ms=mist(.022); cl2=spot((.45,-.75,2.35),(.80,.30,1.85),0,(.75,.90,1.),44,.7,.06); a,b=RNG["end"]; off=w_("s9","बंद"); to=w_("s9","तो?"); ck=w_("s9","check"); fo=w_("s9","follow"); dr=w_("s9","डर"); s0=off-.1; pp=sheets(9,5,(DX-.28,DY-.12,.76),(-.5,-2.0,.95),a+.4); p2=sheets(6,15,(DX-.28,DY-.12,.76),(-.9,-1.4,.8),dr); quiet(); KG=[(0,(-.95,3.55,0),.9),(off+.36,(-.70,2.95,0),.6),(off+.52,(-.30,2.45,0),.4)]
    ang=lambda t: 6.5*t if t<s0 else 6.5*s0+6.5*(1-math.exp(-2.6*(t-s0)))/2.6
    def tick(t):
        d(t); pp(t); p2(t); ms(t,1+pr(t,off,to)); D["rotor"].rotation_euler=(0,ang(t),0); near=t>=to-.02; gp,gr,dk=gpath(t,KG); dark=(to-.34<t<to-.02); on=0. if dark else (.95 if t<s0 else .45)*flick(t,.7)*(.04 if dk or off+.12<t<off+.22 else 1); pf(t,on*(0.15 if near else 1),a=.26 if t<s0 else .10,ph=-a*2.35,kick=to-.02); lights(D,t,on,.7); setE(D["sky"],0. if dark else .85); D["moon"].data.energy=0 if dark else 500; D["lamp"].data.energy=0 if dark or near else 45; setE(D["bulb"],0 if dark or near else 26)
        breathe(m,h,t,.60*sm(pr(t,ck,ck+.5))*(t<off+.6)); crtpulse(D,t); z=sm(pr(t,a-.5,to)); cp=P0.lerp(Vector((1.08,-.45,2.16)),z)+hand(t,.008); u=max(0,t-to+.02); sk=.030*math.exp(-3*u)*near
        if dark: lab(D["crt"],"E",0.); D["crtl"].data.energy=0
        if near: e=1-math.exp(-11*u); put(g,(lerp(.45,.71,e),lerp(1.5,.34,e)-.10*u,lerp(.12,.30,e)),1,.03+.03*e,.10*math.sin(t*9)*math.exp(-3*u)+.08,.36); gs(1.,t*.4,.02,.40); gw(t*1.6,1.1,(.03*math.sin(t*12),.10*(1-e))); cl2.data.energy=34*(1. if math.sin(t*31)+math.sin(t*17)>-1.1 else .10)
        else: cl2.data.energy=0; put(g,gp,1,0,.03,gr); gs(0. if dark or dk or t<off+.22 else 1.,t,.12,.5); gw(t,1.1)
        look(cp+Vector((sk*math.sin(t*50),0,sk*math.cos(t*43))),Q0.lerp(Vector((-.04,3.0,1.10)),z) if not near else Vector((.44,1.2,1.62)),26 if not near else lerp(26,30,cl(u*1.2)),roll=.045*math.sin(t*.9)*z*(not near)+.09*math.sin(t*23)*math.exp(-4*u)*near); ANCH["g"]=Vector(gp)+Vector((0,0,1.1)); ANCH["fan"]=Vector((FX,Y1-.1,FZ))
    return tick
if __name__=="__main__":
    OUT=arg("--out",H2+"/frames"); os.makedirs(OUT,exist_ok=True); names=NAMES if sys.argv[1]=="all" else sys.argv[1].split(","); stl=arg("--stills",None); pi,pn_=map(int,arg("--part","0/1").split("/"))
    for n in names:
        a,b=RNG[n]; F=list(range(math.ceil(a*FPS-1e-6),math.ceil(b*FPS-1e-6))); an={}
        if stl: F=[int(round(lerp(a,b,float(q))*FPS)) for q in stl.split(",")]
        hf=arg("--half",None)                                  # --half 2201-2261 : true frames at odd 1/60 s, for moves too fast to interpolate
        if hf: u,v=map(int,hf.split("-")); F=[j for j in range(max(u,2*F[0]),min(v,2*F[-1])) if j%2]; an={}
        fn=(lambda i:f"{OUT}/h{i:05d}.jpg") if hf else lambda i:f"{OUT}/"+(f"{n}_{i:05d}.jpg" if stl else f"{i:05d}.jpg"); todo=set([i for i in F if stl or not os.path.exists(fn(i))]); todo&=set(F[pi::pn_])
        if not todo and "--dry" not in sys.argv: continue
        tick=globals()["sh_"+n](); c=L_.S.cycles; c.use_light_tree=False; c.adaptive_threshold=.12; c.adaptive_min_samples=2; L_.S.world.cycles.sampling_method="NONE"; L_.S.render.threads_mode="FIXED"; L_.S.render.threads=int(arg("--threads","1")); t0=time.time()
        for i in F:
            dry="--dry" in sys.argv
            if not dry and i not in todo: continue
            tick(i/(2*FPS) if hf else i/FPS); bpy.context.view_layer.update(); an[i]={k:[round(c,4) for c in world_to_camera_view(L_.S,L_.CAM,Vector(v))] for k,v in ANCH.items()}
            if not dry: L_.S.render.filepath=fn(i)+".part.jpg"; L_.S.frame_current=i; L_.S.cycles.seed=i; bpy.ops.render.render(write_still=True); os.replace(fn(i)+".part.jpg",fn(i))
        if "--dry" in sys.argv: os.makedirs(H2+"/anchors",exist_ok=True); json.dump(an,open(f"{H2}/anchors/{n}.json","w"))
        print(n,len(todo),"frames",round((time.time()-t0)/max(1,len(todo)),2),"s/frame",flush=True)
