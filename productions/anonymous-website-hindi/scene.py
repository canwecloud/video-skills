"""Private website reel: nine studio shots (Blender Cycles). Shares lib.py and helpers with the undersea-cables reel.
python scene.py <shot,shot|all> [--stills 0..1,..] [--w 576] [--spp 9] [--out dir]     resumable: frames on disk are skipped"""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__)); os.environ["REEL"]=HERE_; sys.path.insert(0,HERE_+"/../undersea-cables-hindi/v2")
from lib import *
import lib as L_
from shots_studio import spr,spl,K,KW,backdrop,softbox,cards,tubes,merged,group,quiet
NAMES=["hook","four","domain","server","track","photo","onion","truth","end"]; RNG={n:(CUT[i],CUT[i+1]) for i,n in enumerate(NAMES)}
T=HERE_+"/tex/"; RED,GRN,CYN,YEL,VIO=(1.,.10,.05),(.08,1.,.30),(.10,.70,1.),(1.,.62,.05),(.55,.16,1.)
# ---------------------------------------------------------------- set
def studio(acc=CYN,mid=(.020,.055,.115),floor=-1.55,cy=.52,key=1.):
    """dark studio: screen-space gradient behind, big light cards for reflections, key, coloured rims, wet black floor that melts into the backdrop"""
    L_.FOG=None; reset(.1); S=L_.S; k=KW(); lp=k.n("LightPath"); bg=backdrop(k,(.0022,.0045,.011),mid,cy=cy,w=.46)
    env=cards(k,k.scol((.010,.018,.034),1.),[softbox(k,(-.8,-.5,.75),(1.,.96,.90),5.*key,.86,.05),softbox(k,(.95,.25,.25),acc,4.,.90,.05),softbox(k,(-.95,.35,.1),acc,2.2,.93,.04),softbox(k,(.1,-.35,1.),(.85,.92,1.),3.*key,.93,.03),softbox(k,(.75,-.7,.35),(.9,.95,1.),1.6*key,.95,.03)])
    e=k.n("Background"); k.l(k.mixc(lp.outputs["Is Camera Ray"],env,bg),e.inputs[0]); k.l(e.outputs[0],k.out.inputs[0]); S.world.cycles.sampling_method="AUTOMATIC"
    area((-3.2,-4.,4.2),(0,0,0),2.2,330*key,(1.,.95,.88)); area((3.4,1.6,1.6),(0,0,0),1.6,260,acc); area((-3.,2.6,2.2),(0,0,.2),1.4,150,acc); area((.6,-5,.4),(0,0,0),3.,45*key,(.85,.92,1.))
    if floor is not None:
        q=K("floor"); g=q.n("NewGeometry"); x=q.n("SeparateXYZ"); q.l(g.outputs["Position"],x.inputs[0]); p=q.n("BsdfPrincipled",Roughness=.2); p.inputs["Base Color"].default_value=(.004,.006,.010,1); tc=q.n("TexCoord").outputs["Object"]
        n=q.n("TexNoise",Scale=2.2,Detail=3.); q.l(tc,n.inputs["Vector"]); q.l(q.rng(n.outputs[0],.3,.75,.20,.27),p.inputs["Roughness"])
        f=q.mul(q.gau(x.outputs[0],0.,3.4),q.gau(x.outputs[1],-.4,2.9)); bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,floor)); o=bpy.context.object; o.data.materials.append(q.fin(q.mixs(f,q.clear(),p.outputs[0]))); o.visible_shadow=False
    # dust in the light
    R=random.Random(3); m=halo("dust",tuple(.5+.5*c for c in acc),.35,1.5); o=merged([((R.uniform(-2.4,2.4),R.uniform(-3.4,2.5),R.uniform(-1.5,2.4)),R.uniform(.004,.011)) for _ in range(90)],m); o.visible_shadow=False; o.visible_glossy=False; S["dust"]=o; return S
def dust(t): o=L_.S["dust"]; o.location=(.10*math.sin(t*.35),0,.05*t%1.*.4); o.rotation_euler=(0,0,t*.02)
def imgmat(img,e=.9,coat=True,rough=.35,name="im"):
    """picture under glass: part print, part screen. value node 'E' = brightness"""
    k=K(name); i=k.n("TexImage"); i.image=bpy.data.images.load(T+img,check_existing=True); k.l(k.n("TexCoord").outputs["UV"],i.inputs[0]); p=k.n("BsdfPrincipled",Roughness=rough); p.inputs["Coat Weight"].default_value=.35 if coat else 0; p.inputs["Coat Roughness"].default_value=.06
    k.l(k.scol(i.outputs[0],.30),p.inputs["Base Color"]); v=k.val(e); v.node.label="E"; em=k.em(i.outputs[0],v); return k.fin(k.adds(p.outputs[0],em))
def setV(m,x):
    for n in m.node_tree.nodes:
        if n.label=="E": n.outputs[0].default_value=x
def face(w,h,r,y,mat,flip=False):
    """rounded picture plane facing -Y (or +Y)"""
    v=[]
    for cx,cz,a0 in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for i in range(9): a=math.radians(a0+i*90/8); v.append((cx+r*math.cos(a),y,cz+r*math.sin(a)))
    me=bpy.data.meshes.new("f"); me.from_pydata(v,[],[tuple(range(len(v)))[::1 if not flip else -1]]); u=me.uv_layers.new()
    for l in me.loops: c=v[l.vertex_index]; u.data[l.index].uv=((-1 if flip else 1)*c[0]/w+.5,c[2]/h+.5)
    o=link("face",me); me.materials.append(mat); return o
def METAL(c=(.42,.44,.48),r=.28,n="alu",metal=1.,coat=0.):
    """clean machined metal: only the roughness varies, softly, plus a trace of brushing"""
    k=K(n); p=k.n("BsdfPrincipled",Metallic=metal); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Coat Weight"].default_value=coat; tc=k.n("TexCoord").outputs["Object"]; z=k.n("TexNoise",Scale=2.6,Detail=4.); k.l(tc,z.inputs["Vector"]); b=k.n("TexNoise",Scale=3.,Detail=3.); k.l(k.map(tc,(2.,2.,60.)),b.inputs["Vector"]); k.l(k.add(k.rng(z.outputs[0],.3,.7,r-.05,r+.07),k.rng(b.outputs[0],.3,.7,-.03,.03)),p.inputs["Roughness"]); return k.fin(p.outputs[0])
def lamp(*a): o=point(*a); o.visible_glossy=False; return o
def panel(img,w,h,d=.10,r=.09,e=.9,back=None,body=None,name="p"):
    """a slab with a picture on the front"""
    b=rbox(w,h,d,r,body or METAL()); m=imgmat(img,e,name=name); ob=[b,face(w-.05,h-.05,r-.02,-d/2-.002,m)]
    if back: ob.append(face(w-.05,h-.05,r-.02,d/2+.002,imgmat(back,.8,name=name+"b"),True))
    g=group(name,ob); g["n"]=name; return g,m
def put(o,p,s=1.,rx=0.,ry=0.,rz=0.): o.location=p; o.scale=[max(s,1e-4)]*3; o.rotation_euler=(rx,ry,rz)
def hide(o,h):
    o.hide_render=h
    for c in o.children: hide(c,h)
def glowball(r,col,e,h=.5): q=sphere(r*4,mat=halo("gh",col,h,4.),seg=32); q.visible_shadow=False; return group("ball",[sphere(r,mat=emis("gb",col,e),seg=24),q])
w_=lambda s,x,n=0: word(s,x,n)
# ---------------------------------------------------------------- shots
def sh_hook():
    studio(RED,(.050,.030,.075)); g,m=panel("site.png",2.25,1.66,.14,.12,.8,"back.png"); rows=[panel(f"r{i}.png",1.92,.443,.07,.07,.55,name=f"r{i}")[0] for i in (1,2,3)]; quiet()
    tw=[w_("s1","नाम"),w_("s1","phone"),w_("s1","पता")]; tf=w_("s1","आपका")-.35; warn=lamp((0,-1.6,.2),0,RED,.4)
    def tick(t):
        dust(t); f=spr(t,tf,4.6,4.8); put(g,(0,.15,.18+.03*math.sin(t*1.6)),1.,.02,0,-.42+.10*t+(math.pi+.30)*f)
        for i,(o,a) in enumerate(zip(rows,tw)):
            k=spr(t,a-.08,6.5,8.); put(o,(.05*(i-1),lerp(.05,-.62-.10*i,k),.36-.50*i),.25+.75*k,0,0,.10*math.sin(t*.9+i)+(1-k)*.9); hide(o,k<.02); ANCH[f"r{i}"]=o.location+Vector((-.8,-.05,0))
        warn.data.energy=26*cl(f)*(.8+.2*math.sin(t*9)); z=eo(pr(t,0,4.6)); look((.35-.5*z,-6.5+.55*z,.55-.1*z),(0,0,.06),41,focus=(0,-.45*cl(f),.1),fstop=1.6)
    return tick
def rackunit(w,h,d,mat,dark,leds,z,rg):
    ob=[rbox(w,h,d,.015,mat)]; ob[0].location=(0,0,z); y=-d/2
    v=rbox(w*.50,h*.62,.012,.008,dark); v.location=(-w*.19,y-.004,z); ob.append(v)
    for i in range(9): q=rbox(.012,h*.5,.012,.003,mat); q.location=(-w*.40+i*w*.053,y-.012,z); ob.append(q)
    for i in range(3): q=cyl(.017,.012,(w*.17+i*.075,y-.006,z),"Y",leds[i%len(leds)],16); ob.append(q)
    q=cyl(.034,.022,(w*.42,y-.01,z),"Y",mat,24,bevel=.004); ob.append(q); return ob
def server(w=1.35,n=6,h=.215,d=.9):
    a,b=METAL((.060,.067,.080),.34,"rk",.9),pbr("rkd",(.006,.007,.009),.5,0,.1,5.,.1); L=[emis("led0",GRN,5),emis("led1",CYN,5),emis("led2",YEL,4)]; ob=[]
    for i in range(n): ob+=rackunit(w,h,d,a,b,L[i%2:]+L[:i%2],(i-(n-1)/2)*(h+.022),None)
    H=n*(h+.022)
    for s in(-1,1): q=rbox(.075,H+.12,d+.05,.02,METAL()); q.location=(s*(w/2+.045),0,0); ob.append(q)
    for z in(-H/2-.05,H/2+.05): q=rbox(w+.17,.06,d+.05,.02,METAL()); q.location=(0,0,z); ob.append(q)
    return group("server",ob),L
def ring(R,r,mat,n=48,z=1.): return curve([(R*math.cos(i/n*2*math.pi),0,R*z*math.sin(i/n*2*math.pi)) for i in range(n)],r,mat,8,True)
def wire(R,col,e=2.2):
    g=[sphere(R,mat=pbr("gl",(.010,.045,.13),.16,0,.2,4.,0,coat=1.),seg=64)]; m=emis("wire",col,e)
    for i in range(6): a=i*math.pi/6; g.append(curve([(R*1.006*math.sin(q)*math.cos(a),R*1.006*math.sin(q)*math.sin(a),R*1.006*math.cos(q)) for q in np.linspace(0,2*math.pi,64,endpoint=False)],R*.011,m,3,True))
    for z in(-.6,-.3,0,.3,.6): c=math.sqrt(1-z*z)*R*1.006; g.append(curve([(c*math.cos(q),c*math.sin(q),R*z) for q in np.linspace(0,2*math.pi,64,endpoint=False)],R*.011,m,3,True))
    return group("wire",g)
def polaroid(w=1.):
    b=rbox(w,w*1.18,.03,.018,pbr("paper",(.80,.78,.74),.55,0,.05,8.,.12,90.)); m=imgmat("photo.png",.42,name="pic"); f=face(w*.88,w*.88,.008,-.0165,m); f.location.z=w*.09; return group("pol",[b,f]),m
def pin(s=1.):
    m=pbr("pin",(.85,.03,.02),.16,0,.05,4.,0,coat=1.); o=sphere(.17,(0,0,.42),m,48); c=cyl(.012,.36,(0,0,.18),"Z",m,48,r2=.150); d=sphere(.075,(0,-.125,.42),pbr("pw",(.9,.9,.9),.3,0,0,3,0),32); return group("pin",[o,c,d])
def sh_four():
    studio(CYN); a,_=RNG["four"]; g1=wire(.42,CYN); g2,_l=server(.8,4,.17,.55); lk=METAL((.75,.77,.80),.16,"chain"); c1,c2=ring(.27,.062,lk,z=.68),ring(.27,.062,lk,z=.68); g3=group("ch",[c1,c2]); g4,_p=polaroid(.74); quiet()
    c1.location=(-.19,0,0); c2.location=(.19,0,0); c2.rotation_euler=(math.pi/2,0,0); P=[(-.62,.62),(.62,.62),(-.62,-.62),(.62,-.62)]; pl=[]
    pm=METAL((.10,.12,.16),.3,"pl"); 
    for x,z in P: q=cyl(.50,.05,(x,.1,z-.52),"Z",pm,96,bevel=.012); r=curve([(x+.49*math.cos(i/64*2*math.pi),.1+.49*math.sin(i/64*2*math.pi),z-.495) for i in range(64)],.007,emis("rg",CYN,3.),3,True); pl.append(group("pl",[q,r]))
    T0=w_("s2","चार")
    def tick(t):
        dust(t)
        for i,(g,(x,z)) in enumerate(zip((g1,g2,g3,g4),P)):
            k=spr(t,a+.10+i*.20,6.,8.); b=spr(t,T0+i*.10,9.,12.)*math.exp(-3*max(0,t-T0-i*.1)); put(g,(x,.05,z+(1-k)*-.5+.03*math.sin(t*2+i)),k*(1+.10*b)*(1. if i!=2 else 1.05),0,0,(-1.5+t*.9,-.55+.25*(t-a),.35+.10*(t-a),-.35+.22*(t-a))[i]*1.); hide(g,k<.02); ANCH[f"q{i}"]=Vector((x,-.4,z-.52))
        z=eo(pr(t,a,a+2.4)); look((.5-.7*z,-6.7+.4*z,.75-.15*z),(0,0,-.20),41,focus=(0,-.1,0),fstop=2.2)
    return tick
def sh_domain():
    studio(CYN); a,b=RNG["domain"]; g,m=panel("whois.png",1.62,2.0,.07,.09,.55,body=pbr("card",(.75,.78,.82),.3,0,.03,5.,0,coat=.6)); cr=ring(.075,.018,METAL(),32); clip=group("clip",[rbox(.34,.12,.05,.03,METAL()),cr]); cr.location=(0,0,.10); clip.parent=g; clip.location=(0,0,1.03)
    blk=METAL((.006,.007,.011),.22,"bar",0.,.6); bars=[rbox(1.42,.275,.055,.04,blk) for _ in range(3)]
    for i,o in enumerate(bars): o.parent=g; o["z"]=1.0-(388+i*250)/1240*2.0
    trk=emis("trk",(.10,.12,.16),.6); tk=rbox(.80,.31,.03,.15,trk); knob=cyl(.135,.10,(0,-.14,0),"Y",pbr("kn",(.85,.86,.88),.2,0,.03,4.,0,coat=1.),64,bevel=.02); tw=group("tog",[rbox(.92,.42,.16,.205,METAL((.30,.32,.36),.3,"tb")),tk,knob]); tk.location=(0,-.075,0); quiet(); on=w_("s3","on")+.02; lt=lamp((0,-1.4,-1.0),0,GRN,.3)
    def tick(t):
        dust(t); k=spr(t,a+.02,5.,6.); put(g,(0,.05,.36+(1-k)*.9+.02*math.sin(t*1.3)),.96,.03*math.sin(t*1.1)-.04,0,.62-.62*eo(pr(t,a,a+2.4))-(1-k)*.8+.09*math.sin((t-a)*.9)); kt=spr(t,a+1.55,6.,7.); s=eo(pr(t,on,on+.16)); put(tw,(0,-.55,-1.04+(1-kt)*-.6),kt*1.05,-.12,0,.05*math.sin(t)); hide(tw,kt<.02)
        knob.location.x=lerp(-.235,.235,s); e=[n for n in trk.node_tree.nodes if n.type=="EMISSION"][0]; e.inputs[0].default_value=(*[lerp(x,y,s) for x,y in zip((.12,.14,.19),GRN)],1); e.inputs[1].default_value=lerp(.6,.95,s); lt.data.energy=16*s
        for i,o in enumerate(bars): kb=spr(t,on+.14+i*.17,8.,9.); o.scale=(max(kb,1e-3),1,1); o.location=(-.71*(1-kb),-.066,o["z"]); o.hide_render=kb<.01; ANCH[f"b{i}"]=g.location+Vector((.5,-.1,o["z"]*.96))
        ANCH["tog"]=Vector((.35,-.7,-1.04)); z=sm(pr(t,a,b)); z2=eo(pr(t,on-.5,on+.5)); look((-.55+.8*z,-6.5+.35*z-.0*z2,.35+.2*z),(0,0,-.08),45,focus=(0,-.15,.1),fstop=2.)
    return tick
def shieldmesh(w,h,d,mat,n=40):
    f=lambda v: w*(1-.02*v) if v<.45 else w*math.sqrt(max(0,1-((v-.45)/.55)**2.1)); L=[(f(i/n),h*(.5-i/n)) for i in range(n+1)]; P=[(x,z) for x,z in L]+[(-x,z) for x,z in L[::-1][1:]]; top=[(w*(1-i/12*2),h*(.5+.10*(1-abs(1-i/12*2))**1.6-.035*math.sin(math.pi*abs(1-i/12*2)))) for i in range(1,12)]; P=P+[(-x,z) for x,z in top[::1]]
    N_=len(P); V=[(x,-d/2-.10*(1-(x/w)**2),z) for x,z in P]+[(x,d/2-.10*(1-(x/w)**2),z) for x,z in P]; return P,V,N_
def shield(w=.86,h=2.0):
    P,V,n=shieldmesh(w,h,.05,None); g=[]; rim=curve([(x,-.10*(1-(x/w)**2),z) for x,z in P],.045,METAL((.62,.66,.72),.2,"rim"),8,True); g.append(rim)
    # glass sheet, bowed forward, with a hexagon grid of light
    k=K("shg"); tc=k.n("TexCoord").outputs["Object"]; hx_=k.n("TexImage"); hx_.image=bpy.data.images.load(T+"hex.png"); cx_=k.n("SeparateXYZ"); k.l(tc,cx_.inputs[0]); cc=k.n("CombineXYZ"); k.l(k.mul(cx_.outputs[0],.62),cc.inputs[0]); k.l(k.mul(cx_.outputs[2],.62*887/960),cc.inputs[1]); k.l(cc.outputs[0],hx_.inputs[0]); bw=k.n("RGBToBW"); k.l(hx_.outputs[0],bw.inputs[0]); ln=bw.outputs[0]; v=k.val(1.); v.node.label="E"
    sp=k.n("SeparateXYZ"); k.l(tc,sp.inputs[0]); hx=k.val(-9.); hx.node.label="HX"; hz=k.val(0.); hz.node.label="HZ"; ag=k.val(0.); ag.node.label="HA"; dx,dz=k.math("SUBTRACT",sp.outputs[0],hx),k.math("SUBTRACT",sp.outputs[2],hz); rr=k.math("SQRT",k.add(k.mul(dx,dx),k.mul(dz,dz))); wv=k.mul(k.gau(k.math("SUBTRACT",rr,ag),0.,.09),k.math("EXPONENT",k.mul(ag,-2.6)))
    e=k.em(CYN,k.mul(v,k.add(k.mul(ln,.75),.045,k.mul(wv,4.)))); gl=k.n("BsdfGlossy",Roughness=.08); gl.inputs[0].default_value=(.6,.8,1,1); lw=k.n("LayerWeight",Blend=.25); body=k.mixs(k.add(k.mul(lw.outputs["Fresnel"],.5),.05),k.clear((.62,.80,.92)),gl.outputs[0]); m=k.fin(k.adds(body,e))
    import bmesh; bm=bmesh.new(); vs=[bm.verts.new((x,0,z)) for x,z in P]; bm.faces.new(vs); bmesh.ops.triangulate(bm,faces=bm.faces[:]); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=5,use_grid_fill=True)
    for q in bm.verts: q.co.y=-.10*(1-(q.co.x/w)**2)
    me=bpy.data.meshes.new("sh"); bm.to_mesh(me); bm.free(); o=link("sh",me); me.materials.append(m); smooth(o); o.visible_shadow=False; g.append(o); return group("shield",g),m
def lab(m,n,x):
    for q in m.node_tree.nodes:
        if q.label==n: q.outputs[0].default_value=x
def sh_server():
    studio(CYN); a,b=RNG["server"]; g,L=server(1.35,7); ip,mi=panel("ip.png",1.36,.295,.06,.05,1.1,name="ip"); ih,mh=panel("iphid.png",1.36,.295,.06,.05,1.1,name="iph"); s,ms=shield(); N_=9; bl=[glowball(.035,YEL,12,.45) for _ in range(N_)]; quiet()
    up=w_("s4","CDN")-.05; hd=w_("s4","छुपा")-.05; R=random.Random(5); tg=[(R.uniform(-.38,.38),R.uniform(-.35,.55)) for _ in range(N_)]
    def tick(t):
        dust(t); k=spr(t,a+.03,5.,6.); put(g,(.10,.95,.26+(1-k)*-.7),1.,0,0,-.42+.05*math.sin(t*.8)); q=spr(t,hd,6.,7.); base=(.10,.60,1.34+(1-k)*.5); put(ip,base,k,q*math.pi/2 if q<1 else math.pi/2,0,-.30); put(ih,base,k,-(1-q)*math.pi/2,0,-.30); hide(ip,q>.5); hide(ih,q<=.5)
        ks=spr(t,up,5.,6.4); put(s,(-.16,-.62,-.17+(1-ks)*-2.3),1.,0,0,.16+.06*math.sin(t*.9)); hide(s,ks<.01); hit=None
        for i,o in enumerate(bl):
            per=1.35; ph=(t-a+.2+i*per/N_)/per; c=math.floor(ph); u=ph-c; x,z=tg[(i+int(c)*2)%N_]; st=Vector((x*4.2+.5*math.sin(i*2.1),-5.2,-.9+z*1.2)); blk=ks>.6; end=Vector((-.16+x*.9,-.78,-.05+z)) if blk else Vector((.10+x*.8,.45,.1+z)); T_=.62 if blk else .8
            if u<T_: put(o,st.lerp(end,sm(u/T_)*.25+.75*u/T_)); hide(o,False)
            else: hide(o,True)
            if blk and u>=T_ and (hit is None or u-T_<hit[2]): hit=(x*.9,z+.07,u-T_)
        lab(ms,"HX",hit[0] if hit else -9.); lab(ms,"HZ",hit[1] if hit else 0.); lab(ms,"HA",hit[2]*per*1.3 if hit else 9.); setV(ms,.75+.5*cl(math.exp(-3*abs(t-up-.35))))
        ANCH["ip"]=Vector((.10,.5,1.34)); ANCH["cdn"]=Vector((-.75,-.66,.45)); ANCH["srv"]=Vector((.65,.6,.5)); z=sm(pr(t,a,b)); look((-1.55+.75*z,-6.7+.35*z,.75-.1*z),(0,0,-.08),44,focus=(0,-.1,.2),fstop=2.4)
    return tick
def sh_track():
    studio(RED,(.050,.030,.075)); a,b=RNG["track"]; P=[(-.62,.10,.98),(.62,.25,.62),(-.40,.0,-.98)]; G=[panel(f"site{c}.png",1.12,.83,.08,.07,.75,name="s"+c)[0] for c in "ABC"]; frm=[emis(f"fr{i}",RED,0) for i in range(3)]; fr=[]
    for i in range(3): r=curve([(x*.565,-.045,z*.42) for x,z in [(math.copysign(1-.13*(1-abs(math.cos(q))),math.cos(q)),math.copysign(1,math.sin(q))) for q in ()]] or [(-.5,-.045,.42),(.5,-.045,.42),(.565,-.045,.355),(.565,-.045,-.355),(.5,-.045,-.42),(-.5,-.045,-.42),(-.565,-.045,-.355),(-.565,-.045,.355)],.014,frm[i],4,True); r.data.splines[0].use_smooth=False; r.parent=G[i]; fr.append(r)
    tag,mt=panel("gid.png",.98,.392,.07,.06,.6,name="gid",body=METAL((.6,.12,.08),.3,"rb")); C=Vector((.18,-.45,-.16)); tm=emis("th",RED,2.4); th=[curve([(0,0,0)]*25,.017,tm,4) for _ in P]; pk=[glowball(.032,RED,16,.5) for _ in range(6)]; quiet(); g0,j,cut=w_("s5","एक")-.1,w_("s5","सारी")-.25,w_("s5","हटाओ")-.12; lt=lamp((.2,-1.3,-.1),0,RED,.4)
    def tick(t):
        dust(t); off=cl((t-cut)/.5); kt=spr(t,g0,6.,7.); kz=1-eo(pr(t,cut,cut+.22)); put(tag,C+Vector((0,-.05,.02*math.sin(t*2))),kt*max(kz,1e-3),0,.0+(1-kz)*.8,.10*math.sin(t*1.2)); hide(tag,kt<.02 or kz<.02); lt.data.energy=22*cl(kt)*kz
        for i,(o,p) in enumerate(zip(G,P)):
            k=spr(t,a+.05+i*.16,5.6,7.); q=Vector(p)+Vector((0,0,.025*math.sin(t*1.7+i*2)-(1-k)*.6)); put(o,q,k,0,0,(.32,-.34,.26)[i]+.06*math.sin(t+i)); hide(o,k<.02)
            r=eo(pr(t,j+i*.22,j+.42+i*.22))*(kz if t>cut else 1); B=q+Vector((0,-.07,(-.40,-.38,.40)[i])); M=(C+B)/2+Vector((.25*(-1)**i,-.25,0)); pt=[]
            for u in np.linspace(0,1,25): v=u*r if t<=cut else 1-(1-u)*max(r,.001); pt.append((1-v)**2*C+2*v*(1-v)*M+v*v*B)
            setpts(th[i],pt); th[i].hide_render=r<.02; on=cl((t-j-.42-i*.22)/.1); col=GRN if t>cut else RED; e=[n for n in frm[i].node_tree.nodes if n.type=="EMISSION"][0]; e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=1.7*on; fr[i].hide_render=on<.02
            for h in (0,1):
                z=pk[i*2+h]; v=((t*1.1+h*.5+i*.3)%1); hide(z,on<1 or t>cut); put(z,(1-v)**2*C+2*v*(1-v)*M+v*v*B)
        ANCH["gid"]=C; z=sm(pr(t,a,b)); look((.75-1.1*z,-6.6+.3*z,.35),(0,0,-.02),44,focus=(0,-.2,0),fstop=2.4)
    return tick
def sh_photo():
    studio(YEL,(.022,.050,.105)); a,b=RNG["photo"]; g,m=polaroid(1.75); p=pin(); rg=[emis(f"pr{i}",RED,0) for i in range(2)]; rr=[ring(.3,.012,x) for x in rg]; bar=rbox(2.1,.045,.06,.02,emis("scan",CYN,9)); sh_=sphere(1,mat=halo("sch",CYN,.4,5.),seg=32); sh_.visible_shadow=False; quiet(); loc=w_("s6","location")-.05; cl_=w_("s6","metadata")-.02; lt=lamp((0,-.8,0),0,CYN,.3); done=cl_+.75
    def tick(t):
        dust(t); k=spr(t,a+.02,5.,6.); rz=.40-.55*sm(pr(t,a,b))+.03*math.sin(t*1.3); put(g,(0,.05,.10+(1-k)*1.1),1.,-.10,.05*math.sin(t*.8)+(1-k)*.5,rz); R=g.matrix_basis if False else Matrix.Translation(g.location)@g.rotation_euler.to_matrix().to_4x4(); at_=R@Vector((.24,-.03,-.10)); kp=spr(t,loc,6.5,9.); u=1.03-2.06*sm(pr(t,cl_,cl_+.7)); off=t>cl_ and u<-.05; fly=eo(pr(t,cl_+.36,cl_+.95)); put(p,at_+Vector((.0+.5*fly,-.02-.9*fly-(1-min(1,kp))*.8,1.7*fly*0+.9*fly)),1.35*cl(kp,0,1.2)*(1-fly),-.18,0,.2+5*fly); hide(p,kp<.02 or fly>.97)
        for i,o in enumerate(rr): v=((t-loc)*.9+i*.5)%1; put(o,at_+Vector((0,-.03,0)),.3+1.2*v,-.10,0,rz); o.hide_render=t<loc+.15 or fly>.02; setE(rg[i],1.6*(1-v)**1.2); o.hide_render=o.hide_render or v>.85
        s=0<pr(t,cl_-.12,cl_)and t<cl_+.8; c=R@Vector((0,-.09,u)); put(bar,c,1,-.10,0,rz); hide(bar,not s); put(sh_,c); sh_.scale=(1.25,.10,.08); sh_.rotation_euler=(0,0,rz); hide(sh_,not s); lt.location=c+Vector((0,-.5,0)); lt.data.energy=18*s
        ANCH["pin"]=at_+Vector((.02,-.2,.50)); ANCH["pic"]=R@Vector((-.6,-.05,.6)); z=sm(pr(t,a,b)); z2=eo(pr(t,loc-.3,loc+.9)); look((-.5+.8*z,-6.3+.35*z2,.45),(.03*z2,0,.05),44,focus=at_,fstop=2.)
    return tick
def onionprof(R,h):
    """half outline of an onion: flat root, wide body, drawn-out neck"""
    P=[(.10,-.86),(.30,-.835),(.58,-.70),(.83,-.44),(.97,-.10),(.985,.18),(.90,.44),(.72,.66),(.50,.83),(.31,.98),(.19,1.14),(.13,1.32),(.10,1.50)]; Q=[spl(u*(len(P)-1),[(i,p) for i,p in enumerate(P)]) for u in np.linspace(0,1,46)]; return [(r*R,z*h) for r,z in Q]
def sh_onion():
    studio(VIO,(.045,.022,.095)); a,b=RNG["onion"]; SH=[]; cols=[((.42,.045,.14),(.20,.015,.06)),((.62,.13,.30),(.34,.05,.16)),((.80,.45,.62),(.55,.20,.40)),((.88,.72,.80),(.66,.40,.58))]
    for li,(c1,c2) in enumerate(cols):
        k=K(f"on{li}"); p=k.n("BsdfPrincipled",Roughness=.30); p.inputs["Coat Weight"].default_value=.55; p.inputs["Coat Roughness"].default_value=.18; p.inputs["Subsurface Weight"].default_value=0.; ux,uy=k.uv(); cb=k.n("CombineXYZ"); k.l(k.mul(ux,34.),cb.inputs[0]); k.l(k.mul(uy,1.3),cb.inputs[1]); nz=k.n("TexNoise",Scale=2.2,Detail=4.); k.l(cb.outputs[0],nz.inputs["Vector"]); f=k.rng(nz.outputs[0],.36,.64); col=k.mixc(f,c2,c1); vein=k.math("POWER",k.math("ABSOLUTE",k.math("SINE",k.mul(ux,math.pi*22))),14.); col=k.mixc(k.mul(vein,.45),col,c2); col=k.mixc(k.rng(uy,.80,1.,0.,.7),col,(.55,.36,.14)); col=k.mixc(k.rng(uy,.10,0.,0.,.8),col,(.50,.38,.22)); k.l(col,p.inputs["Base Color"]); bp=k.n("Bump",Strength=.35,Distance=.02); k.l(k.add(nz.outputs[0],k.mul(vein,-.5)),bp.inputs["Height"]); k.l(bp.outputs[0],p.inputs["Normal"]); tr=k.n("BsdfTranslucent"); k.l(col,tr.inputs[0]); m=k.fin(k.mixs(.22,p.outputs[0],tr.outputs[0]))
        R=.98-.17*li; pr_=onionprof(R,R*.93); n=len(pr_); hv=[]; M=44
        for s in (0,1):
            V=[];F=[];U=[]
            for i in range(M+1):
                an=math.pi/2+s*math.pi+math.pi*i/M; rb=1+.012*math.sin(an*11)
                for j,(r,z) in enumerate(pr_): V.append((r*rb*math.cos(an),r*rb*math.sin(an),z)); U.append((i/M*.5+s*.5,j/(n-1)))
            for i in range(M):
                for j in range(n-1): F.append((i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1))
            me=bpy.data.meshes.new("on"); me.from_pydata(V,[],F); u=me.uv_layers.new(name="UVMap")
            for l in me.loops: u.data[l.index].uv=U[l.vertex_index]
            o=link("on",me); me.materials.append(m); smooth(o); q=o.modifiers.new("s","SOLIDIFY"); q.thickness=.035; q.offset=-1; e=group("half",[o]); o.location=(0,0,.86*R*.93); hv.append(e)
        SH.append((R,hv))
    g,L=server(.46,3,.10,.34); core=halo("core",CYN,1.0,5.); hb=sphere(.62,mat=core,seg=48); hb.visible_shadow=False; lt=lamp((0,-.2,0),0,CYN,.2); roots=curve([(0,0,0),(0,0,-.02)],.001,pbr("rt",(.4,.32,.2),.8),2); quiet(); op=w_("s7","onion")-.05; tor=w_("s7","Tor")-.1
    rb=[emis(f"rb{i}",(VIO,CYN,GRN)[i],0) for i in range(3)]; rs=[ring(1.,.012,x,96) for x in rb]
    def tick(t):
        dust(t); k=spr(t,a+.02,4.6,5.4); base=Vector((0,.05,-1.02)); br=1+.012*math.sin(t*2.2); yaw=.35-.10*(t-a); mx=0
        for li,(R,hv) in enumerate(SH):
            u=spr(t,op+.05+li*.30,3.2,3.4); mx=max(mx,u) if li==3 else mx; an=u*(1.18-.20*li)
            for s,e in enumerate(hv): e.rotation_mode="ZYX"; put(e,base+Vector((0,0,(1-k)*-1.2+.03*li)),1.12*br*cl(k,0,1.1),0,(-1 if s==0 else 1)*an,yaw*(1-cl(u)))
        hide(g,mx<.03); put(g,(0,-.05,-.08+.03*math.sin(t*1.8)),1.45*cl(mx,0,1.1),0,0,-.5+.5*(t-op)*.5); put(hb,(0,1.75,.02),2.25*(.9+.1*math.sin(t*3))); hb.hide_render=mx<.02; setH(core,.8*cl(mx)); lt.location=(0,-.05,-.15); lt.data.energy=20*cl(mx)
        for i,o in enumerate(rs): v=spr(t,w_("s7","IP")-.1+i*.18,5.,6.); put(o,(0,-.05,-.12),(.62+.13*i)*v,.3*math.sin(t*.7+i),.0,t*(.7-.25*i)+i*1.1); o.hide_render=v<.02; setE(rb[i],2.6*cl(v))
        ANCH["core"]=Vector((.15,-.3,-.05)); z=sm(pr(t,a,b)); look((.4-.8*z,-6.9+.5*z,1.25-.35*z),(0,0,-.02),40,focus=(0,-.35,-.1),fstop=2.6)
    return tick
def sh_truth():
    studio(YEL,(.022,.046,.095)); a,b=RNG["truth"]; st=METAL((.50,.52,.56),.24,"steel"); br=METAL((.80,.50,.14),.22,"brass"); body=rbox(1.35,1.12,.46,.17,br); kp=cyl(.17,.05,(0,-.24,.02),"Y",st,64,bevel=.012); dk=pbr("hole",(.003,.003,.004),.6,0,0,3,0); h1=cyl(.055,.02,(0,-.272,.05),"Y",dk,40); h2=rbox(.045,.15,.02,.006,dk); h2.location=(0,-.272,-.03); pl=group("lockb",[body,kp,h1,h2]); led=emis("lled",RED,0); bz=ring(.235,.014,led,64); bz.location=(0,-.236,.02); bz.parent=pl
    for x in(-.52,.52):
        for z in(-.42,.42): q=cyl(.038,.02,(x,-.236,z),"Y",st,24,bevel=.006); q.parent=pl
    pts=[(0,0,-.62),(0,0,.0)]+[(.40-.40*math.cos(q),0,.34+.40*math.sin(q)) for q in np.linspace(0,math.pi,30)]+[(.80,0,.0),(.80,0,-.17)]; sk=curve(pts,.095,st,12); quiet(); no=w_("s8","नहीं")-.06; ok=w_("s8","हक़")-.06; lt=lamp((0,-1.5,.2),0,RED,.4)
    def tick(t):
        dust(t); k=spr(t,a+.02,5.,6.); o_=spr(t,no,8.,11.)-spr(t,ok,13.,9.); jl=.05*math.exp(-6*max(0,t-no))*math.sin(40*(t-no))*(t>no); jo=.04*math.exp(-8*max(0,t-ok))*math.sin(45*(t-ok))*(t>ok); rz=-.45+.62*sm(pr(t,a,b))+.03*math.sin(t*1.1); M=Vector((0,0,-.30+(1-k)*1.6+jo*.4)); put(pl,M,1.12,0,jl,rz); put(sk,M+Matrix.Rotation(rz,3,"Z")@Vector((-.45,0,(.62+.22*o_)*1.12)),1.12,0,jl,rz-.55*max(0,o_))
        g=t>ok; e=[n for n in led.node_tree.nodes if n.type=="EMISSION"][0]; e.inputs[0].default_value=(*(GRN if g else RED),1); v=cl((t-no)/.1); e.inputs[1].default_value=2.4*v; bz.hide_render=v<.02; lt.data.color=GRN if g else RED; lt.data.energy=v*(24+60*math.exp(-5*max(0,t-(ok if g else no)))); z=sm(pr(t,a,b)); hitk=.12*math.exp(-6*max(0,t-ok))*(t>ok); ANCH["lock"]=Vector((.5,-.4,-.2)); look((.6-.9*z,-6.6+.3*z+hitk,.5-.1*z),(0,0,.02),46,focus=M+Vector((0,-.25,.1)),fstop=2.)
    return tick
def sh_end():
    studio(CYN,(.022,.065,.13)); a,b=RNG["end"]; ph=phone(T+"scr_follow.png"); g,m=panel("site.png",1.75,1.29,.10,.10,.75); lk=METAL((.20,.9,.42),.25,"gl"); body=rbox(.42,.34,.14,.06,pbr("gb",(.06,.75,.25),.25,.3,.05,4.,0,coat=1.)); sk=curve([(-.125,0,.10),(-.125,0,.22)]+[(-.125*math.cos(q),0,.26+.125*math.sin(q)) for q in np.linspace(0,math.pi,20)]+[(.125,0,.22),(.125,0,.10)],.032,METAL((.7,.72,.76),.2,"s2"),8); lock=group("lk",[body,sk]); quiet(); f=w_("s9","follow"); rr=emis("tap",YEL,0); r1=ring(.12,.008,rr,48)
    def tick(t):
        dust(t); k=spr(t,a+.02,5.,6.); put(g,(-.12,.75,.50+.03*math.sin(t*1.4)-(1-k)*.6),k,0,0,.34-.05*(t-a)); k3=spr(t,a+.45,6.,8.); put(lock,(.68,.30,1.02+.03*math.sin(t*1.7)),k3*1.15,0,0,-.3+.2*math.sin(t*1.2)); hide(lock,k3<.02)
        kp=spr(t,a+.9,4.8,5.6); tap=math.exp(-7*abs(t-f-.15)); put(ph,(.12,-.55+.03*tap,-.22+(1-kp)*-2.2+.02*math.sin(t*1.5)),1.18,-.03,0,-.30+.36*eo(pr(t,a+.9,a+3.))); hide(ph,kp<.01); v=pr(t,f+.12,f+.7); c=ph.matrix_basis@Vector((0,-.075,-.145)); put(r1,c,.6+1.8*v,0,0,ph.rotation_euler[2]); r1.hide_render=not 0<v<1; setE(rr,5*(1-v)); z=sm(pr(t,a,b)); look((-.5+.75*z,-6.7+.5*z,.45),(.02,0,-.07),45,focus=ph.location if kp>.3 else (0,.6,.4),fstop=2.6)
    return tick
BUILD={n:globals()["sh_"+n] for n in NAMES}
if __name__=="__main__":
    OUT=arg("--out",HERE_+"/frames"); os.makedirs(OUT,exist_ok=True); names=NAMES if sys.argv[1]=="all" else sys.argv[1].split(","); stl=arg("--stills",None)
    for n in names:
        a,b=RNG[n]; F=list(range(math.ceil(a*FPS-1e-6),math.ceil(b*FPS-1e-6))); an={}
        if stl: F=[int(round(lerp(a,b,float(q))*FPS)) for q in stl.split(",")]
        fn=lambda i:f"{OUT}/"+(f"{n}_{i:05d}.jpg" if stl else f"{i:05d}.jpg"); todo=[i for i in F if stl or not os.path.exists(fn(i))]; pt=arg('--part','0/1').split('/'); todo=todo[int(pt[0])::int(pt[1])]
        if not todo and os.path.exists(f"{OUT}/{n}.json"): continue
        tick=BUILD[n](); t0=time.time()
        for i in F:
            tick(i/FPS); bpy.context.view_layer.update(); an[i]={k:[round(c,4) for c in world_to_camera_view(L_.S,L_.CAM,Vector(v))] for k,v in ANCH.items()}
            if i in todo and "--dry" not in sys.argv: L_.S.render.filepath=fn(i); L_.S.frame_current=i; L_.S.cycles.seed=i; bpy.ops.render.render(write_still=True)
        json.dump(an,open(f"{OUT}/{n}.json","w")); print(n,len(todo),"frames",round((time.time()-t0)/max(1,len(todo)),2),"s/frame",flush=True)
