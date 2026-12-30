"""Space and studio shots: globe hose layers fibre. Everything is a pure function of t."""
from lib import *
import lib as L_, tempfile
import numpy as np
# ================================================= helpers
def spr(t,T,a=6.2,b=7.4):
    """spring step from 0 to 1 starting at T: zero start speed, about 7 % overshoot, then settles"""
    x=t-T
    return 0. if x<=0 else 1-math.exp(-a*x)*(math.cos(b*x)+a/b*math.sin(b*x))
def spl(t,ks):
    """smooth non-stop curve through (time, tuple) keys, so the camera never halts between keys"""
    n=len(ks); T=[k[0] for k in ks]; P=[k[1] if isinstance(k[1],tuple) else (k[1],) for k in ks]; t=cl(t,T[0],T[-1]); i=max(0,min(n-2,sum(1 for x in T if x<=t)-1)); h=T[i+1]-T[i]; x=(t-T[i])/h; o=[]
    for c in range(len(P[0])):
        d=[(P[j+1][c]-P[j][c])/(T[j+1]-T[j]) for j in range(n-1)]
        def m(j):
            if j==0: return d[0]*.6
            if j==n-1: return d[-1]*.6
            return 0. if d[j-1]*d[j]<=0 else 2*d[j-1]*d[j]/(d[j-1]+d[j])
        o.append((1+2*x)*(1-x)**2*P[i][c]+x*(1-x)**2*h*m(i)+x*x*(3-2*x)*P[i+1][c]+x*x*(x-1)*h*m(i+1))
    return o if len(o)>1 else o[0]
class K(N):
    """N plus vector maths, ramps and values that tick() can drive"""
    def dot(s,a,b): return s.vm("DOT_PRODUCT",a,b,"Value")
    def vm(s,op,a,b=None,out=0):
        m=s.n("VectorMath"); m.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(tuple,Vector)): m.inputs[i].default_value=v
            else: s.l(v,m.inputs[i])
        return m.outputs[out]
    def mul(s,*a):
        o=a[0]
        for x in a[1:]: o=s.math("MULTIPLY",o,x)
        return o
    def add(s,*a):
        o=a[0]
        for x in a[1:]: o=s.math("ADD",o,x)
        return o
    def rng(s,v,a,b,c=0.,d=1.,kind="SMOOTHSTEP"):
        m=s.n("MapRange",interpolation_type=kind); s.l(v,m.inputs[0])
        for i,x in enumerate((a,b,c,d)): m.inputs[i+1].default_value=x
        return m.outputs[0]
    def gau(s,v,c,w): x=s.math("DIVIDE",s.math("SUBTRACT",v,c),w); return s.math("EXPONENT",s.mul(x,x,-1.))
    def val(s,x=0.): v=s.n("Value"); v.outputs[0].default_value=x; return v.outputs[0]
    def mixc(s,f,a,b):
        m=s.n("Mix",data_type="RGBA"); s.l(f,m.inputs[0])
        for i,v in ((6,a),(7,b)):
            if isinstance(v,tuple): m.inputs[i].default_value=(*v,1)
            else: s.l(v,m.inputs[i])
        return m.outputs[2]
    def scol(s,c,f):
        """colour times scalar socket"""
        m=s.n("VectorMath",operation="SCALE")
        if isinstance(c,tuple): m.inputs[0].default_value=c
        else: s.l(c,m.inputs[0])
        s.l(f,m.inputs[3]) if not isinstance(f,(int,float)) else setattr(m.inputs[3],"default_value",f); return m.outputs[0]
    def em(s,c,f=1.):
        e=s.n("Emission")
        if isinstance(c,tuple): e.inputs[0].default_value=(*c,1)
        else: s.l(c,e.inputs[0])
        s.l(f,e.inputs[1]) if not isinstance(f,(int,float)) else setattr(e.inputs[1],"default_value",f); return e.outputs[0]
    def mixs(s,f,a,b):
        m=s.n("MixShader"); s.l(f,m.inputs[0]) if not isinstance(f,(int,float)) else setattr(m.inputs[0],"default_value",f); s.l(a,m.inputs[1]); s.l(b,m.inputs[2]); return m.outputs[0]
    def adds(s,a,b): m=s.n("AddShader"); s.l(a,m.inputs[0]); s.l(b,m.inputs[1]); return m.outputs[0]
    def clear(s,c=(1,1,1)): t=s.n("BsdfTransparent"); t.inputs[0].default_value=(*c,1); return t.outputs[0]
    def uv(s,name="UVMap"): u=s.n("UVMap",uv_map=name); x=s.n("SeparateXYZ"); s.l(u.outputs[0],x.inputs[0]); return x.outputs[0],x.outputs[1]
    def fin(s,sh): s.l(sh,s.out.inputs[0]); return s.m
class KW(K):
    def __init__(s): s.t=L_.S.world.node_tree; s.t.nodes.clear(); s.out=s.t.nodes.new("ShaderNodeOutputWorld")
def backdrop(k,c0,c1,cx=.5,cy=.53,w=.42):
    """soft studio gradient in screen space"""
    u=k.n("TexCoord"); x=k.n("SeparateXYZ"); k.l(u.outputs["Window"],x.inputs[0]); r=k.mul(k.gau(x.outputs[0],cx,w*1.25),k.gau(x.outputs[1],cy,w*.8)); nz=k.n("TexNoise",Scale=420.,Detail=0.); k.l(u.outputs["Window"],nz.inputs["Vector"]); return k.mixc(k.add(r,k.mul(k.math("SUBTRACT",nz.outputs[0],.5),.03)),c0,c1)
def softbox(k,d,c,e,size,soft,up=None,strip=None):
    """light card on the sky dome: d direction, size/soft in cosine; strip=(axis,half width) cuts it to a long strip"""
    g=k.n("TexCoord").outputs["Generated"]; f=k.rng(k.dot(g,Vector(d).normalized()),size-soft,size+soft)
    if strip: f=k.mul(f,k.rng(k.math("ABSOLUTE",k.dot(g,Vector(strip[0]).normalized())),strip[1]*1.35,strip[1]*.65))
    return k.scol(c,k.mul(f,e))
def cards(k,base,L):
    o=base
    for x in L: o=k.vm("ADD",o,x)
    return o
def tubes(L,mat,sides=12,cap=True,name="tubes"):
    """merge many tubes in one mesh. L: (points, radius or f(0..1), a, b). UVMap=(arc length, around), U2=(a,b) per tube, U3=(total length,0)"""
    V=[];F=[];U=[];nv=0
    for pts,r,a,b in L:
        P=np.array([tuple(p) for p in pts],float); n=len(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); q=np.array([0,0,1.]) if abs(T[0][2])<.9 else np.array([1.,0,0]); A=[]
        for i in range(n): q=q-T[i]*np.dot(q,T[i]); q/=np.linalg.norm(q); A.append(q)
        A=np.array(A); B=np.cross(T,A); an=np.arange(sides)/sides*2*np.pi; R=np.array([r(i/(n-1)) if callable(r) else r for i in range(n)])
        V.append((P[:,None]+R[:,None,None]*(A[:,None]*np.cos(an)[None,:,None]+B[:,None]*np.sin(an)[None,:,None])).reshape(-1,3))
        for i in range(n-1):
            for j in range(sides): k=(j+1)%sides; F.append((nv+i*sides+j,nv+i*sides+k,nv+(i+1)*sides+k,nv+(i+1)*sides+j)); U+=[(s[i],j/sides,a,b,s[-1]),(s[i],(j+1)/sides,a,b,s[-1]),(s[i+1],(j+1)/sides,a,b,s[-1]),(s[i+1],j/sides,a,b,s[-1])]
        if cap:
            for i,e in ((0,0),(n-1,1)): c=[nv+i*sides+j for j in range(sides)]; F.append(tuple(c if e else c[::-1])); U+=[(s[i],.5,a,b,s[-1])]*sides
        nv+=n*sides
    me=bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(),[],F); U=np.array(U,np.float32)
    for nm,c in (("UVMap",(0,1)),("U2",(2,3)),("U3",(4,4))): me.uv_layers.new(name=nm).data.foreach_set("uv",U[:,c].ravel())
    o=link(name,me); me.materials.append(mat); smooth(o); me.set_sharp_from_angle(angle=math.radians(50)); return o
def lathe(prof,mat,seg=128,rf=None,name="lathe",sharp=32):
    """closed profile [(x,r)] turned around X; rf(x,angle)->radius factor for knurls, hex nuts and ribs"""
    n=len(prof); v=[(x,r*(rf(x,i/seg*6.28318) if rf else 1)*math.cos(i/seg*6.28318),r*(rf(x,i/seg*6.28318) if rf else 1)*math.sin(i/seg*6.28318)) for i in range(seg) for x,r in prof]
    f=[(i*n+j,i*n+(j+1)%n,((i+1)%seg)*n+(j+1)%n,((i+1)%seg)*n+j) for i in range(seg) for j in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); o=link(name,me); me.materials.append(mat); smooth(o); me.set_sharp_from_angle(angle=math.radians(sharp)); return o
def merged(items,mat,seg=1,name="pts"):
    """one mesh of small ico spheres: items = (position, radius or (rx,ry,rz))"""
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=seg,radius=1); b=np.array([v.co[:] for v in bm.verts]); fc=np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free(); V=[];F=[]
    for i,(p,r) in enumerate(items): V.append(b*np.array(r)+np.array(tuple(p))); F.append(fc+i*len(b))
    me=bpy.data.meshes.new(name); me.from_pydata(np.concatenate(V).tolist(),[],np.concatenate(F).tolist()); o=link(name,me); me.materials.append(mat); smooth(o); return o
def group(n,obs,par=None):
    e=bpy.data.objects.new(n,None); L_.S.collection.objects.link(e); e.parent=par
    for q in obs: q.parent=e
    return e
def quiet(keep=()):
    """glowing surfaces are seen, not sampled as lamps: far less work and noise per frame"""
    L_.S.world.cycles.sampling_method="NONE"
    for m in bpy.data.materials:
        if m.name not in keep: m.cycles.emission_sampling="NONE"
# ================================================= globe
def ll(lat,lon,r=1.): a,b=math.radians(lat),math.radians(lon); return Vector((r*math.cos(a)*math.cos(b),r*math.cos(a)*math.sin(b),r*math.sin(a)))
C_=dict(ny=(40.5,-73.6),bude=(50.8,-4.8),vb=(36.8,-75.8),bil=(43.5,-3),fort=(-3.6,-38.4),lis=(38.6,-9.5),mrs=(43.1,5.3),mum=(18.95,72.7),che=(13,80.4),koc=(9.9,76.1),sin=(1.2,104),hk=(22.1,114.2),tok=(34.8,140.1),mia=(25.8,-80),dak=(14.7,-17.7),cpt=(-34,18.2),mom=(-4.2,39.9),fuj=(25.2,56.6),per=(-32,115.5))
def cloudmap(w=2048,h=1024):
    """equirectangular cloud density, made with numpy once and cached (deterministic)"""
    fn=tempfile.gettempdir()+"/ucable_clouds_v4.npy"
    try: return np.load(fn)
    except Exception: pass
    T=np.random.default_rng(11).random((64,64,64),dtype=np.float32)
    def vn(p):
        i=np.floor(p).astype(np.int32); f=(p-i).astype(np.float32); f=f*f*f*(f*(f*6-15)+10); i&=63; j=(i+1)&63; x0,y0,z0=i[...,0],i[...,1],i[...,2]; x1,y1,z1=j[...,0],j[...,1],j[...,2]; fx,fy,fz=f[...,0],f[...,1],f[...,2]
        a=T[x0,y0,z0]*(1-fx)+T[x1,y0,z0]*fx; b=T[x0,y1,z0]*(1-fx)+T[x1,y1,z0]*fx; c=T[x0,y0,z1]*(1-fx)+T[x1,y0,z1]*fx; d=T[x0,y1,z1]*(1-fx)+T[x1,y1,z1]*fx
        return (a*(1-fy)+b*fy)*(1-fz)+(c*(1-fy)+d*fy)*fz
    def fbm(p,n,g=.52):
        o=0;a=1.;s=0
        for k in range(n): o=o+a*vn(p*(2.03**k)+k*7.3); s+=a; a*=g
        return o/s
    la=(np.arange(h)+.5)/h*np.pi-np.pi/2; lo=(np.arange(w)+.5)/w*2*np.pi-np.pi; lo,la=np.meshgrid(lo,la); p=np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1).astype(np.float32)
    for (a,b),st_,s in (((52,-30),2.6,.085),((36,-58),1.7,.06),((-44,8),-2.5,.09),((-38,62),-2.4,.08),((58,-4),2.0,.07),((-17,78),-2.4,.05)):   # cyclones: twist the noise space
        c=np.array(ll(a,b),np.float32); d2=((p-c)**2).sum(-1); an=(st_*np.exp(-d2/(2*s*s)))[...,None]; p=p*np.cos(an)+np.cross(np.broadcast_to(c,p.shape),p)*np.sin(an)+c*(p@c)[...,None]*(1-np.cos(an))
    q=p*np.array([1,1,1.5],np.float32)+3.1; wp=np.stack([fbm(q*2.2+k*5.7,3) for k in range(3)],-1)-.5; big=fbm(q*2.1+wp*1.1,4); det=fbm(q*7+wp*3.2,7,.60); wis=fbm(q*np.array([4,4,13],np.float32)+wp*4,5,.58); D=np.degrees(la)
    band=.11*np.exp(-((D-4)/8)**2)+.13*np.exp(-((np.abs(D)-50)/14)**2)-.10*np.exp(-((np.abs(D)-23)/9)**2); Lo=np.degrees(lo); band-=.13*np.exp(-((D-19)/13)**2-((Lo-70)/17)**2)
    x=big*.55+det*.45+band; s=np.clip((x-.505)/.17,0,1); s=s*s*(3-2*s); c=s*np.clip(.25+1.6*(det-.28),0,1)+.30*np.clip((wis+band*.8-.56)/.2,0,1)*(1-s); c=np.clip(c*1.12,0,1).astype(np.float32); t_=fn+str(os.getpid())+".npy"; np.save(t_,c); os.replace(t_,fn); return c
def sphcurve(ct,step=.008,sig=.045):
    """great-circle legs, evenly resampled, then gaussian smoothed: no kinks"""
    V=[np.array(ll(*c)) for c in ct]; P=[]
    for a,b in zip(V,V[1:]):
        w=math.acos(cl(float(a@b),-1,1)); n=max(2,int(w/step)); P+=[(math.sin((1-j/n)*w)*a+math.sin(j/n*w)*b)/math.sin(w) for j in range(n)]
    P=np.array(P+[V[-1]]); k=int(3*sig/step); g=np.exp(-.5*(np.arange(-k,k+1)*step/sig)**2); g/=g.sum(); E=np.concatenate([2*P[0]-P[k:0:-1],P,2*P[-1]-P[-2:-k-2:-1]]) if len(P)>k+1 else P
    if len(P)>k+1: P=np.stack([np.convolve(E[:,c],g,"valid") for c in range(3)],-1)
    return P/np.linalg.norm(P,axis=1)[:,None]
def sh_globe():
    L_.FOG=None; reset(.15); a,b=SHOT["globe"]; c=C_; S=L_.S; S.cycles.transparent_max_bounces=16; world((.0004,.0006,.0014),1.)
    sd=ll(17,-68); sdt=tuple(sd); ARR=(a+b)/2+.62
    cm=cloudmap(); h_,w_=cm.shape; ci=bpy.data.images.new("clouds",w_,h_,float_buffer=True,is_data=True); px=np.ones((h_,w_,4),np.float32); px[...,:3]=cm[...,None]; ci.pixels.foreach_set(px.ravel())
    def base(name):
        k=K(name); k.tc=k.n("TexCoord"); g=k.n("NewGeometry"); k.mu=k.dot(k.tc.outputs["Object"] if name!="cloud" else g.outputs["Normal"],sdt); k.g=g; k.sun=k.mixc(k.rng(k.mu,-.04,.20),(1.,.42,.20),(1.,.98,.95)); return k
    def im(k,f,cs="sRGB",v=None):
        x=k.n("TexImage"); x.image=f if not isinstance(f,str) else bpy.data.images.load(TEX+f,check_existing=True)
        if isinstance(f,str): x.image.colorspace_settings.name=cs
        k.l(v if v is not None else k.tc.outputs["UV"],x.inputs[0]); return x.outputs[0]
    # surface
    k=base("earth"); p=k.n("BsdfPrincipled"); day=im(k,"earth-blue-marble.jpg"); wt=im(k,"earth-water.png","Non-Color"); night=im(k,"earth-night.jpg"); topo=im(k,"earth-topology.png","Non-Color")
    lif=k.vm("ADD",day,k.scol((.004,.024,.045),wt)); gm=k.n("Gamma"); k.l(lif,gm.inputs[0]); gm.inputs[1].default_value=.92
    mp=k.n("Mapping"); k.l(k.tc.outputs["UV"],mp.inputs[0]); off=k.val(0); cx=k.n("CombineXYZ"); k.l(off,cx.inputs[0]); k.l(cx.outputs[0],mp.inputs[1]); k.off=off; shc=im(k,ci,v=k.vm("ADD",mp.outputs[0],(.0022,-.0012,0)))
    col=k.scol(gm.outputs[0],k.math("SUBTRACT",1.12,k.mul(shc,.62))); m=k.n("Mix",data_type="RGBA",blend_type="MULTIPLY"); m.inputs[0].default_value=1; k.l(col,m.inputs[6]); k.l(k.sun,m.inputs[7]); k.l(m.outputs[2],p.inputs["Base Color"])
    rn=k.n("TexNoise",Scale=20.,Detail=2.); k.l(k.tc.outputs["Object"],rn.inputs["Vector"]); k.l(k.add(k.mul(k.math("SUBTRACT",1.,wt),.34),.34,k.mul(rn.outputs[0],.16)),p.inputs["Roughness"]); k.l(k.add(k.mul(wt,.22),.07),p.inputs["Specular IOR Level"]); bp=k.n("Bump",Strength=.75,Distance=.012); k.l(topo,bp.inputs["Height"]); k.l(bp.outputs[0],p.inputs["Normal"])
    lum=k.n("RGBToBW"); k.l(night,lum.inputs[0]); ct=k.math("POWER",k.rng(lum.outputs[0],.040,.40,kind="LINEAR"),1.1); dk=k.rng(k.mu,.10,-.14); cc=k.mixc(k.rng(ct,.05,.6),(1.,.50,.16),(1.,.80,.50)); E=k.em(cc,k.mul(ct,dk,k.math("SUBTRACT",1.,k.mul(shc,.75)),16.))
    # moonlit base so the night side still shows coastlines
    mo=k.em(k.vm("MULTIPLY",gm.outputs[0],(.40,.62,1.)),k.mul(dk,.10)); mo2=k.em((.03,.07,.16),k.mul(dk,k.add(.13,k.mul(k.math("SUBTRACT",1.,wt),.20))))
    G=sphere(1,mat=k.fin(k.adds(k.adds(p.outputs[0],E),k.adds(mo,mo2))),seg=256)
    # clouds: own shell, reddens at the terminator, faint in moonlight
    kc=base("cloud"); mp=kc.n("Mapping"); kc.l(kc.tc.outputs["UV"],mp.inputs[0]); off2=kc.val(0); cx=kc.n("CombineXYZ"); kc.l(off2,cx.inputs[0]); kc.l(cx.outputs[0],mp.inputs[1]); d=im(kc,ci,v=mp.outputs[0]); df=kc.n("BsdfDiffuse"); kc.l(kc.scol(kc.sun,.92),df.inputs[0]); bp=kc.n("Bump",Strength=.6,Distance=.01); kc.l(d,bp.inputs["Height"]); kc.l(bp.outputs[0],df.inputs["Normal"])
    nl=kc.em((.35,.5,.9),kc.mul(kc.rng(kc.mu,.05,-.2),.012)); al=kc.mul(d,kc.rng(kc.mu,-.2,.1,.55,1.)); q=sphere(1.006,mat=kc.fin(kc.mixs(al,kc.clear(),kc.adds(df.outputs[0],nl))),seg=256); q.visible_shadow=False
    # atmosphere: thin exponential shell from the ray's lowest altitude
    R_=1.035; k=K("atm"); g=k.n("NewGeometry"); f=k.math("ABSOLUTE",k.dot(g.outputs["Normal"],g.outputs["Incoming"])); b2=k.mul(k.math("SUBTRACT",1.,k.mul(f,f)),R_*R_); h=k.math("SUBTRACT",k.math("SQRT",b2),1.); out=k.math("EXPONENT",k.mul(k.math("MAXIMUM",h,0.),-1/.0085)); ins=k.math("SQRT",k.math("MAXIMUM",k.math("SUBTRACT",1.,b2),0.)); inn=k.add(k.mul(k.math("EXPONENT",k.mul(ins,-1/.13)),.80),k.mul(k.math("EXPONENT",k.mul(ins,-1/.42)),.20))
    I=k.mul(out,inn); mu=k.dot(k.n("TexCoord").outputs["Object"],tuple(sd/R_)); lit=k.rng(mu,-.20,.30); warm=k.mul(k.gau(mu,.01,.085),k.rng(h,.012,-.02)); colr=k.mixc(warm,(.13,.38,1.),(1.,.36,.10)); edge=k.rng(f,.0,.10); bf=k.math("SUBTRACT",1.,g.outputs["Backfacing"])
    A=k.em(colr,k.mul(I,k.add(k.mul(lit,1.25),k.mul(warm,.12),.030),edge,bf)); at=sphere(R_,mat=k.fin(k.adds(A,k.clear())),seg=256); at.visible_shadow=False
    o=sunl((0,0,0),4.2,(1,.97,.92),.01); o.rotation_euler=(-sd).to_track_quat("-Z","Y").to_euler()
    # stars
    R=random.Random(4); st_=[]
    for i in range(900):
        v=Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized()*60; st_.append((v,R.choice((.018,.022,.026,.03,.034,.055))))
    k=K("star"); vz=k.n("TexNoise",Scale=.7); k.l(k.n("TexCoord").outputs["Object"],vz.inputs["Vector"]); merged(st_,k.fin(k.em(k.mixc(k.rng(vz.outputs[0],.4,.6),(.62,.76,1.),(1.,.86,.68)),1.7)),1,"stars").visible_shadow=False
    # cables: (route, start, end, warm)
    med=[c["mrs"],(39.8,7.2),(37.9,10.8),(35,17),(33,27),(31.8,31.6),(29.6,32.7),(26.2,35.1),(20,38.8),(13.6,42.7),(12.2,46.5),(13.2,54),(16.6,64),c["mum"]]
    RT=[([c["ny"],(46,-45),c["bude"]],a+.15,1.6,0),([c["vb"],(40,-42),c["bil"]],a+.3,1.6,0),([c["fort"],(17,-30),c["lis"]],a+.5,1.5,0),([c["mia"],(14,-60),(4,-45),c["fort"]],a+.1,1.4,0),([c["bude"],(46.5,-9.5),c["lis"]],a+1.2,.8,0),([c["lis"],(35.6,-7.5),(35.9,-5),(37.3,1),c["mrs"]],a+1.35,.7,0),(med,a+1.75,ARR-a-1.75,1),
        ([c["mum"],(12,72),(6.3,77),(5.4,81.2),(9.5,82.6),c["che"]],ARR-.1,1.,1),([c["che"],(9,89),(6.3,94.6),(3.6,99.6),c["sin"]],ARR+.1,1.2,1),([c["mum"],(21.5,64),(24.4,59),c["fuj"]],ARR-.15,.9,1),([c["mom"],(3,51),(12,63),c["mum"]],ARR-1.5,1.6,1),([c["cpt"],(-37,26),(-29,41),(-12,57),(2,69),c["koc"]],ARR-2.,2.1,1),([c["lis"],(24,-20),c["dak"],(1,-15),(-14,2),c["cpt"]],a+1.4,1.7,0),([c["sin"],(6.5,107.5),(15,113),c["hk"]],ARR+.4,1.,1)]
    k=K("cab"); u,_=k.uv(); w,_2=k.uv("U2"); ln,_3=k.uv("U3"); T=k.val(0); du=_2; wm=k.math("FLOOR",k.math("DIVIDE",du,10.)); du=k.math("SUBTRACT",du,k.mul(wm,10.)); x=k.math("DIVIDE",k.math("SUBTRACT",T,w),du); x=k.math("MINIMUM",k.math("MAXIMUM",x,0.),1.); s3=k.mul(x,x,k.math("SUBTRACT",3.,k.mul(x,2.))); s3=k.add(k.mul(s3,.6),k.mul(x,.4)); hd=k.mul(s3,ln)
    vis=k.math("LESS_THAN",u,k.math("SUBTRACT",hd,.0001)); fl=k.mul(k.gau(u,hd,.022),k.math("LESS_THAN",x,.999)); ph=k.math("FRACT",k.math("SUBTRACT",k.add(k.math("DIVIDE",u,.34),k.mul(w,.77)),k.mul(T,1.05))); pls=k.add(k.gau(ph,.80,.035),k.mul(k.gau(ph,.70,.10),.28))
    cl0=k.mixc(wm,(.05,.50,1.),(1.,.42,.09)); hot=k.mixc(wm,(.55,.92,1.),(1.,.82,.48)); g=k.n("NewGeometry"); fac=k.math("ABSOLUTE",k.dot(g.outputs["Normal"],g.outputs["Incoming"]))
    core=k.adds(k.em(cl0,2.6),k.em(hot,k.add(k.mul(pls,9.),k.mul(fl,14.)))); cm_=k.fin(k.mixs(vis,k.clear(),core)); lab_=[(sphcurve(r)*1.0085,s,d+10*wr) for r,s,d,wr in RT]
    o=tubes([(P,.0017,s,d) for P,s,d in lab_],cm_,6,False,"cab"); o.visible_shadow=False
    # soft glow sleeve with the same timing
    k2=cm_.copy(); k2.name="cabglow"; nt=k2.node_tree; ks=K("tmp"); bpy.data.materials.remove(ks.m); ks.m=k2; ks.t=nt; ks.out=[n for n in nt.nodes if n.type=="OUTPUT_MATERIAL"][0]; mx=ks.out.inputs[0].links[0].from_node; em_=mx.inputs[2].links[0].from_socket
    gg=ks.n("NewGeometry"); fa=ks.math("POWER",ks.math("ABSOLUTE",ks.dot(gg.outputs["Normal"],gg.outputs["Incoming"])),3.)
    for n in nt.nodes:
        if n.type=="EMISSION":
            s=n.inputs[1]; e0=s.default_value; src=s.links[0].from_socket if s.is_linked else None; ks.l(ks.mul(fa,ks.mul(src,.085) if src else e0*.075,ks.math("SUBTRACT",1.,gg.outputs["Backfacing"])),s)
    nt.links.new(ks.adds(em_,ks.clear()),mx.inputs[2]); o=tubes([(P,.0105,s,d) for P,s,d in lab_],k2,10,False,"cabglow"); o.visible_shadow=False
    Ts=[T]+[n.outputs[0] for n in nt.nodes if n.type=="VALUE"]
    cit=merged([(ll(*v,1.008),.0046) for q_,v in c.items() if q_!="mum"],emis("ct",(1.,.80,.48),5),2,"cities"); cit.visible_shadow=False
    # Mumbai beacon: a point and two sonar rings that breathe outwards
    M=ll(*c["mum"],1.0095); Q=M.to_track_quat("Z","Y"); rg=[]
    for i in range(2): k=K("mr"); m=k.fin(k.adds(k.em((1.,.55,.12),1.),k.clear())); q=curve([(math.cos(j/64*6.28318),math.sin(j/64*6.28318),0) for j in range(64)],.05,m,3,True); q.location=M; q.rotation_mode="QUATERNION"; q.rotation_quaternion=Q; q.visible_shadow=False; rg.append((q,m))
    S.cycles.max_bounces=1; S.cycles.diffuse_bounces=0; S.cycles.glossy_bounces=1; S.cycles.use_light_tree=False; S.cycles.samples=max(4,round(SPP*.6)); S.cycles.adaptive_min_samples=3
    bm=emis("mb",(1.,.78,.38),14); be=sphere(1,M,bm,16); hm=halo("mh",(1.,.55,.14),1.,3.); ha=sphere(1,M,hm,32); ha.visible_shadow=False; quiet()
    def tick(t):
        u=t-a; L=b-a
        for x in Ts: x.default_value=t
        off.default_value=off2.default_value=-.0010*u
        q=pr(u,-.25,L+.25); f=lerp(q,q*q*q*(q*(q*6-15)+10),.80); lon=lerp(-56,63,f); lat=lerp(25,1.5,f); d=lerp(2.62,2.16,f)+.42*math.sin(math.pi*f)**2; p=ll(lat,lon,d); tg=ll(12,-46,.20).lerp(ll(19.5,71.5,.80),sm(pr(f,.30,1.)))
        look(p,tg,34,roll=lerp(-.20,.10,f))
        g=spr(t,ARR-.05,5.,8.); be.scale=[.0072*g+1e-5]*3; ha.scale=[.040*g+1e-5]*3; setH(hm,.55+.15*math.sin((t-ARR)*5))
        for i,(r,m) in enumerate(rg):
            s=(t-ARR)/1.1-i*.5; on=s>0; s=s%1 if on else 0; r.hide_render=not on; r.scale=[.010+.062*eo(s)]*3; setE(m,5*(1-s)**1.6*min(1,s*8))
        ANCH["mumbai"]=M
    return tick
# ================================================= studio kit
NAVY=(.0025,.0060,.0125); GLOW=(.018,.052,.085)
def studio(key=1.,glow=GLOW,cx=.55,cy=.50):
    """dark product studio: the camera sees a soft gradient, reflections see big light cards"""
    L_.FOG=None; reset(.05); L_.S.cycles.glossy_bounces=3; k=KW(); bd=k.n("Background"); k.l(backdrop(k,NAVY,glow,cx,cy),bd.inputs[0])
    g=k.n("TexCoord").outputs["Generated"]; z=k.n("SeparateXYZ"); k.l(g,z.inputs[0]); amb=k.mixc(k.rng(z.outputs[2],-.6,.9),(.010,.016,.026),(.085,.12,.17))
    return k,bd,amb
def studio_end(k,bd,amb,L):
    bg=k.n("Background"); k.l(cards(k,amb,L),bg.inputs[0]); lp=k.n("LightPath"); k.l(k.mixs(lp.outputs["Is Camera Ray"],bg.outputs[0],bd.outputs[0]),k.out.inputs[0])
def surf(name,col,rough,metal=0.,var=.10,rvar=.08,scale=(1,1,1),ns=5.,bump=.05,bs=60.,bscale=None,coat=0.,spec=.5,col2=None):
    """clean PBR surface: gentle colour and roughness variation, fine directional bump"""
    k=K(name); p=k.n("BsdfPrincipled",Metallic=metal); p.inputs["Coat Weight"].default_value=coat; p.inputs["Coat Roughness"].default_value=.12; p.inputs["Specular IOR Level"].default_value=spec; tc=k.n("TexCoord").outputs["Object"]
    m=k.n("Mapping"); m.inputs["Scale"].default_value=scale; k.l(tc,m.inputs[0]); nz=k.n("TexNoise",Scale=ns,Detail=5.); k.l(m.outputs[0],nz.inputs["Vector"]); f=k.rng(nz.outputs[0],.32,.68); k.l(k.mixc(f,col2 or tuple(c*(1-var) for c in col),col),p.inputs["Base Color"]); k.l(k.add(k.mul(f,rvar*2),rough-rvar),p.inputs["Roughness"])
    if bump:
        m2=k.n("Mapping"); m2.inputs["Scale"].default_value=bscale or scale; k.l(tc,m2.inputs[0]); n2=k.n("TexNoise",Scale=bs,Detail=3.); k.l(m2.outputs[0],n2.inputs["Vector"]); bp=k.n("Bump",Strength=bump,Distance=.02); k.l(n2.outputs[0],bp.inputs["Height"]); k.l(bp.outputs[0],p.inputs["Normal"])
    k.p=p; k.fin(p.outputs[0]); return k
BK=-11
def core(fan=True):
    """real deep-sea (lightweight) order: polyethylene > copper tube > steel strand > gel tube > fibres. X=+ is the open end"""
    pe=surf("pe",(.009,.010,.012),.33,0,.12,.02,(.4,1,1),4.,.045,90.,spec=.42).m
    cu=surf("cu",(.95,.40,.19),.24,1.,.10,.06,(.12,1,1),9.,.045,55.,(.05,1,1),col2=(.92,.36,.16)).m
    stl=surf("stl",(.74,.77,.80),.25,1.,.12,.07,(.25,1,1),12.,.04,70.,(.06,1,1)).m
    k=surf("gel",(.42,.74,.88),.20,0,.04,.04,coat=.5); lw=k.n("LayerWeight",Blend=.35); gel=k.fin(k.mixs(k.add(k.mul(lw.outputs["Facing"],.45),.42),k.clear((.72,.92,1.)),k.p.outputs[0]))
    G={}
    G["pe"]=group("pe",[lathe([(BK,.60),(BK,1.),(-.035,1.),(-.010,.990),(0,.965),(0,.640),(-.008,.622),(-.03,.60)],pe)])
    cuo=lathe([(BK,.535),(BK,.595),(-.014,.595),(0,.583),(0,.547),(-.014,.535)],cu); seam=tubes([([(lerp(BK,-.012,j/60),0.,0.) for j in range(61)],.010,0,0)],cu,8); seam.location=(0,-.40,.437)
    G["cu"]=group("cu",[cuo,seam])
    def strand(n,r,tw,off): return [([(x,r*math.cos(i/n*6.28318+off+tw*x),r*math.sin(i/n*6.28318+off+tw*x)) for x in [lerp(BK,0,j/90) for j in range(91)]],None,0,0) for i in range(n)]
    A=[(p,.0775,0,0) for p,*_ in strand(9,.268,.55,0)]+[(p,.0885,0,0) for p,*_ in strand(15,.436,-.50,.1)]
    G["st"]=group("st",[tubes(A,stl,18,True,"strand")])
    go=lathe([(BK,.140),(BK,.185),(-.008,.185),(0,.178),(0,.147),(-.008,.140)],gel); kf_=surf("jelly",(.50,.80,.92),.10,0,.02,.02,coat=1.,bump=.2,bs=9); jm=kf_.fin(kf_.mixs(.35,kf_.clear((.75,.93,1.)),kf_.p.outputs[0])); jl=cyl(.142,.02,(-.05,0,0),"X",jm,48)
    G["gel"]=group("gel",[go,jl]); return G
# ================================================= hose
def sh_hose():
    a,b=SHOT["hose"]; tb=word("s3","बस")-.12; TR=word("s3","जितनी")-.05
    k,bd,amb=studio(1.,(.018,.046,.072),.5,.52)
    studio_end(k,bd,amb,[softbox(k,(.25,-.35,1.),(1.,.95,.88),5.,.80,.10),softbox(k,(-.2,1.,.45),(.55,.78,1.),6.,.68,.20,strip=((0,-.45,1.),.22)),softbox(k,(.9,-.9,.35),(1.,.97,.93),2.2,.90,.05),softbox(k,(1.,.55,.15),(1.,.62,.34),3.,.93,.04)])
    area((3.5,-3.,8.),(0,0,0),5.,520,(1.,.95,.88))
    L_.S.cycles.samples=max(5,round(SPP*.7)); L_.S.cycles.adaptive_min_samples=4; L_.S.cycles.max_bounces=4
    # floor melts into the backdrop
    k=K("floor"); p=k.n("BsdfPrincipled",Roughness=.24); p.inputs["Base Color"].default_value=(.006,.012,.018,1); g=k.n("TexCoord"); nz=k.n("TexNoise",Scale=1.6,Detail=2.); k.l(g.outputs["Object"],nz.inputs["Vector"]); k.l(k.rng(nz.outputs[0],.3,.7,.36,.42),p.inputs["Roughness"]); r=k.vm("LENGTH",g.outputs["Object"],None,"Value"); fl=k.fin(k.mixs(k.rng(r,2.6,7.),p.outputs[0],k.em(backdrop(k,NAVY,(.018,.046,.072),.5,.52)))); bpy.ops.mesh.primitive_plane_add(size=120,location=(0,0,-1.)); bpy.context.object.data.materials.append(fl)
    G=core(); e=group("root",list(G.values()))
    for n,x in (("cu",.05),("st",.10),("gel",.17)): G[n].location.x=x
    fb=tubes([([(-2,.075*math.cos(i),.075*math.sin(i)),(-.5,.075*math.cos(i),.075*math.sin(i)),(.24,.08*math.cos(i),.08*math.sin(i))],.017,0,0) for i in range(6)],emis("ft",(.25,.80,1.),2.4),8); fb.parent=e
    # garden pipe: ribbed green PVC, two yellow stripes, crimped ferrule and threaded brass end
    k=surf("pvc",(.010,.145,.030),.30,0,.18,.06,(.5,1,1),4.,.10,70.,coat=.25); y=k.n("SeparateXYZ"); k.l(k.n("TexCoord").outputs["Object"],y.inputs[0]); an=k.math("ARCTAN2",y.outputs[2],y.outputs[1]); st_=k.math("MAXIMUM",k.rng(k.math("ABSOLUTE",k.math("SUBTRACT",an,2.02)),.085,.070),k.rng(k.math("ABSOLUTE",k.math("SUBTRACT",an,-2.3)),.085,.070)); src=k.p.inputs["Base Color"].links[0].from_socket; k.l(k.mixc(st_,src,(.90,.60,.03)),k.p.inputs["Base Color"])
    hs=lathe([(BK,.66),(BK,.992),(-.86,.992),(-.84,.98),(-.84,.66)],k.m,288,lambda x,q:1+.011*math.cos(36*q)); br=surf("brass",(.88,.60,.22),.20,1.,.10,.06,(1,1,1),6.,.05,60.,col2=(.74,.45,.14)).m; rub=surf("rub",(.012,.012,.013),.5).m
    fer=[(-1.0,.95),(-1.0,1.035),(-.985,1.05)]+[(lerp(-.96,-.56,j/40),1.05-.026*max(0,math.sin(j/40*math.pi*8))) for j in range(41)]+[(-.53,1.05),(-.52,1.03),(-.52,.95)]
    knurl=lathe([(-.52,.80),(-.52,1.04),(-.50,1.062),(-.24,1.062),(-.22,1.04),(-.22,.80)],br,288,lambda x,q:1+(.013*math.cos(48*q) if -.505<x<-.235 else 0)); thr=[(-.22,.60),(-.22,.86)]+[(lerp(-.20,.16,j/60),.865+.032*math.sin(j/60*math.pi*2*5)) for j in range(61)]+[(.185,.84),(.20,.82),(.20,.635),(.18,.60)]
    bore=lathe([(-3.,.60),(-3.,.61),(-.2,.61),(-.2,.60)],rub); wash=lathe([(.19,.64),(.19,.80),(.205,.80),(.205,.64)],rub)
    hob=[hs,lathe(fer,br,128),knurl,lathe(thr,br,128),bore]; h=group("h",hob+[wash])
    # beads of water on the pipe, the brass and the floor
    R=random.Random(5); dr=[]
    for i in range(150):
        x=-1.05-3.6*R.random()**1.3; q=R.uniform(-.5,2.6); r=R.choice((.016,.022,.03,.04,.055)); dr.append(((x,.995*math.cos(q)*-1 if 0 else -.995*math.cos(q),.995*math.sin(q)),r))
    for i in range(26): q=R.uniform(-.4,2.); r=R.choice((.014,.02,.028)); dr.append(((R.uniform(-.98,-.24),-1.055*math.cos(q),1.055*math.sin(q)),r))
    k=K("drop"); gl=k.n("BsdfGlass",IOR=1.33,Roughness=0.); lp=k.n("LightPath"); wm=k.fin(k.mixs(lp.outputs["Is Shadow Ray"],gl.outputs[0],k.clear((.92,.96,1.)))); dw=merged(dr,wm,2,"drops"); dw.parent=h
    fd=merged([((R.uniform(-2.6,1.5),-2.65-1.1*R.random()**1.4,-1.0),(lambda r:(r,r*R.uniform(.8,1.25),r*.42))(R.choice((.03,.045,.06,.09,.12)))) for i in range(34)],wm,3,"puddle")
    # measuring ring: fits the cable, then hops over and fits the pipe
    rm=emis("ring",CY,0.); ring=tubes([([(0,1.115*math.cos(j/96*6.28318),1.115*math.sin(j/96*6.28318)) for j in range(97)],.014,0,0)],rm,8,False,"ring"); rh=K("ringh"); gg=rh.n("NewGeometry"); rf=rh.math("POWER",rh.math("ABSOLUTE",rh.dot(gg.outputs["Normal"],gg.outputs["Incoming"])),3.); rv=rh.val(0); rhm=rh.fin(rh.adds(rh.em(CY,rh.mul(rf,rv,rh.math("SUBTRACT",1.,gg.outputs["Backfacing"]))),rh.clear())); ring2=tubes([([(0,1.115*math.cos(j/96*6.28318),1.115*math.sin(j/96*6.28318)) for j in range(97)],.075,0,0)],rhm,12,False,"ringglow"); ring2.visible_shadow=False
    CYc,HY=1.20,-1.20; quiet(("ring",))
    def tick(t):
        u=t-a; f=eo(pr(u,-.5,1.0)); e.location=(-4.5*(1-f),CYc,0); e.rotation_euler=(.10*(1-f)+.03*math.sin(t*.7),0,0); g=spr(t,tb,5.2,6.); h.location=(-8.5*(1-g),HY,0); h.rotation_euler=(-1.1*(1-g),0,0)
        w=t-word("s3","cable"); on=sm(pr(t,word("s3","cable")-.15,word("s3","cable")+.15)); q=pr(t,TR,TR+.72); qq=q*q*q*(q*(q*6-15)+10); x=lerp(.9,-.30,eo(pr(t,word("s3","cable")-.15,word("s3","cable")+.45)))
        x=x+1.35*math.sin(math.pi*min(1,qq))*1.; yy=lerp(CYc,HY,qq); fl_=1+1.6*math.exp(-((t-TR-.66)/.13)**2)
        for o in(ring,ring2): o.location=(x,yy,.0+.55*math.sin(math.pi*qq)); o.hide_render=on<.01
        setE(rm,7*on*fl_); rv.default_value=.75*on*fl_
        d=pr(u,-.2,b-a+.2); az=math.radians(lerp(38,49,sm(d))); el=math.radians(lerp(43,37,sm(d))); D=lerp(15.6,14.7,sm(d)); T=Vector((lerp(-.1,.25,d),lerp(.35,0,sm(pr(t,tb-.2,tb+.7))),-.05)); look(T+D*Vector((math.cos(el)*math.cos(az),-math.cos(el)*math.sin(az),math.sin(el))),T,62,roll=math.radians(lerp(-22,-27,d)),focus=(0,-.6,.6),fstop=.42)
        bpy.context.view_layer.update(); ANCH["cable"]=e.matrix_world@Vector((-.12,-.62,.78)); ANCH["hose"]=h.matrix_world@Vector((-.12,-.70,.52))
    return tick
# ================================================= layers
FR=.0145; NF=14
def sh_layers():
    a,b=SHOT["layers"]; T=dict(op=word("s4","खोलो"),pe=word("s4","plastic")-.06,cu=word("s4","copper")-.08,st=word("s4","steel")-.08,gel=word("s4","बीच")-.06,fb=word("s4","बाल")-.06); PUSH=b-.80
    k,bd,amb=studio(1.,(.022,.060,.095),.52,.54)
    studio_end(k,bd,amb,[softbox(k,(.10,-.55,1.),(1.,.96,.90),5.5,.86,.07),softbox(k,(.05,1.,.25),(.50,.76,1.),8.,.80,.07,strip=((0,-.25,1.),.22)),softbox(k,(-.1,-.35,-1.),(1.,.62,.36),1.0,.90,.05),softbox(k,(1.,-.65,.25),(.95,.97,1.),.55,.88,.08)])
    area((3.,-4.5,7.),(1,0,0),2.5,520,(1.,.95,.88)); area((2.,6,2.),(1,0,0),2.,420,(.40,.68,1.),5)
    G=core(); e=group("root",list(G.values()))
    # fibres: hair-thin glass with a shape key that lets them fan out
    R=random.Random(3); st_=[];fa=[];tipA=[];tipB=[]; LX=1.62
    for i in range(NF):
        r=0. if i==0 else (.052 if i<6 else .105); q=i*2.39996; y,z=r*math.cos(q),r*math.sin(q); L=0. if i==0 else -R.uniform(.04,.42); s=(1.5+1.5*R.random())*(r/.105)**.7 if i else 0
        X=[lerp(BK,-LX-.1,j/6) for j in range(6)]+[lerp(-LX-.1,L,j/40) for j in range(41)]
        def P(x,on):
            w=cl((x+LX)/LX)**1.7*on; sw=.05*math.sin(x*3+i*1.3)*w; return (x,y*(1+s*w)+sw*math.cos(q+1),z*(1+s*w)+sw*math.sin(q+1)-.05*w*w)
        st_.append(([P(x,0) for x in X],FR,i,0)); fa.append(([P(x,1) for x in X],FR,i,0)); tipA.append(Vector(P(L,0))); tipB.append(Vector(P(L,1)))
    k=K("hair"); u,_=k.uv(); idn,_1=k.uv("U2"); ln,_2=k.uv("U3"); on=k.val(0); TT=k.val(0); d=k.math("SUBTRACT",ln,u); g=k.n("NewGeometry"); f=k.math("ABSOLUTE",k.dot(g.outputs["Normal"],g.outputs["Incoming"])); ph=k.math("FRACT",k.add(k.mul(d,.62),k.mul(TT,1.15),k.mul(idn,.381))); pl=k.gau(ph,.5,.07)
    gl=k.n("BsdfGlossy",Roughness=.10); body=k.mixs(k.add(.22,k.mul(k.math("SUBTRACT",1.,f),.6)),k.clear((.72,.90,1.)),gl.outputs[0]); E=k.em((.10,.62,1.),k.mul(k.math("POWER",f,1.5),k.add(.30,k.mul(on,k.add(.55,k.mul(pl,5.),k.mul(k.math("EXPONENT",k.mul(d,-4.)),3.)))))); hair=k.fin(k.adds(body,E))
    o=tubes(st_,hair,10,False,"hair"); o2=tubes(fa,hair,10,False,"hair2"); o.shape_key_add(name="b"); sk=o.shape_key_add(name="fan"); v=np.empty(len(o2.data.vertices)*3,np.float32); o2.data.vertices.foreach_get("co",v); sk.data.foreach_set("co",v); bpy.data.objects.remove(o2); G["fb"]=group("fb",[o])
    # end faces: bright core, darker cladding, thin rim, like a real cleaved fibre
    k=K("face"); g=k.n("TexCoord"); r=k.math("DIVIDE",k.vm("LENGTH",g.outputs["Object"],None,"Value"),FR); fo=k.val(0); fm=k.fin(k.adds(k.em((.70,.95,1.),k.mul(fo,k.add(k.mul(k.rng(r,.34,.22),13.),k.mul(k.gau(r,0.,.42),2.5)))),k.em((.05,.42,.80),k.add(.10,k.mul(fo,k.add(.32,k.mul(k.gau(r,.97,.07),1.6)))))))
    bpy.ops.mesh.primitive_circle_add(vertices=40,radius=FR,fill_type="NGON"); fc=bpy.context.object; fc.data.materials.append(fm); faces=[]; hm=halo("tipg",(.10,.56,1.),0.,5.); hs_=sphere(1.,mat=hm,seg=32); hs_.visible_shadow=False
    for i in range(NF): q=fc if i==0 else link("fc",fc.data); q.parent=G["fb"]; q.rotation_euler=(0,math.pi/2,0); w=hs_ if i==0 else link("hg",hs_.data); w.parent=G["fb"]; w.visible_shadow=False; w.scale=[.090 if i==0 else .085]*3; faces.append((q,w))
    quiet(); lt=point((0,0,0),0,(.35,.78,1.),.05); lt.parent=G["fb"]; X_=dict(pe=-.30,cu=.62,st=1.62,gel=2.55,fb=4.05); NM=("cu","st","gel","fb")
    def tick(t):
        u=t-a; op=spr(t,T["op"],5.,5.5); pos={"pe":X_["pe"]*spr(t,T["pe"])}; pre=.055*op; prev=0.
        for i,n in enumerate(NM):
            tot=0.; pv=0.
            for j,m in enumerate(NM[:i+1]): step=X_[m]-pv; pv=X_[m]; s=spr(t,T[m]) if m!="fb" else spr(t,T[m],5.,5.6); tot+=pre+(step-.055)*s
            pos[n]=tot
        for n in G: G[n].location.x=pos[n]
        G["cu"].rotation_euler[0]=.25*pos["cu"]; G["st"].rotation_euler[0]=.45*pos["st"]; G["gel"].rotation_euler[0]=.2*pos["gel"]; e.rotation_euler[0]=lerp(-.35,.25,pr(u,0,b-a))
        fn=spr(t,T["fb"]+.16,4.2,4.6); sk.value=cl(fn,0,1); 
        lit=sm(pr(t,T["fb"]+.10,T["fb"]+.75)); on.default_value=lit; TT.default_value=t; pu=pr(t,PUSH,b); fo.default_value=lit*(1.+.12*math.sin(t*6.)); setH(hm,lit*(.55-.15*pu)); lt.data.energy=1.6*lit
        for i,(q,w) in enumerate(faces): p=tipA[i].lerp(tipB[i],sk.value); q.location=p+Vector((.0006,0,0)); w.location=p; w.hide_render=i>0 and pu>.55; w.scale=[(.090 if i==0 else .085*(1-sm(pr(pu,0,.5))))+1e-5]*3
        lt.location=(.05,-.12,.12)
        bpy.context.view_layer.update(); tip=G["fb"].matrix_world@tipB[0].lerp(tipB[0],1.); ax=(e.matrix_world.to_3x3()@Vector((1,0,0))).normalized()
        # camera: theta from the axis, distance, roll, target along the axis
        th,D,ro,tx,sh=spl(t,[(a,(30,8.0,20,-.10,.0)),(T["op"]+.4,(36,7.4,30,-.15,.0)),(T["pe"]+.2,(46,7.8,40,.0,.0)),(T["cu"]+.4,(54,8.8,46,.12,.0)),(T["st"]+.5,(58,9.8,50,.45,.05)),(T["gel"]+.3,(60,11.2,50,1.15,.05)),(T["fb"]+.75,(59,12.6,50,2.0,.0)),(b,(56,11.8,50,2.4,0))])
        th=math.radians(th); T0=Vector((tx,0,sh)); p=T0+D*Vector((math.cos(th),-math.sin(th),.0)); foc=Vector((max(0.,pos["fb"]*.55),-.3,0)); fs=1.1; ln=52
        if pu>0:   # fall into the tip of the middle fibre
            z=pu**1.9; D1=.097*52/38; d0=(p-tip).length; dd=d0*(D1/d0)**z; dv=(p-tip).normalized().lerp(ax,sm(cl(z*1.15))).normalized(); w=1-(1-cl(pu*1.5))**3; w=w*w*(3-2*w); T0=T0.lerp(tip,w); p=tip+dv*dd; foc=foc.lerp(tip,w); fs=1.1*max(1.,d0/dd*.8)**1.; 
        look(p,T0,ln,roll=math.radians(ro),focus=foc,fstop=fs); L_.CAM.data.clip_start=.004
        for n,x,q,r in (("pe",-.42,1.05,1.),("cu",-.26,1.05,.595),("st",-.42,1.05,.52),("gel",-.45,1.05,.185)): ANCH[n]=Vector((pos[n]+x,-r*math.sin(q),r*math.cos(q)))
        ANCH["fb"]=tip.copy()
    return tick
# ================================================= fibre
def sh_fibre():
    a,b=SHOT["fibre"]; L_.FOG=None; reset(.0); c=L_.S.cycles; c.max_bounces=7; c.transmission_bounces=7; c.glossy_bounces=2; c.transparent_max_bounces=14; c.samples=max(5,round(SPP*.7)); c.adaptive_min_samples=4
    k=KW(); bd=k.n("Background"); k.l(backdrop(k,(.0012,.0040,.0100),(.0075,.034,.066),.42,.60,.40),bd.inputs[0]); g=k.n("TexCoord").outputs["Generated"]; z=k.n("SeparateXYZ"); k.l(g,z.inputs[0]); amb=k.mixc(k.rng(z.outputs[1],-.5,1.),(.0015,.005,.012),(.008,.036,.070)); bg=k.n("Background")
    k.l(cards(k,amb,[softbox(k,(.35,.25,1.),(.62,.86,1.),2.6,.90,.05,strip=((1.,0,-.35),.10)),softbox(k,(-1.,.4,.15),(.18,.52,1.),1.8,.86,.07,strip=((.1,0,1.),.16)),softbox(k,(.8,.3,-.8),(.10,.32,.75),1.0,.90,.06)]),bg.inputs[0]); lp=k.n("LightPath"); k.l(k.mixs(lp.outputs["Is Camera Ray"],bg.outputs[0],bd.outputs[0]),k.out.inputs[0])
    SP=11.; CR_=.30
    def path(y,x0=0.,z0=0.,s=0.,am=1.): w=sm(cl((y-3)/16)); return Vector((x0+am*w*(1.1*math.sin(y*.05+s)-1.1*math.sin(3*.05+s)),y,z0+am*w*(.7*math.sin(y*.06+1.+s)-.7*math.sin(.18+1.+s))))
    BGF=[(-5.6,-2.2,1.3,1.),(-8.,3.4,2.6,.9),(4.6,-6.4,4.,1.),(-3.,7.4,5.2,.9)]
    k=K("glass"); gl=k.n("BsdfGlass",IOR=1.45,Roughness=0.); gl.inputs[0].default_value=(.90,.97,1.,1); cd=k.n("CameraData"); glass=k.fin(k.mixs(k.rng(cd.outputs["View Distance"],15.,32.),gl.outputs[0],k.clear()))
    ys=[.6*j for j in range(118)]; hero=tubes([([path(y) for y in ys],1.,0,0)],glass,64,True,"hero"); m=hero.modifiers.new("b","BEVEL"); m.width=.05; m.segments=3; m.limit_method="ANGLE"; m.angle_limit=1.
    tubes([([path(y,x,z_,s,am) for y in ys],.92,0,0) for x,z_,s,am in BGF],glass,32,True,"others")
    # light: every glowing part shares one moving comet profile along the fibre (u = distance from the end face)
    phs=[]
    def glow(name,kind):
        k=K(name); u,_=k.uv(); o1,o2=k.uv("U2"); ph=k.val(0); phs.append(ph); v=k.add(u,ph,k.mul(o1,SP)); cell=k.math("FLOOR",k.math("DIVIDE",v,SP)); d=k.math("SUBTRACT",v,k.mul(cell,SP)); wm=k.mul(k.math("LESS_THAN",k.math("FLOORED_MODULO",cell,4.),.5),k.math("LESS_THAN",o2,.5)) if kind!="bgx" else None
        hd=k.gau(d,2.4,.75); lead=k.math("LESS_THAN",d,2.4); tail=k.mul(k.math("SUBTRACT",1.,lead),k.math("EXPONENT",k.mul(k.math("SUBTRACT",d,2.4),-1/2.0))); env=k.math("MAXIMUM",hd,k.mul(tail,.85)); g=k.n("NewGeometry"); f=k.math("ABSOLUTE",k.dot(g.outputs["Normal"],g.outputs["Incoming"])); front=k.math("SUBTRACT",1.,g.outputs["Backfacing"])
        c1=k.mixc(wm,(.06,.50,1.),(1.,.33,.03)); c2=k.mixc(wm,(.50,.90,1.),(1.,.70,.28)); dim=k.mul(k.math("SUBTRACT",1.,k.mul(o2,.72)),k.rng(k.n("CameraData").outputs["View Distance"],32.,14.))
        if kind=="core": e=k.adds(k.em((.03,.26,.62),k.mul(k.math("POWER",f,1.6),.16,dim)),k.adds(k.em(c1,k.mul(k.math("POWER",f,2.2),env,1.3,dim)),k.em(c2,k.mul(k.math("POWER",f,5.),hd,8.,dim))))
        if kind=="aura": e=k.em(c1,k.mul(k.math("POWER",f,3.),k.add(k.mul(k.gau(d,2.9,1.3),.26),.006),front,dim))
        if kind=="ray": e=k.adds(k.em(c1,k.add(.35,k.mul(env,5.))),k.em(c2,k.mul(env,14.)))
        return k.fin(k.adds(e,k.clear()) if kind!="ray" else e)
    all_=[(0,0,0,1.,0.,0.)]+[(x,z_,s,am,.31+.23*i,1.) for i,(x,z_,s,am) in enumerate(BGF)]
    for kind,r,sd_ in (("core",CR_,24),("aura",.80,24)):
        q=tubes([([path(y,x,z_,s,am) for y in ys],r,o1,o2) for x,z_,s,am,o1,o2 in all_],glow(kind,kind),sd_,False,kind); q.visible_shadow=False
    # rays bouncing off the core wall: total internal reflection
    Z=[]
    for i,(ang,off) in enumerate(((.5,0.),(2.6,.9),(4.5,1.7))):
        P=[]; per=2.5
        for j in range(int(70/.125)): y=j*.125; q=((y+off)/per)%1; tr=4*abs(q-.5)-1; tr=math.copysign(1-(1-abs(tr))**1.,tr)*(CR_-.018); P.append(path(y)+Vector((tr*math.cos(ang),0,tr*math.sin(ang))))
        Z.append((P,.0085,0,0))
    zz=tubes(Z,glow("ray","ray"),6,False,"rays"); zz.visible_shadow=False
    # cleaved end face, same look as the fibre tips in the layers shot
    k=K("face"); g=k.n("TexCoord"); r=k.vm("LENGTH",g.outputs["Object"],None,"Value"); face=k.val(1.); bpy.ops.mesh.primitive_circle_add(vertices=64,radius=.97,fill_type="NGON",location=(0,-.012,0),rotation=(math.pi/2,0,0)); ff=bpy.context.object; ff.visible_shadow=False
    ff.data.materials.append(k.fin(k.adds(k.clear(),k.adds(k.em((.70,.95,1.),k.mul(face,k.add(k.mul(k.rng(r,.34,.22),3.2),k.mul(k.gau(r,0.,.42),.9)))),k.em((.05,.42,.80),k.mul(face,k.add(.05,k.mul(k.gau(r,.97,.07),.9))))))))
    # dust in the beam
    R=random.Random(12); du=[]
    for i in range(170): y=R.uniform(-3,34); an=R.uniform(0,6.283); r=R.uniform(1.25,5.5); p=path(y); du.append((p+Vector((r*math.cos(an),0,r*math.sin(an))),R.choice((.006,.008,.011,.016))))
    dust=merged(du,emis("dust",(.35,.70,1.),1.6),1,"dust"); dust.visible_shadow=False; fl=halo("flare",(.20,.66,1.),0.,5.); fs_=sphere(2.3,(0,-.1,0),fl,48); fs_.visible_shadow=False
    TW=word("s5","light"); TD=word("s5","दौड़ती")
    def phase(t):
        """distance travelled by the light: calm first, then it races (integral of a smooth speed curve)"""
        u=t-a; x=max(0.,t-(word("s5","second")-.3)); return 15.*u+ (9.*(x-1.2*(1-math.exp(-x/1.2))))
    quiet(); P0=(-phase(TW)-2.)%(SP*4)
    def tick(t):
        u=t-a
        for v in phs: v.default_value=phase(t)+P0
        dust.location=(.06*math.sin(t*.5),-.35*u,.05*math.sin(t*.7+1)); setH(fl,(.75*math.exp(-u*2.6)+.05)*(1-sm(pr(u,1.,1.9)))+1e-4); face.default_value=1+.35*math.exp(-u*3.)
        px,py,pz,qx,qy,qz,ln,ro=spl(t,[(a,(0,-5.45,0,0,0,0,30,-54)),(a+.55,(.55,-5.9,.35,0,.6,0,30,-40)),(a+1.7,(5.0,-4.4,2.6,.2,2.6,-.1,30,-22)),(a+3.1,(5.6,1.6,2.9,.1,7.4,-.1,30,-20)),(a+4.7,(4.6,8.4,2.3,.1,14.6,-.1,30,-15)),(b,(3.0,15.5,1.5,.1,23.5,0,28,-8))])
        w=sm(pr(u,1.7,3.6)); p0=path(max(0.,py+4)); q0=path(qy); look((px+w*p0.x,py,pz+w*p0.z),(qx+w*q0.x,qy,qz+w*q0.z),ln,roll=math.radians(ro),focus=(w*path(py+7).x,lerp(.0,py+7.,sm(pr(u,.6,2.6))),w*path(py+7).z),fstop=.14)
    return tick
