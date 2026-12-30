"""Surface and sea-bed shots: hookA hookB repeater anchor repair end.  Every tick is a pure function of t."""
from lib import *
import lib as L_
import numpy as np
from mathutils import Quaternion, Euler
TAU=2*math.pi; LOOP=math.ceil(TL["dur"]*FPS-1e-6)/FPS   # frame 0 of the next loop
# ================================================ helpers
def io(x): return x**3*(x*(6*x-15)+10)                         # smootherstep: camera moves
def cheap():
    """sea-bed shots are lit by sun + fog colour: deep bounces add cost, not light"""
    c=L_.S.cycles; c.max_bounces=3; c.diffuse_bounces=1; c.glossy_bounces=2; c.transmission_bounces=1
def damp(g,f,k): return math.exp(-k*g)*math.cos(TAU*f*g) if g>0 else 1.
def ks(t,keys):
    """smooth path through keys (monotone-ish Hermite), so the camera never stops dead at a key"""
    if t<=keys[0][0]: return Vector(keys[0][1])
    if t>=keys[-1][0]: return Vector(keys[-1][1])
    T=[k[0] for k in keys]; P=[Vector(k[1]) for k in keys]; n=len(P); i=max(j for j in range(n-1) if t>=T[j]); h=T[i+1]-T[i]; u=(t-T[i])/h
    def tg(j): return (P[1]-P[0])*(.7/(T[1]-T[0])) if j==0 else Vector((0,)*len(P[0])) if j==n-1 else (P[j+1]-P[j-1])/(T[j+1]-T[j-1])
    return P[i]*(2*u**3-3*u*u+1)+tg(i)*h*(u**3-2*u*u+u)+P[i+1]*(3*u*u-2*u**3)+tg(i+1)*h*(u**3-u*u)
def hand(t,a=.02): return Vector((math.sin(t*1.13)+.5*math.sin(t*2.31+1),.4*math.sin(t*.91+2),math.sin(t*1.47+.7)+.45*math.sin(t*2.9)))*a
def shake(g,a,k=5.): return Vector((math.sin(g*34),0,math.sin(g*41+.6)))*a*math.exp(-g*k)*min(1,g*20) if g>0 else Vector((0,0,0))
def empty(n="e"): e=bpy.data.objects.new(n,None); L_.S.collection.objects.link(e); return e
def kids(e,ob):
    for q in ob: q.parent=e
def nosh(o):
    o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o
def clear(test):
    """remove set-dressing (rocks, weed) standing where the camera or the action goes"""
    for o in L_.S.objects:
        m=o.data.materials[0].name if getattr(o,"data",None) and getattr(o.data,"materials",None) and o.data.materials and o.data.materials[0] else ""
        if m.startswith("rock"): p=o.location; r=max(o.scale)
        elif m.startswith(("weed","coral")) and o.type=="CURVE": p=Vector(o.data.splines[0].points[0].co[:3]); r=.1
        else: continue
        if test(p.x,p.y,r): o.hide_render=True
def rock(x,y,s,sc,sd,z=0,rot=0):
    m=bpy.data.materials.get("rock") or pbr("rock2",(.16,.15,.13),.9,0,.5,3.,.9,9.,dirt=(.05,.075,.06))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1,location=(x,y,bedh(x,y)+z)); q=bpy.context.object
    for w in q.data.vertices: n=w.co.normalized(); w.co=n*(1+.40*noise.noise(n*1.3+Vector((sd,0,0)))+.16*noise.noise(n*3.4+Vector((0,sd,0)))+.06*noise.noise(n*9+Vector((0,0,sd)))+.02*noise.noise(n*24+Vector((0,0,sd))))
    smooth(q); q.scale=[s*c for c in sc]; q.rotation_euler=(0,0,rot); q.data.materials.append(m); return q
def grass(x,y,n,seed,h=.6):
    m=bpy.data.materials.get("weed") or pbr("weed2",(.09,.17,.07),.7,0,.4,8,.1); R=random.Random(seed)
    for i in range(n):
        H=h*R.uniform(.5,1.1); a=R.uniform(0,TAU); L=R.uniform(.05,.3)*h; X=x+R.gauss(0,.12); Y=y+R.gauss(0,.1); c=curve([(X+L*math.cos(a)*(q/9)**1.7,Y+L*math.sin(a)*(q/9)**1.7,bedh(X,Y)-.02+H*q/9) for q in range(10)],.013,m,2)
        for q,p in enumerate(c.data.splines[0].points): p.radius=1.1-q/9
def fogf(d): return 1-math.exp(-L_.FOG[1]*d) if L_.FOG else 0
# ------------------------------------------------ silt: camera-facing smoke cards, one shared shader; object colour = (alpha, seed, age)
def siltmat(dist,lit=(.46,.49,.42),dk=(.13,.20,.20)):
    f=fogf(dist); mxc=lambda c:tuple(lerp(c[i],SEA[i],f) for i in range(3)); k=N("silt"); tc=k.n("TexCoord"); oi=k.n("ObjectInfo"); sp=k.n("SeparateColor"); k.l(oi.outputs["Color"],sp.inputs[0])
    xy=k.n("SeparateXYZ"); k.l(tc.outputs["Object"],xy.inputs[0]); cb=k.n("CombineXYZ"); k.l(k.math("MULTIPLY",sp.outputs[1],37.),cb.inputs[0]); k.l(k.math("MULTIPLY",sp.outputs[1],91.),cb.inputs[1]); k.l(sp.outputs[2],cb.inputs[2]); ad=k.n("VectorMath"); ad.operation="ADD"; k.l(tc.outputs["Object"],ad.inputs[0]); k.l(cb.outputs[0],ad.inputs[1])
    nz=k.n("TexNoise",Scale=1.5,Detail=6.,Roughness=.58,Distortion=.5); k.l(ad.outputs[0],nz.inputs["Vector"]); ln=k.n("VectorMath"); ln.operation="LENGTH"; k.l(tc.outputs["Object"],ln.inputs[0]); r=ln.outputs["Value"]
    fall=k.math("MAXIMUM",k.math("SUBTRACT",1.,k.math("POWER",r,1.5)),0.); d=k.n("MapRange"); d.interpolation_type="SMOOTHSTEP"; d.inputs[1].default_value=.30; d.inputs[2].default_value=.95; k.l(k.math("ADD",k.math("MULTIPLY",nz.outputs[0],.95),k.math("SUBTRACT",k.math("MULTIPLY",fall,.55),.18)),d.inputs[0])
    al=k.math("MULTIPLY",k.math("MULTIPLY",d.outputs[0],k.math("SMOOTH_MIN",k.math("MULTIPLY",fall,1.8),1.)),sp.outputs[0]); al=k.math("MINIMUM",al,1.)
    sh=k.math("ADD",k.math("MULTIPLY",xy.outputs[1],.42),k.math("ADD",k.math("MULTIPLY",k.math("SUBTRACT",nz.outputs[0],.5),1.6),.45)); rp=k.n("ValToRGB"); rp.color_ramp.elements[0].color=(*mxc(dk),1); rp.color_ramp.elements[1].color=(*mxc(lit),1); k.l(sh,rp.inputs[0])
    e=k.n("Emission",Strength=1.); k.l(rp.outputs[0],e.inputs[0]); tr=k.n("BsdfTransparent"); mx=k.n("MixShader"); k.l(al,mx.inputs[0]); k.l(tr.outputs[0],mx.inputs[1]); k.l(e.outputs[0],mx.inputs[2]); return k.end(mx.outputs[0],False)
def nearsnow(B):
    """marine snow right in front of the lens turns into a big blob: fade it out by size"""
    for q in B["fl"]:
        d=(q.location-L_.CAM.location).length; b=q.get("s0") or q.scale[0]; q["s0"]=b; q.scale=[b*max(.001,sm(pr(d,.9,2.2)))]*3
class Silt:
    """P: list of dicts b(irth) p(os) v(elocity) r0 r1 life a(lpha)"""
    def __init__(s,P,dist=6,**kw):
        L_.S.cycles.transparent_max_bounces=48; m=siltmat(dist,**kw); me=bpy.data.meshes.new("card"); me.from_pydata([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[],[(0,1,2,3)]); me.materials.append(m); s.P=P; s.o=[nosh(link("card",me)) for _ in P]
        R=random.Random(len(P)); s.k=[(R.random(),R.uniform(-3,3),R.uniform(-.25,.25)) for _ in P]
    def tick(s,t):
        cq=CAMQ()
        for p,o,(sd,ro,rv) in zip(s.P,s.o,s.k):
            g=t-p["b"]; L=p["life"]
            if not 0<g<L: o.hide_render=True; continue
            o.hide_render=False; e=1-math.exp(-g*2.6); o.location=Vector(p["p"])+Vector(p["v"])*(e/2.6*2.2+.05*g); o.rotation_mode="QUATERNION"; o.rotation_quaternion=cq@Quaternion((0,0,1),ro*.12+rv*g); o.scale=[lerp(p["r0"],p["r1"],1-math.exp(-g*1.7))]*3
            u=g/L; o.color=(p["a"]*min(1,g*7)*(1-sm(u))**1.2,sd,.16*g+sd*5,1)
def CAMQ(): return L_.CAM.rotation_quaternion.copy()
def burst(R,n,c,t0,sx=1.4,sz=.7,r=(.15,.6),life=(1.6,3.2),a=.6,spread=.1):
    o=[]
    for i in range(n): an=R.uniform(0,TAU); q=R.random()**.6; o.append(dict(b=t0+R.uniform(0,.12),p=Vector(c)+Vector((R.gauss(0,spread),R.gauss(0,spread),R.uniform(.02,.12))),v=Vector((math.cos(an)*sx*q,math.sin(an)*sx*q*.8,R.uniform(.08,1)*sz)),r0=r[0]*R.uniform(.6,1.2),r1=r[1]*R.uniform(.6,1.3),life=R.uniform(*life),a=a*R.uniform(.6,1)))
    return o
# ------------------------------------------------ water bits
def clearmat(name,tint=(1,1,1),white=0.,blend=.25):
    """bubble / drop: mirror rim, clear middle; no refraction rays, so no noise"""
    k=N(name); g=k.n("BsdfGlossy",Roughness=.03,Color=(*tint,1)); tr=k.n("BsdfTransparent"); lw=k.n("LayerWeight",Blend=blend); mx=k.n("MixShader"); f=lw.outputs["Facing"]
    if white: f=k.math("ADD",k.math("MULTIPLY",f,1-white),white)
    k.l(f,mx.inputs[0]); k.l(tr.outputs[0],mx.inputs[1]); k.l(g.outputs[0],mx.inputs[2]); return k.end(mx.outputs[0],False)
class Pulse:
    """packet of light inside the cable: gaussian glow through the jacket (additive sleeve), soft halo, real light"""
    def __init__(s,n=1,e=12,r=CR,col=CY):
        s.it=[]; s.e=e
        for i in range(n):
            k=N("pm"); tc=k.n("TexCoord"); sp=k.n("SeparateXYZ"); k.l(tc.outputs["Object"],sp.inputs[0]); G=lambda w:k.math("EXPONENT",k.math("MULTIPLY",k.math("POWER",k.math("ABSOLUTE",k.math("DIVIDE",sp.outputs[0],w)),2.),-1.)); v=k.n("Value"); v.label="S"; lw=k.n("LayerWeight",Blend=.5); fc=k.math("ADD",k.math("MULTIPLY",k.math("SUBTRACT",1.,lw.outputs["Facing"]),.75),.25)
            e1=k.n("Emission",Color=(*col,1)); k.l(k.math("MULTIPLY",k.math("MULTIPLY",k.math("MULTIPLY",G(.30),fc),v.outputs[0]),3.2),e1.inputs[1]); e2=k.n("Emission",Color=(.60,.93,1.,1)); k.l(k.math("MULTIPLY",k.math("MULTIPLY",k.math("MULTIPLY",G(.13),fc),v.outputs[0]),4.6),e2.inputs[1]); tr=k.n("BsdfTransparent"); a1=k.n("AddShader"); a2=k.n("AddShader"); k.l(e1.outputs[0],a1.inputs[0]); k.l(e2.outputs[0],a1.inputs[1]); k.l(a1.outputs[0],a2.inputs[0]); k.l(tr.outputs[0],a2.inputs[1]); m=k.end(a2.outputs[0],False)
            h=halo("ph",col,.3,3.4); a=nosh(cyl(r*1.10,1.7,(0,0,0),"X",m,40,cap=False)); b=nosh(sphere(r*4.2,mat=h,seg=32)); b.scale=(1.9,1,1); s.it.append((a,b,point((0,0,0),e,col,.22),m,h))
    def put(s,i,p,tan,on=1.):
        a,b,l,m,h=s.it[i]; q=Vector((1,0,0)).rotation_difference(Vector(tan)); l.hide_render=on<.02
        for o in (a,b): o.location=p; o.rotation_mode="QUATERNION"; o.rotation_quaternion=q; o.hide_render=on<.02
        l.location=Vector(p)+Vector((0,-.12,.3)); l.data.energy=s.e*on; setH(m,on); setH(h,.26*on)
class Bubbles:
    """each bubble is shed at birth time b from pos(b)+offset, then rises and wobbles"""
    def __init__(s,n,seed,birth,pos,size=(.010,.045),spread=.3):
        R=random.Random(seed); k=N("bub"); lw=k.n("LayerWeight",Blend=.32); g=k.n("BsdfGlossy",Roughness=.03); em=k.n("Emission",Color=(.42,.85,.95,1),Strength=.55); m0=k.n("MixShader"); m0.inputs[0].default_value=.6; k.l(g.outputs[0],m0.inputs[1]); k.l(em.outputs[0],m0.inputs[2]); tr=k.n("BsdfTransparent"); mx=k.n("MixShader"); k.l(k.math("ADD",k.math("MULTIPLY",lw.outputs["Facing"],.85),.05),mx.inputs[0]); k.l(tr.outputs[0],mx.inputs[1]); k.l(m0.outputs[0],mx.inputs[2]); m=k.end(mx.outputs[0],False); e=sphere(1,mat=m,seg=20); e.hide_render=True; s.B=[]
        for i in range(n): b=birth(R); q=nosh(link("b",e.data)); r=lerp(size[0],size[1],R.random()**2.2); s.B.append((q,b,Vector(pos(b))+Vector((R.gauss(0,spread),R.gauss(0,spread*.5),R.uniform(-.6,.7))),r,R.random()))
    def tick(s,t):
        for q,b,p,r,k in s.B:
            g=t-b; q.hide_render=not 0<g<4
            if q.hide_render: continue
            v=.55+9*r+.4*k; w=min(1,g*3); q.location=p+Vector((.06*w*math.sin(g*(5+4*k)+k*9),.05*w*math.cos(g*(4+3*k)+k*5),v*(g-.18*(1-math.exp(-g/.18))))); q.scale=(r*min(1,g*9)*(1+.12*math.sin(g*11+k*9)),r*min(1,g*9),r*min(1,g*9)*(1-.12*math.sin(g*11+k*9)))
class Splash:
    """crown sheet + ballistic drops + ring waves on a fine patch laid over the ocean mesh"""
    NA,NZ=84,12
    def __init__(s,oc,ts,amp=1.,n=150,seed=3,c=(0,0)):
        s.oc=oc; s.t=ts; s.A=amp; s.c=c; R=random.Random(seed); s.R=R; na,nz=s.NA,s.NZ
        k=N("sheet"); g=k.n("BsdfGlossy",Roughness=.08,Color=(1,.95,.9,1)); df=k.n("BsdfTranslucent",Color=(.85,.88,.92,1)); d2=k.n("BsdfDiffuse",Color=(.8,.85,.9,1)); w=k.n("MixShader"); w.inputs[0].default_value=.5; k.l(df.outputs[0],w.inputs[1]); k.l(d2.outputs[0],w.inputs[2]); m1=k.n("MixShader"); m1.inputs[0].default_value=.45; k.l(w.outputs[0],m1.inputs[1]); k.l(g.outputs[0],m1.inputs[2])
        uv=k.n("TexCoord"); sp=k.n("SeparateXYZ"); k.l(uv.outputs["UV"],sp.inputs[0]); mp=k.n("Mapping"); mp.inputs["Scale"].default_value=(26,3.2,1); k.l(uv.outputs["UV"],mp.inputs[0]); nz_=k.n("TexNoise",Scale=1.,Detail=4.); k.l(mp.outputs[0],nz_.inputs["Vector"]); v=k.n("Value"); v.label="S"
        a=k.n("MapRange"); a.inputs[1].default_value=0; a.inputs[2].default_value=.22; k.l(k.math("SUBTRACT",nz_.outputs[0],k.math("ADD",k.math("MULTIPLY",sp.outputs[1],.34),.24)),a.inputs[0]); tr=k.n("BsdfTransparent"); mx=k.n("MixShader"); k.l(k.math("MULTIPLY",a.outputs[0],v.outputs[0]),mx.inputs[0]); k.l(tr.outputs[0],mx.inputs[1]); k.l(m1.outputs[0],mx.inputs[2]); s.sm=k.end(mx.outputs[0],False)
        me=bpy.data.meshes.new("crown"); me.from_pydata([(0,0,0)]*(na*nz),[],[(j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i) for j in range(nz-1) for i in range(na)]); u=me.uv_layers.new()
        for f in me.polygons:
            for li,(di,dj) in zip(f.loop_indices,((0,0),(1,0),(1,1),(0,1))): i=f.index%na; j=f.index//na; u.data[li].uv=((i+di)/na,(j+dj)/(nz-1))
        s.cr=smooth(link("crown",me)); me.materials.append(s.sm); s.cr.visible_shadow=False
        dm=clearmat("drop",(1.,.97,.93),.30,.45); e=sphere(1,mat=dm,seg=14); e.hide_render=True; s.D=[]
        for i in range(n):
            an=R.uniform(0,TAU); up=R.uniform(1.2,4.6)*amp**.5; s.D.append((link("d",e.data),R.uniform(-.02,.13),an,R.uniform(.25,1.)*(2.2-.25*up),up,lerp(.006,.032,R.random()**2.5)*amp**.5))
        for q in s.D: q[0].visible_shadow=False
        # ring waves: geometry-nodes offset on the ocean mesh itself, so shading stays identical
        ng=bpy.data.node_groups.new("ring","GeometryNodeTree"); ng.interface.new_socket("G",in_out="INPUT",socket_type="NodeSocketGeometry"); ng.interface.new_socket("G",in_out="OUTPUT",socket_type="NodeSocketGeometry"); n=ng.nodes; l=ng.links.new
        gi=n.new("NodeGroupInput"); go=n.new("NodeGroupOutput"); sp_=n.new("GeometryNodeSetPosition"); po=n.new("GeometryNodeInputPosition"); xy=n.new("ShaderNodeVectorMath"); xy.operation="MULTIPLY_ADD"; xy.inputs[1].default_value=(1,1,0); L=oc[0].location; xy.inputs[2].default_value=(L.x-c[0],L.y-c[1],0); ln=n.new("ShaderNodeVectorMath"); ln.operation="LENGTH"; l(po.outputs[0],xy.inputs[0]); l(xy.outputs[0],ln.inputs[0])
        def M(op,a,b=None):
            m=n.new("ShaderNodeMath"); m.operation=op
            for q,v in enumerate((a,b)):
                if v is None: continue
                if isinstance(v,(int,float)): m.inputs[q].default_value=v
                else: l(v,m.inputs[q])
            return m.outputs[0]
        def V(): v=n.new("ShaderNodeValue"); return v
        s.vR,s.vA,s.vD=V(),V(),V(); rr=ln.outputs["Value"]; x=M("SUBTRACT",rr,s.vR.outputs[0]); q=M("DIVIDE",x,.55); en=M("EXPONENT",M("MULTIPLY",M("MULTIPLY",q,q),-1.)); w=M("DIVIDE",M("MULTIPLY",M("MULTIPLY",en,M("COSINE",M("MULTIPLY",x,6.8))),s.vA.outputs[0]),M("ADD",M("MULTIPLY",rr,.5),1.)); q=M("DIVIDE",rr,.55); h=M("ADD",w,M("MULTIPLY",M("EXPONENT",M("MULTIPLY",M("MULTIPLY",q,q),-1.)),s.vD.outputs[0]))
        cb=n.new("ShaderNodeCombineXYZ"); l(h,cb.inputs[2]); l(cb.outputs[0],sp_.inputs["Offset"]); l(gi.outputs[0],sp_.inputs[0]); l(sp_.outputs[0],go.inputs[0]); mo=oc[0].modifiers.new("ring","NODES"); mo.node_group=ng
    def sea(s):
        dg=bpy.context.evaluated_depsgraph_get(); dg.update(); ev=s.oc[0].evaluated_get(dg); me=ev.to_mesh(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",v); ev.to_mesh_clear(); v=v.reshape(-1,3)+np.array(s.oc[0].location,np.float32); k=(abs(v[:,0]-s.c[0])<1)&(abs(v[:,1]-s.c[1])<1); return v[k]
    def tick(s,t):
        on=False
        for T in s.t: on|=-.01<t-T<3.2
        g=max([t-T for T in s.t if t>=T],default=-1); s.vR.outputs[0].default_value=1.5*max(g,0)+.25; s.vA.outputs[0].default_value=.15*s.A*math.exp(-g*.9)*min(1,g*8) if 0<g<4 else 0; s.vD.outputs[0].default_value=(-.24*math.exp(-g*5)*min(1,g*12)+.13*math.sin(math.pi*pr(g,.35,.95)))*s.A if g>0 else 0
        if on: v=s.sea(); w=np.exp(-((v[:,0]-s.c[0])**2+(v[:,1]-s.c[1])**2)/(2*.2**2)); s.h0=float((w*v[:,2]).sum()/w.sum())
        # crown + drops for the latest impact
        T=max([q for q in s.t if q<=t],default=None); g=-1 if T is None else t-T; cr=0<g<.75; s.cr.hide_render=not cr; h0=getattr(s,"h0",0.)
        if cr:
            A=s.A; na,nz=s.NA,s.NZ; V=[]; hh=max(0,(3.9*g-5.2*g*g))*A
            for j in range(nz):
                v=j/(nz-1)
                for i in range(na):
                    a=i/na*TAU; sp=.62+.75*noise.noise((math.cos(a)*3.1,math.sin(a)*3.1,T+g*.8))+.35*noise.noise((math.cos(a)*8,math.sin(a)*8,T)); h=hh*max(.12,sp)*v; r=(.40+.75*g**.7*A)*(1+.12*noise.noise((math.cos(a)*2,math.sin(a)*2,9+T)))+(.30+.7*g)*v**1.7*A*.7; V.append((s.c[0]+r*math.cos(a)*1.05,s.c[1]+r*math.sin(a)*.8,h0-.05+h))
            for q,p in zip(s.cr.data.vertices,V): q.co=p
            s.cr.data.update(); setH(s.sm,1-sm(pr(g,.3,.75)))
        for o,b,an,vr,vz,r in s.D:
            u=g-b; z=vz*u-4.6*u*u; o.hide_render=not(g>0 and u>0 and z>-.1)
            if o.hide_render: continue
            o.location=(s.c[0]+math.cos(an)*(.36+vr*u),s.c[1]+math.sin(an)*(.26+vr*u),h0+z); vel=Vector((math.cos(an)*vr,math.sin(an)*vr,vz-9.2*u)); st=1+min(1.3,vel.length*.22); o.rotation_mode="QUATERNION"; o.rotation_quaternion=vel.to_track_quat("Z","Y"); q=r*min(1,u*20); o.scale=(q,q,q*st)
def undersurf(H,size=240,y=14):
    """sea surface seen from below: ripples open Snell's window (sky) or mirror the dark water"""
    k=N("surf"); tc=k.n("TexCoord"); mp=k.n("Mapping"); mp.label="WAV"; mp.inputs["Scale"].default_value=(.75,1.,1); k.l(tc.outputs["Object"],mp.inputs[0]); n1=k.n("TexNoise",Scale=.55,Detail=4.,Roughness=.5,Distortion=.4); k.l(mp.outputs[0],n1.inputs["Vector"]); bp=k.n("Bump",Strength=1.,Distance=1.5); k.l(n1.outputs[0],bp.inputs["Height"]); ge=k.n("NewGeometry"); dt=k.n("VectorMath"); dt.operation="DOT_PRODUCT"; k.l(bp.outputs[0],dt.inputs[0]); k.l(ge.outputs["Incoming"],dt.inputs[1])
    r=k.n("ValToRGB"); E=r.color_ramp.elements; E[0].position=.16; E[0].color=(.010,.11,.17,1); E[1].position=.95; E[1].color=(.95,1.05,1.0,1)
    for p,c in ((.42,(.03,.24,.33,1)),(.62,(.16,.55,.66,1)),(.76,(.50,.88,.95,1))): e=E.new(p); e.color=c
    k.l(k.math("ABSOLUTE",dt.outputs["Value"]),r.inputs[0]); em=k.n("Emission",Strength=1.15); k.l(r.outputs[0],em.inputs[0]); bpy.ops.mesh.primitive_plane_add(size=size,location=(0,y,H)); q=bpy.context.object; q.data.materials.append(k.end(em.outputs[0])); nosh(q); mpn=mp
    def tick(t): mpn.inputs["Location"].default_value=(t*.22,t*.12,t*.42)
    return tick
# ================================================ hookA / end
# one continuous take: pose and camera are functions of u, frame 0 is u=0 and the end shot flows into u=-1/30
FT0,HIT=.86,1.40; Z0=1.95; GR=2*1.27/(HIT-FT0)**2
def poseA(u):
    z=Z0+.07*math.sin(1.83*u) if u<FT0 else Z0+.07-.5*GR*(min(u,HIT)-FT0)**2
    if u>HIT: v=GR*(HIT-FT0); z-=1.7*(u-HIT)+(v-1.7)*.10*(1-math.exp(-(u-HIT)/.10))
    f=sm(pr(u,FT0-.12,1.75)); return Vector((.05*math.sin(u*1.1+.4),0,z)),Vector((-.07+.05*math.sin(1.5*u+.6)-.34*f,.05*math.sin(1.25*u-.3)+.30*f,.13+.20*math.sin(1.35*u+.35)+.45*f))
def camA(u):
    f=io(pr(u,FT0-.02,1.72)); d=.13*u; return Vector((.10+.10*u,-4.12+d-.25*f,1.52-.45*f)),Vector((.0,0,1.80+.02*u-1.12*f))
def sh_surface(end=False):
    reset(.15); o=ocean(); ph=phone(HERE+("/scr_follow.png" if end else "/scr_reel.png")); area((1.6,-3.5,3.2),(0,0,1.9),2.,90,(1.,.86,.74)); area((-2.5,-1,3),(0,0,1.9),1.2,60,(.5,.7,1.))
    a,b=SHOT["end" if end else "hook"]; bd=[]; dr=[]; bre=a+.20
    if end:
        sp=Splash(o,[bre],1.15,170,11); R=random.Random(5); m=clearmat("drop",(1.,.97,.93),.30,.45); e=sphere(1,mat=m,seg=14); e.hide_render=True
        for i in range(34): q=link("bead",e.data); q.parent=ph; q.visible_shadow=False; r=R.uniform(.006,.015); q.scale=(r,r*.45,r*1.25); bd.append((q,R.uniform(-.31,.31),R.uniform(-.7,.74),R.uniform(.02,.5),R.random()))
        for i in range(90): q=link("drip",e.data); q.visible_shadow=False; dr.append((q,a+.55+3.3*R.random()**2.0,R.uniform(-.33,.33),R.uniform(.006,.017)))
    else: sp=Splash(o,[HIT],1.15,190,3)
    def pose(t):
        if not end: return poseA(t-a)
        g=t-a; u=t-LOOP; x=pr(g,.02,1.5); r=1+(-1)*math.exp(-4.6*x)*(1+3.2*x)*(1-x)**.6; r+=.055*math.sin(math.pi*pr(g,.75,2.3))**2
        p=Vector((.03*math.sin(g*.9),0,lerp(-1.25,Z0-.02,r)+.03*math.sin(g*1.5)*pr(g,1.,2.))); q=Vector((-.05-.38*(1-r)+.025*math.sin(g*1.1),.32*(1-r)+.03*math.sin(g*.9),.10+1.15*(1-r)+.07*math.sin(g*.85+1)))
        P,Q=poseA(u); w=io(pr(t,LOOP-1.9,LOOP-.25)); return p.lerp(P,w),q.lerp(Q,w)
    def tick(t):
        u=t-LOOP if end else t-a; octick(o,u); p,q=pose(t); ph.location=p; ph.rotation_euler=q; sp.tick(t if end else u); c,l=camA(u if not end else min(u,0)); foc=Vector((p.x,0,max(p.z,.4)))
        if end:
            g=t-a; w=io(pr(t,LOOP-3.6,LOOP-.12)); c2=ks(g,[(0,(-.75,-4.8,.90)),(1.35,(-.38,-4.55,1.32)),(5.2,(.02,-3.98,1.50))]); l2=ks(g,[(0,(0,0,.45)),(1.2,(0,0,1.62)),(2.2,(0,0,1.80)),(5.2,(0,0,1.81))]); c=c2.lerp(c,w); l=l2.lerp(l,w)
            for q_,x,z,v,k in bd: s=(g*v*.35); zz=(z+.74-s)%1.48-.74; q_.location=(x+.008*math.sin(zz*22+k*9),-.0495,zz); q_.hide_render=g>1.2+3.*k
            for q_,bt,x,r in dr:
                h=t-bt; z=-.5*9.2*h*h; q_.hide_render=not(0<h<.75)
                if q_.hide_render: continue
                P,Q=pose(bt); q_.location=P+Euler(Q).to_matrix()@Vector((x,-.02,-.755))+Vector((0,0,z)); q_.scale=(r,r,r*(1+min(2.2,h*4)))
        else: c=c+shake(u-HIT,.028)
        look(c+hand(u,.012),l+hand(u*1.1+3,.010),40,focus=foc,fstop=2.8); ANCH["phone"]=ph.location.copy()
    return tick
# ================================================ hookB
LAND=3.50
def sh_dive():
    a=SHOT["hook"][0]+1.62; e=SHOT["hook"][1]; reset(.35); cheap(); b=seabed(.065); clear(lambda x,y,r:(abs(x)<1.6+r and y<2.6+r) or (y<0 and abs(x)<2.4)); sf=undersurf(6.0); cable(); P=Pulse(3); ph=phone(HERE+"/scr_reel.png"); lp=point((0,0,0),10,(.5,.7,1.),.3)
    rock(.55,1.55,.80,(1.25,.8,.95),12.,.08,.4); rock(-1.55,-2.0,.42,(1.4,1.,.7),3.,-.02); rock(1.75,-1.2,.34,(1.3,1.,.7),7.,-.02); grass(-1.15,-1.9,9,1,.55); grass(1.35,-1.35,8,4,.6); grass(-1.3,.9,9,6,.8)
    bx,by=.12,.42; gz=bedh(bx,by)-.055; U=LAND-a; vt,v0,td=1.30,4.4,.26; B0=gz+vt*U+(v0-vt)*td*(1-math.exp(-U/td))
    def pose(t):
        u=t-a; g=u-U; f=pr(u,0,U); s=(1-f)**.8 if f<1 else 0.
        if g<0: B=Vector((bx+.22*math.sin(TAU*u/1.55+.5)*s,by-.25*s+.12*math.sin(TAU*u/1.9)*s,B0-vt*u-(v0-vt)*td*(1-math.exp(-u/td)))); R=Vector((-.10-.30*math.cos(TAU*u/1.7+.4)*s,.42*math.cos(TAU*u/1.55+.5)*s+.10,-.75*s*math.cos(u*2.2+.3)-.10))
        else:
            k=1-damp(g,1.15,4.2); B=Vector((bx,by,gz+.035*math.exp(-g*7)*math.sin(g*20))); R=Vector((lerp(-.10-.0,-.27,k),.10-.045*k,-.10+.05*k))
        return B+Euler(R).to_matrix()@Vector((0,0,.75)),R
    bub=Bubbles(150,2,lambda R:a-.30+.35*R.random() if R.random()<.45 else a+U*R.random()**1.5,lambda bt:pose(max(a,bt))[0]+Vector((0,.05,.9*max(0,a-bt))),(.008,.055),.27)
    si=Silt(burst(random.Random(4),24,(bx,by-.05,gz+.06),LAND-.01,1.15,.30,(.08,.40),(.7,1.5),.55,.16),4.6)
    def tick(t):
        bedtick(b,t); sf(t); u=t-a; p,R=pose(t); ph.location=p; ph.rotation_euler=R; lp.location=p+Vector((0,-.9,0)); bub.tick(t)
        for i in range(3): x=((t-4.72)*3.6+i*3.5+5.25)%10.5-5.25; P.put(i,cabpt(x),cabtan(x))
        c=ks(t,[(a,(.55,-4.3,2.95)),(a+.75,(.70,-4.2,2.1)),(LAND,(.50,-4.35,1.12)),(e+.25,(-.45,-2.75,.62))]); z=p.z
        q=ks(t,[(a,(0,.2,3.75)),(a+.75,(.05,.2,2.15)),(LAND,(.05,.3,.98)),(e+.25,(-.02,.2,.55))]); q.x+=.75*(p.x-.2)*(1-io(pr(t,a+.6,LAND))); look(c+hand(t,.018)+shake(t-LAND,.010),q+hand(t+4,.012),36,focus=p.lerp(Vector((0,0,.2)),io(pr(t,LAND+.2,e))),fstop=3.2); nearsnow(b); si.tick(t)
    return tick
# ================================================ repeater
def sh_repeater():
    reset(.35); cheap(); B=seabed(.065); clear(lambda x,y,r:(-12<x<4.5 and -5<y<1.3+r) or (x>0 and y<2)); j=jacket(); cable(mat=j); a,b=SHOT["repeater"]; P=Pulse(4); C0=cabpt(0)+Vector((0,0,.13)); T0=cabtan(0);
    rock(-7.6,-1.9,.34,(1.4,1,.7),5.,-.02); rock(-4.4,-1.75,.30,(1.3,1,.7),9.,-.02); rock(-3.2,1.7,.65,(1.5,1,.8),2.); rock(2.0,2.3,.8,(1.4,1,.8),8.); grass(-6.2,-1.7,8,1,.5); grass(-2.7,-1.6,9,2,.5); grass(1.5,1.3,10,3,.8); grass(3.3,-.9,9,5,.5)
    root=empty("rep"); root.location=C0; root.rotation_mode="QUATERNION"; root.rotation_quaternion=Vector((1,0,0)).rotation_difference(T0)
    mt=pbr("becu",(.60,.44,.25),.27,1.,.30,2.6,.05,30.,coat=.2,dirt=(.27,.22,.15)); dk=pbr("rub",(.018,.019,.022),.5,0,.3,8,.1,60); ss=pbr("ss",(.58,.60,.62),.24,1.,.18,5,.03); yl=pbr("ylw",(.80,.50,.04),.45,0,.2,5,.05,40,dirt=(.42,.28,.06)); led=emis("led",CY,2); core=emis("core",CY,2); ob=[]
    ob.append(cyl(.27,1.24,(0,0,0),"X",mt,96,bevel=.02))
    for i in range(-3,4):
        if abs(i)!=2: ob.append(cyl(.288,.035,(i*.135,0,0),"X",mt,96,bevel=.01))       # pressure ribs
    for s in(-1,1):
        X=lambda x:(s*x,0,0); con=lambda x,l,r0,r1,m:cyl(r0 if s>0 else r1,l,X(x),"X",m,64,r2=r1 if s>0 else r0)
        ob+=[cyl(.315,.10,X(.60),"X",ss,96,bevel=.014),cyl(.315,.07,X(.715),"X",ss,96,bevel=.014),cyl(.285,.03,X(.665),"X",dk,64),con(.84,.18,.285,.20,mt),cyl(.215,.06,X(.95),"X",ss,64,bevel=.012),con(1.21,.46,.185,.125,dk)]
        for q in range(7): ob.append(cyl(.196-.0085*q,.030,X(1.02+q*.058),"X",dk,48,bevel=.008))                                         # bend-limiter rings
        ob.append(cyl(.139,.09,X(1.50),"X",yl,48,bevel=.01)); ob.append(curve([(s*.27,.272*math.cos(i/72*TAU),.272*math.sin(i/72*TAU)) for i in range(72)],.0125,led,3,True))
        for q in range(14):
            an=q/14*TAU; c_,s_=math.cos(an),math.sin(an); ob.append(cyl(.022,.045,(s*.775,.270*c_,.270*s_),"X",ss,6,bevel=.004)); ob.append(cyl(.030,.010,(s*.754,.270*c_,.270*s_),"X",ss,16)); ob.append(cyl(.012,.012,(s*.60,.316*c_,.316*s_),"X",dk,12))
    ob.append(cyl(.03,.05,(0,-.1,.27),"Z",ss,24,bevel=.006)); kids(root,ob)
    tr=word("s6","repeater"); tb=word("s6","चमका")-.06; tw=word("s6","कमज़ोर"); pl=point(C0+Vector((.3,-.8,.55)),0,CY,.3); v=1.75; hl=halo("rh",CY,0,3.2); hb=nosh(sphere(1.15,C0,hl)); hb.scale=(1.6,1,1)
    X0=lambda t:-8.1+(t-a)*v     # hero pulse reaches the housing at about 32.4 s
    def tick(t):
        bedtick(B,t); g=t-tb; on=sm(pr(g,-.10,.12)); rest=math.exp(-max(0,g)*1.6); chg=sm(pr(t,tr-.3,tb-.1))
        for i in range(3):
            x=(X0(t)+1.2-i*3.9)
            if i==0 and x>0 or x<-15: x=X0(t)+1.2-(i+3)*3.9 if x>0 else x
            x-=1.2; dim=.06+.94*math.exp(-3.4*pr(x,-7.7,-2.2)); P.put(i,cabpt(x),cabtan(x),dim*(1-pr(x,-1.95,-1.55)) if -16<x<-1.5 else 0)
        x=1.15+2.5*max(0,g)+.8*max(0,g)**2; P.put(3,cabpt(x),cabtan(x),1.9*sm(pr(g,.0,.10)) if g>0 else 0)
        k=.5+1.6*chg*(.75+.25*math.sin(TAU*1.6*t))*(1-on)+on*(10*rest+6); setE(led,k*1.3); pl.data.energy=1.5+4*chg*(1-on)+on*(48*rest+14); setH(hl,on*(.13*rest+.04))
        c=ks(t,[(a,(-7.3,-2.7,.85)),(tw+.4,(-4.9,-2.8,.95)),(31.6,(-3.6,-3.2,1.15)),(tr-.2,(-2.7,-3.95,1.50)),(tb-.1,(-2.35,-3.85,1.45)),(b+.2,(-1.95,-5.6,1.65))])
        q=ks(t,[(a,(-7.7,0,.10)),(tw+.4,(-4.5,0,.18)),(31.6,(-2.0,0,.25)),(tr-.2,(-.22,0,.30)),(tb-.1,(-.05,0,.30)),(b+.2,(.38,0,.27))]); f=cabpt(max(-8,min(-1,X0(t)))).lerp(q,io(pr(t,31.3,tr-.5)))
        look(c+hand(t,.018),q+hand(t+5,.012),33,focus=f,fstop=3.5); nearsnow(B); ANCH["rep"]=C0+Vector((0,-.12,.30))
    return tick
# ================================================ anchor
def anchor_obj():
    m=pbr("rust",(.17,.105,.07),.58,.7,.6,3.,.55,14.,dirt=(.045,.05,.055)); e=empty("anc"); ob=[]
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,.98)); q=bpy.context.object; q.scale=(.17,.12,1.96); bpy.ops.object.transform_apply(location=False)
    for w in q.data.vertices:
        if w.co.z>0: w.co.x*=.68; w.co.y*=.78
    q.data.materials.append(m); mo=q.modifiers.new("b","BEVEL"); mo.width=.028; mo.segments=3; bpy.ops.object.shade_auto_smooth(angle=.6); ob.append(q)
    ob.append(cyl(.050,1.42,(0,0,1.70),"Y",m,24,bevel=.01)); ob+=[sphere(.088,(0,s*.72,1.70),m,24) for s in(-1,1)]+[cyl(.078,.07,(0,s*.10,1.70),"Y",m,24,bevel=.012) for s in(-1,1)]
    ob.append(curve([(.155*math.cos(i/40*TAU),0,2.05+.155*math.sin(i/40*TAU)) for i in range(40)],.034,m,6,True))
    arm=curve([(.86*math.sin(x),0,.86-.86*math.cos(x)) for x in [(-1.2+2.4*i/40) for i in range(41)]],.092,m,8); ob.append(arm)
    for i,p in enumerate(arm.data.splines[0].points): p.radius=1.25-.68*abs(i-20)/20
    bpy.ops.mesh.primitive_cone_add(vertices=24,radius1=.16,radius2=.05,depth=.22,location=(0,0,-.06),rotation=(math.pi,0,0)); q=bpy.context.object; q.data.materials.append(m); smooth(q); ob.append(q)
    for s in(-1,1):   # palms: flat shields on the inner side of each arm
        P=[(-.30,0),(-.27,.20),(-.13,.42),(0,.56),(.13,.42),(.27,.20),(.30,0),(.16,-.07),(-.16,-.07)]; n=len(P); th=.045; V=[(-th/2,y,z) for y,z in P]+[(th/2,y,z) for y,z in P]; F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        me=bpy.data.meshes.new("palm"); me.from_pydata(V,[],F); me.materials.append(m); me.update(); q=link("palm",me); mo=q.modifiers.new("b","BEVEL"); mo.width=.012; mo.segments=2; q.location=(s*.70,0,.34); q.rotation_euler=(0,s*.42,0); ob.append(q)
    kids(e,ob); lk=curve([((.050 if abs(math.sin(x))<.8 else .046)*math.cos(x),0,.098*math.sin(x)) for x in [i/24*TAU for i in range(24)]],.021,m,4,True); st=cyl(.013,.09,(0,0,0),"X",m,8); lk.hide_render=st.hide_render=True; ch=[(link("lk",lk.data),link("stud",st.data)) for _ in range(76)]; return e,ch
def frayed(sg,m_cu):
    """broken cable end pointing along +x (sg=1): copper tube, bent steel wires, glowing fibres"""
    e=empty("fray"); R=random.Random(5+sg); stl=pbr("wire",(.50,.52,.55),.35,1.,.2); gel=pbr("gel",(.75,.78,.80),.3,0,.1); fib=emis("fib",CY,0); ob=[cyl(CR*.55,.16,(.07,0,0),"X",m_cu,32,bevel=.008),cyl(CR*.26,.13,(.19,0,0),"X",gel,20)]
    for i in range(13):
        a=i/13*TAU+R.uniform(-.1,.1); L=R.uniform(.12,.34); k=R.uniform(.02,.17); c,s=math.cos(a),math.sin(a); ob.append(curve([(L*q/7-.03,(CR*.76+k*(q/7)**2)*c,(CR*.76+k*(q/7)**2)*s-.03*(q/7)**2) for q in range(8)],.013,stl,3))
    for i in range(6): a=i/6*TAU; k=R.uniform(.02,.07); ob.append(curve([(.24+.16*q/5,(.012+k*(q/5)**2)*math.cos(a),(.012+k*(q/5)**2)*math.sin(a)) for q in range(6)],.0055,fib,2))
    kids(e,ob); e.rotation_mode="QUATERNION"; return e,ob,fib
AH,AC,AS=38.42,39.10,39.52   # hits the bed, catches the cable, cable snaps
def sh_anchor():
    reset(.35); cheap(); B=seabed(.058); clear(lambda x,y,r:(-4.5<x<4.8 and y<5.2+r)); j=jacket(); a,b=SHOT["anchor"]; P=Pulse(3); e,ch=anchor_obj(); SC=1.55; n=80; d=Vector((.74,-.67,0)).normalized(); yaw=math.atan2(d.y,d.x); kh=.62*SC
    rock(-2.5,-3.35,.34,(1.5,1,.7),5.,-.03); rock(2.7,-2.9,.36,(1.4,1,.7),9.,-.03); rock(-5.0,4.6,.75,(1.4,1,.8),2.); rock(3.6,3.6,1.,(1.4,1,.8),8.); grass(-2.0,-3.0,9,1,.5); grass(2.2,-2.5,8,2,.5); grass(-4.3,1.7,10,3,.8); grass(3.1,1.9,10,5,.8)
    XL=[lerp(-16,0,(i/n)**.45) for i in range(n+1)]; XR=[lerp(0,16,(i/n)**2.2) for i in range(n+1)]; cl_=curve([cabpt(x) for x in XL],CR,j,8); cr=curve([cabpt(x) for x in XR],CR,j,8); XW=[lerp(-16,16,i/200) for i in range(201)]; XW=[16*(abs(x)/16)**1.7*(1 if x>0 else -1) for x in XW]; cw=curve([cabpt(x) for x in XW],CR,j,8); cu=pbr("cu",(.90,.42,.22),.28,1.,.15); fL,oL,mL=frayed(1,cu); fR,oR,mR=frayed(-1,cu)
    leak=point((0,0,0),0,CY,.08); red=point((0,0,0),0,(1.,.30,.10),.15); R=random.Random(9); HP=d*-3.35
    def hook(t):   # travel of the crook along d; 0 = touches the cable
        if t<AH: return -3.35
        if t<AC: x=pr(t,AH+.06,AC); return lerp(-3.35,0,x*x*(1.9-.9*x))
        if t<AS: return .92*(1-(1-pr(t,AC,AS))**2.1)
        return .92+1.75*(1-math.exp(-(t-AS)*1.9))+.05*(t-AS)
    def apos(t): p=d*(hook(t)-kh); return Vector((p.x,p.y,0))
    def ground(p): return bedh(p.x,p.y)
    # silt: impact burst, plough trail, snap burst
    pp=[]; c0=apos(AH); pp+=burst(R,30,(c0.x,c0.y,ground(c0)+.05),AH,2.6,1.1,(.25,.95),(1.8,3.6),.62,.25)
    for i in range(44):
        bt=lerp(AH+.12,AS+1.3,(i/43)**.9); p=apos(bt)+d*R.uniform(-.1,.6); v=(hook(bt+.02)-hook(bt-.02))/.04; sd=R.choice((-1,1)); pp.append(dict(b=bt,p=Vector((p.x,p.y,ground(p)+.08)),v=d*(.10*v)+Vector((-d.y,d.x,0))*sd*R.uniform(.1,.8)+Vector((0,0,R.uniform(.15,.75))),r0=.16,r1=R.uniform(.45,.95),life=R.uniform(1.7,3.4),a=.55*min(1,.35+v/3)))
    pp+=burst(R,20,(.35,-.45,.12),AS,2.0,.8,(.12,.6),(1.4,2.8),.5,.2); si=Silt(pp,7.)
    # debris: sand clods and jacket bits, ballistic with drag
    cm=pbr("clod",(.30,.27,.21),.95,0,.4,4,.6,20); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); cb=bpy.context.object
    for w in cb.data.vertices: w.co*=1+.5*noise.noise(w.co*1.7)
    cb.data.materials.append(cm); cb.hide_render=True; bits=curve([(-.5,0,0),(.5,0,.15)],.35,j,3); bits.hide_render=True; DB=[]
    for i in range(70):
        snap=i>=44; an=R.uniform(0,TAU); q=link("db",(bits if snap and i%2 else cb).data); DB.append((q,AS if snap else (AH if i<30 else lerp(AH+.2,AS,R.random())),snap,Vector((math.cos(an)*R.uniform(.4,2.4),math.sin(an)*R.uniform(.3,1.8),R.uniform(1.2,4.2 if not snap else 3.4))),R.uniform(.012,.05),R.random()))
    sk=emis("spk",(1.,.42,.10),9); se=sphere(1,mat=sk,seg=8); se.hide_render=True; SP=[(nosh(link("sp",se.data)),Vector((R.gauss(.2,1.2),R.gauss(-.3,.9),R.uniform(.3,2.4))),R.uniform(.35,.8)) for _ in range(40)]
    bub=Bubbles(60,8,lambda R:AH-.6+.65*R.random() if R.random()<.6 else AS+.25*R.random(),lambda bt:(apos(AH)+Vector((0,0,max(.3,6.5*(AH-bt)/.7)))) if bt<AH+.1 else Vector((.3,-.4,.5)),(.01,.05),.35)
    def cab(t):
        g=t-AS; pull=max(0,hook(t)) if g<0 else .92; tn=sm(pr(t,AC,AS)); w0=lambda x:math.exp(-(math.sqrt(x*x+.02)-.141)/1.55); lift=.30*tn
        if g<0: f=lambda x:cabpt(x)+(d*pull+Vector((0,0,lift)))*w0(x)+Vector((0,0,.012*tn*math.sin(TAU*7*t)*math.exp(-abs(x)/3))); return f,f
        br=1-math.exp(-g*7); rc=damp(g,1.35,2.3); wh=math.exp(-g*2.1)
        def F(s):
            def f(x):
                w=w0(x); k=math.exp(-abs(x)/1.5); lag=max(0,g-abs(x)*.10); return cabpt(x)+d*(.92*rc*w)+Vector((s*.70*br*math.exp(-abs(x)/2.4),(.34 if s<0 else -.22)*br*k,lift*w*max(0,rc)+(1.05 if s<0 else .85)*k*max(0,math.sin(TAU*.62*lag))*math.exp(-lag*2.2)*(lag<1.7)+.06*br*k))+Vector((0,.26*wh*k*math.sin(TAU*1.7*lag),.10*wh*k*math.sin(TAU*2.3*lag+1)))
            return f
        return F(-1),F(1)
    def tick(t):
        bedtick(B,t); p=apos(t); gz=ground(p); ff=pr(t,AH-.82,AH); z=7.6*(1-ff**1.25); tp=pr(t,AH+.05,AC-.02); th=lerp(.10*math.sin(t*3.1),1.0,io(tp))+.06*(damp(t-AC+.02,1.6,4)-1 if t>AC else 0)
        if t>AS: th+=.16*(1-damp(t-AS,.9,2.6))
        bn=.16*math.exp(-(t-AH)*7)*abs(math.sin((t-AH)*13)) if t>AH else 0; yw=yaw+.9*(1-io(pr(t,AH-.7,AC-.1)))
        e.location=(p.x,p.y,gz+z+bn+lerp(.05,.60,io(tp))); e.rotation_euler=(.05*math.sin(t*2.3)*(1-tp),th,yw); e.scale=[SC]*3; e.hide_render=False; M=Matrix.Translation(e.location)@Euler(e.rotation_euler).to_matrix().to_4x4()@Matrix.Scale(SC,4)
        # chain: integrate a direction that goes from hanging to dragged catenary
        q=M@Vector((0,0,2.20)); tau_=io(pr(t,AH-.02,AC)); slack=math.sin(math.pi*pr(t,AH,AH+.45)); ten=sm(pr(t,AC,AS))*(t<AS)+(t>=AS)*.35*math.exp(-(t-AS)*2); hx=Vector((d.x,d.y,0)); st=.158*SC
        for i,(lk,sd) in enumerate(ch):
            s=i/75; al=lerp(1.57,lerp(.42+.12*ten,1.02,s**.8),tau_)-.5*slack*(1-s)+.05*(1-ten)*math.sin(t*2.2-s*5); v=hx*math.cos(al)+Vector((0,0,math.sin(al))); rq=v.to_track_quat("Z","Y")@Quaternion((0,0,1),1.5708*(i%2)); q=q+v*st*.5
            for o in(lk,sd): o.location=q; o.rotation_mode="QUATERNION"; o.rotation_quaternion=rq; o.scale=[SC]*3
            q=q+v*st*.5
        L,Rr=cab(t); g=t-AS; cw.hide_render=g>=0; cl_.hide_render=cr.hide_render=g<0; setpts(cw,[L(x) for x in XW]) if g<0 else (setpts(cl_,[L(x) for x in XL]),setpts(cr,[Rr(x) for x in XR]))
        for f_,o_,F,s in((fL,oL,L,-1),(fR,oR,Rr,1)):
            f_.location=F(0); f_.rotation_quaternion=Vector((1,0,0)).rotation_difference((F(0)-F(s*.12)).normalized())
            for q_ in o_: q_.hide_render=g<0
        # pulses: run freely, then pile into the break and die
        v=3.5; G=0.
        for i in range(3):
            x=((t-AS-.10)*v+i*4.6+9.2)%13.8-9.2; tc=t-(x/v if x>0 else 0); on=1.
            if g>=0:
                if x<0: on=math.exp(-g*.75)*pr(-x,.0,.25)
                else: on=1. if x>v*(g-.10)+.2 and x>.3 else 0; G=max(G,math.exp(-max(0,x/v)*3.2)*math.exp(-(g-x/v)*.75)) if g>.1 else G
            on*=1-pr(abs(x),7.5,9); F=L if x<0 else Rr; tn=(F(x+(.05 if x<-.06 or x>=0 else 0))-F(x-(.05 if x>.06 or x<0 else 0))).normalized(); P.put(i,F(x),tn,on)
        setE(mL,.15+34*G*(g>0)); setE(mR,.02+6*math.exp(-max(0,g)*2)*(g>0)); leak.location=L(0)+Vector((.35,-.15,.1)); leak.data.energy=26*G*(g>0); red.location=(L(0)+Rr(0))/2+Vector((0,-.2,.2)); red.data.energy=80*math.exp(-g*5.5)*(g>0)
        for o,v_,lf in SP: o.hide_render=not 0<g<lf; o.location=Vector((.5,-.55,.45))+v_*((1-math.exp(-g*2.4))/2.4*2.)+Vector((0,0,-1.1*g*g)) if g>0 else (0,0,-9); o.scale=[.013*(1-g/lf)+.003 if 0<g<lf else .001]*3
        for o,bt,snap,v_,r,k in DB:
            h=t-bt; o.hide_render=not 0<h<3.2
            if o.hide_render: continue
            c=Vector((.5,-.5,.40)) if snap else apos(bt)+Vector((0,0,ground(apos(bt)))); dg=(1-math.exp(-h*1.9))/1.9; q_=c+v_*dg-Vector((0,0,1.25*(h-dg)*1.6)); gl=bedh(q_.x,q_.y)+r*.3; o.location=(q_.x,q_.y,max(gl,q_.z)); w=dg*7 if q_.z>gl else 3*k; o.rotation_euler=(w*(1+k),w*k*2,k*6); o.scale=[r*(1.4 if snap and k>.5 else 1)]*3
        bub.tick(t)
        c=ks(t,[(a,(-1.9,-5.3,.75)),(37.6,(-1.35,-5.9,.85)),(AH,(-.95,-6.7,1.10)),(AS,(.30,-7.3,1.30)),(AS+.9,(.25,-6.6,1.25)),(b+.3,(-.25,-4.5,1.0))]); q=ks(t,[(a,(-1.0,0,.45)),(37.6,(-1.2,0,.95)),(AH-.05,(-1.75,0,1.60)),(AC,(-.45,0,1.25)),(AS+.05,(.35,0,1.05)),(AS+.9,(.2,0,.80)),(b+.3,(.10,0,.40))])
        sh=shake(t-AH,.065,5.5)+shake(t-AS,.075,5); look(c+hand(t,.022)+sh,q+hand(t+3,.015)+sh*.6,34,roll=.012*math.sin(t*.8),focus=kf(t,[(a,(0,0,.3)),(AS,(0,0,.6)),(b,tuple(L(0)))]),fstop=4.); nearsnow(B); si.tick(t); ANCH["break"]=(L(0)+Rr(0))/2+Vector((0,0,.1))
    return tick
# ================================================ repair
def hullmat():
    k=N("hull"); p=k.n("BsdfPrincipled",Roughness=.48); tc=k.n("TexCoord"); sp=k.n("SeparateXYZ"); k.l(tc.outputs["Object"],sp.inputs[0]); n1=k.n("TexNoise",Scale=1.6,Detail=7.); mp=k.n("Mapping"); mp.inputs["Scale"].default_value=(.6,1,2.2); k.l(tc.outputs["Object"],mp.inputs[0]); k.l(mp.outputs[0],n1.inputs["Vector"])
    r=k.n("ValToRGB"); E=r.color_ramp.elements; E[0].position=.36; E[0].color=(.17,.030,.022,1); E[1].position=.62; E[1].color=(.46,.055,.035,1); k.l(n1.outputs[0],r.inputs[0])
    cb=k.n("CombineXYZ"); k.l(sp.outputs[0],cb.inputs[0]); k.l(sp.outputs[2],cb.inputs[1]); br=k.n("TexBrick",Scale=1.); br.inputs["Mortar Size"].default_value=.012; br.inputs["Brick Width"].default_value=1.05; br.inputs["Row Height"].default_value=.36; br.inputs["Color1"].default_value=(1,1,1,1); br.inputs["Color2"].default_value=(.86,.86,.86,1); br.inputs["Mortar"].default_value=(.35,.35,.35,1); k.l(cb.outputs[0],br.inputs["Vector"])
    m1=k.n("Mix"); m1.data_type="RGBA"; m1.blend_type="MULTIPLY"; m1.inputs[0].default_value=.8; k.l(r.outputs[0],m1.inputs[6]); k.l(br.outputs[0],m1.inputs[7]); wl=k.n("MapRange"); wl.inputs[1].default_value=-.16; wl.inputs[2].default_value=-.13; k.l(sp.outputs[2],wl.inputs[0]); m2=k.n("Mix"); m2.data_type="RGBA"; m2.inputs[7].default_value=(.75,.76,.74,1); k.l(wl.outputs[0],m2.inputs[0]); k.l(m1.outputs[2],m2.inputs[6]); k.l(m2.outputs[2],p.inputs["Base Color"])
    bp=k.n("Bump",Strength=.35,Distance=.02); k.l(br.outputs[0],bp.inputs["Height"]); k.l(bp.outputs[0],p.inputs["Normal"]); return k.end(p.outputs[0])
def ship():
    """cable ship, x = forward, z=0 waterline; returns root, propeller"""
    root=empty("ship"); L=8.6; hb=1.12; dr=1.02; NS,NR=60,30; V=[];F=[]
    def sect(s):
        b=hb*(min(1,.62+.38*sm(pr(s,0,.22))) if s<.6 else max(.012,1-pr(s,.60,1.)**2.0)); d_=dr*(lerp(.22,1,sm(pr(s,.0,.27)))) if s<.9 else dr*(1-.10*pr(s,.9,1)); n=lerp(2.3,5.,sm(pr(s,.05,.35)))*(1 if s<.6 else lerp(1,.36,sm(pr(s,.6,.96)))); return b,d_,n
    for i in range(NS):
        s=1-(1-i/(NS-1))**1.0; b,d_,n=sect(s); x=lerp(-L/2,L/2,s)
        for q in range(NR+1):
            an=math.pi*q/NR; c,si=math.cos(an),math.sin(an); y=b*math.copysign(abs(c)**(2/n),c); z=-d_*abs(si)**(2/n)
            if q in(0,NR): z=.5; y*=1+.10*(s>.75)*pr(s,.75,1)
            V.append((x-.32*pr(s,.93,1)*(-z/dr if z<0 else -1.2),y,z))
    for i in range(NS-1):
        for q in range(NR): A=i*(NR+1)+q; F.append((A,A+1,A+NR+2,A+NR+1))
    F.append(tuple(range(NR,-1,-1))); me=bpy.data.meshes.new("hull"); me.from_pydata(V,[],F); me.update(); h=link("hull",me); smooth(h); me.set_sharp_from_angle(angle=.7); hm=hullmat(); me.materials.append(hm); ob=[h]
    bx=lambda s:lerp(-L/2,L/2,s)
    q=sphere(1,(bx(.965),0,-.80),hm,32); q.scale=(.52,.15,.19); ob.append(q)                                                                 # bulb
    k=curve([(bx(.10+.82*i/30),0,-sect(.10+.82*i/30)[1]-.015) for i in range(31)],.040,hm,3); ob.append(k)                                       # keel
    sk=bpy.data.meshes.new("skeg"); sk.from_pydata([(bx(.045),y,z) for y in(-.03,.03) for z in(-.35,-.62)]+[(bx(.27),y,z) for y in(-.06,.06) for z in(-.80,-1.03)],[],[(0,1,5,4),(2,6,7,3),(1,3,7,5),(0,2,3,1)]); sk.materials.append(hm); ob.append(link("skeg",sk))
    dkm=pbr("tun",(.012,.012,.014),.8,0,.2); an=pbr("zinc",(.62,.64,.66),.5,.6,.2); brz=pbr("brz",(.80,.52,.20),.24,1.,.2)
    for s in(-1,1):
        bk=[]
        for i in range(25): s_=.30+.36*i/24; b,d_,n=sect(s_); c=math.cos(.80); bk.append((bx(s_),s*b*c**(2/n)*1.02,-d_*math.sin(.80)**(2/n)*1.03))
        q=curve(bk,.05,hm,2); ob.append(q)                                                                                                           # bilge keel
        for i in range(6): s_=.27+.075*i; b,d_,n=sect(s_); q=cyl(.035,.17,(bx(s_),s*b*1.005,-.48),"X",an,12,bevel=.01); ob.append(q)                    # anodes
        for s_ in(.845,.795): b,d_,n=sect(s_); yy=b*(1-(.60/d_)**n)**(1/n) if .60<d_ else .1; ob.append(cyl(.125,.05,(bx(s_),s*yy,-.60),"Y",dkm,32)); ob.append(curve([(bx(s_)+.14*math.cos(i/36*TAU),s*(yy+.035-.05*math.cos(i/36*TAU)*.6),-.60+.14*math.sin(i/36*TAU)) for i in range(36)],.017,an,3,True))   # bow thrusters
    pr_=empty("prop"); hub=cyl(.055,.22,(0,0,0),"X",brz,24,r2=.075,bevel=.01); hub.parent=pr_
    for i in range(4):
        n=9; V=[];F=[]; a0=i*TAU/4
        for u in range(n):
            r=lerp(.05,.33,u/(n-1)); w=.17*math.sin(math.pi*(.18+.80*u/(n-1)))**.7; tw=math.atan2(.16,r)
            for v in(-1,1): t_=v*w*.5; aa=a0+.35*(u/(n-1))**1.5+t_*math.cos(tw)/max(r,.09); V.append((t_*math.sin(tw)*1.2,r*math.cos(aa),r*math.sin(aa)))
        F=[(2*u,2*u+1,2*u+3,2*u+2) for u in range(n-1)]; me=bpy.data.meshes.new("bl"); me.from_pydata(V,[],F); me.materials.append(brz); bl=smooth(link("bl",me)); mo=bl.modifiers.new("s","SOLIDIFY"); mo.thickness=.016; mo.offset=0; mo=bl.modifiers.new("u","SUBSURF"); mo.levels=mo.render_levels=1; bl.parent=pr_
    pr_.parent=root; pr_.location=(bx(.022),0,-.66); ob.append(cyl(.045,.40,(bx(.058),0,-.66),"X",brz,20))
    V=[(x,y,z) for z,x0,x1 in((-.18,-.02,-.36),(-1.02,-.06,-.32)) for x,y in((x0,.0),(lerp(x0,x1,.3),.045),(x1,0),(lerp(x0,x1,.3),-.045))]; me=bpy.data.meshes.new("rud"); me.from_pydata([(bx(0)-.08+x,y,z) for x,y,z in V],[],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(7,6,5,4)]); me.materials.append(hm); ob.append(link("rud",me)); kids(root,ob); return root,pr_
def sh_repair():
    reset(.45); cheap(); B=seabed(.042,3.0); clear(lambda x,y,r:(-3.4<x<3.4 and y<1.3+r) or y<-2.5); j=jacket(); a,b=SHOT["repair"]; H=6.3; n=80; sf=undersurf(H); L_.S.cycles.transparent_max_bounces=32
    rock(-2.3,-3.6,.40,(1.4,1,.7),5.,-.03); rock(2.9,-2.3,.45,(1.4,1,.7),9.,-.03); rock(-3.3,2.6,.7,(1.4,1,.8),2.); grass(-1.9,-3.2,9,1,.6); grass(2.3,-2.0,9,2,.6); grass(2.6,2.2,10,3,.8)
    sh,prp=ship(); sh.scale=[.84]*3; yaw=.60; hd=Vector((math.cos(yaw),math.sin(yaw),0)); kl=area((-2.5,-5.5,1.2),(0,2.5,H),4.,420,(.55,.85,1.)); kl.visible_glossy=False; area((3.5,-1.5,2.5),(0.5,2.5,H),2.5,150,(1.,.80,.62)).visible_glossy=False
    rope=pbr("rope",(.85,.55,.07),.55,0,.2,20,.4,60); clamp=pbr("clmp",(.62,.64,.66),.28,1.,.2); r1=curve([(0,0,0)]*14,.024,rope,4); r2=curve([(0,0,0)]*14,.024,rope,4); hk=[]
    for s in(-1,1):
        e=empty("hk"); ob=[cyl(.165,.16,(0,0,0),"X",clamp,40,bevel=.02),cyl(.028,.18,(0,0,.22),"Z",clamp,16),curve([(.05*math.cos(i/24*TAU),0,.34+.06*math.sin(i/24*TAU)) for i in range(24)],.016,clamp,4,True)]; kids(e,ob); e.rotation_mode="QUATERNION"; hk.append((e,ob))
    XL=[lerp(-16,0,(i/n)**.55) for i in range(n+1)]; XR=[lerp(0.,16,(i/n)**1.8) for i in range(n+1)]; cl_=curve([cabpt(x) for x in XL],CR,j,8); cr=curve([cabpt(x) for x in XR],CR,j,8); cu=pbr("cu",(.90,.42,.22),.28,1.,.15); fr=[frayed(1,cu),frayed(-1,cu)]
    jm=pbr("jt",(.88,.55,.06),.34,.2,.2,5,.05,coat=.4); jr=empty("jt"); jr.rotation_mode="QUATERNION"; hal=[]
    for s in(-1,1): jo=[cyl(.19,.30,(s*.155,0,0),"X",jm,48,bevel=.03),cyl(.205,.05,(s*.10,0,0),"X",clamp,48,bevel=.01),cyl(.205,.05,(s*.24,0,0),"X",clamp,48,bevel=.01),cyl(.19 if s>0 else .128,.17,(s*.385,0,0),"X",jm,48,r2=.128 if s>0 else .19)]; h=empty("half"); kids(h,jo); h.parent=jr; hal.append((h,jo,s))
    seam=emis("seam",(1.,.50,.16),0); sr=curve([(0,.192*math.cos(i/48*TAU),.192*math.sin(i/48*TAU)) for i in range(48)],.016,seam,3,True); sr.parent=jr
    wh=halo("wh",(.28,.66,1.),0,5.); wb=nosh(sphere(.70,mat=wh)); wl=emis("weld",(.8,.93,1.),0); w=nosh(sphere(.035,mat=wl,seg=16)); wp=point((0,0,0),0,(.65,.88,1.),.12); P=Pulse(5,16); R=random.Random(3); sk=emis("spk",(1.,.60,.22),12); se=sphere(1,mat=sk,seg=8); se.hide_render=True; SP=[(nosh(link("sp",se.data)),R.random()*.75,Vector((R.gauss(0,.9),R.gauss(-.5,.6),R.uniform(-.2,1.3))),R.uniform(.25,.5)) for _ in range(46)]
    tu=word("s8","टूटे")+.12; te=word("s8","खींचता")+.25; tj=word("s8","जोड़ता"); ti=word("s8","internet"); TOP=3.05; TW=tj+.02; TC=TW-.12; LT=ti-.02; dn0,dn1=LT-.55,LT+1.0
    si=Silt([q for s in(-1,1) for q in burst(random.Random(5+s),14,(s*.6,0,.12),tu+.08,.9,.6,(.12,.55),(1.4,2.8),.42,.3)]+burst(random.Random(9),22,(0,0,.12),dn1-.12,1.5,.45,(.15,.6),(1.2,2.5),.45,.4),9.)
    bub=Bubbles(46,5,lambda R:TW+.9*R.random(),lambda bt:Vector((0,0,TOP+.2)),(.008,.03),.12)
    def tick(t):
        bedtick(B,t); sf(t); ar=1-math.exp(-2.6*max(0,t-a+.45)); s0=lerp(-8.5,0,ar); C=Vector((.42,2.45,0)); sh.location=C+hd*s0+Vector((0,0,H+.03*math.sin(t*1.7))); sh.rotation_euler=(.022*math.sin(t*1.2),.012*math.sin(t*1.0+1)-.02*(1-ar),yaw+.12*(1-ar)); u=t-a; prp.rotation_euler=(8.5*(1-math.exp(-1.1*u))+1.2*u,0,0)
        up=io(pr(t,tu,te)); dn=io(pr(t,dn0,dn1)); z=up*(1-dn); mt=io(pr(t,te-.25,TC)); gap=lerp(.62,.0,mt); sw=.06*math.sin(t*2.1)*up*(1-dn)
        def mk(s):
            def f(x): k=math.exp(-abs(x)/2.); q=math.exp(-(x/1.9)**2); return cabpt(x)+Vector((s*gap*k+sw*q*.6,sw*q,TOP*z*q*(1-.10*(1-mt)*math.exp(-abs(x)*3))+.05*(1-mt)*k*(1-up)))
            return f
        Lf,Rf=mk(-1),mk(1); setpts(cl_,[Lf(x) for x in XL]); setpts(cr,[Rf(x) for x in XR]); J=(Lf(0)+Rf(0))/2; low=io(pr(t,a+.35,tu-.12)); rel=pr(t,dn1-.45,dn1)
        for r_,s,F,(e,ob) in((r1,-1,Lf,hk[0]),(r2,1,Rf,hk[1])):
            x=s*.62; e0=F(x); tn=(F(x+.06)-F(x-.06)).normalized(); top=C+hd*(s0+s*.55)+Vector((-.25,-1.28,H+.25)); p=(top.lerp(e0+Vector((0,0,.9)),low) if t<tu-.12 else (e0+Vector((0,0,.9*(1-io(pr(t,tu-.12,tu)))))));
            if rel>0: p=e0.lerp(top,io(rel)*.35)
            att=t>=tu and rel<=0; e.location=p; e.rotation_quaternion=Vector((1,0,0)).rotation_difference(tn) if att else Quaternion((1,0,0,0)); ey=p+e.rotation_quaternion@Vector((0,0,.39)); ln=top-ey; sg=.10*(1-up)+.03
            setpts(r_,[ey+ln*(i/13)+Vector((s*sg*math.sin(math.pi*i/13)+.02*math.sin(t*3+i*.6)*math.sin(math.pi*i/13),0,0)) for i in range(14)]); hid=low<=.01
            r_.hide_render=hid
            for q in ob: q.hide_render=hid
        for (e,ob,fm),F,s in zip(fr,(Lf,Rf),(-1,1)):
            e.location=F(0); e.rotation_quaternion=Vector((1,0,0)).rotation_difference((F(0)-F(s*.12)).normalized()); hd_=gap<.12
            for q in ob: q.hide_render=hd_
            setE(fm,.6+1.2*up*(s<0))
        # joint: two half shells slide in and clamp, the seam is welded round, then cools
        jr.location=J; jr.rotation_quaternion=Vector((1,0,0)).rotation_difference((Rf(.1)-Lf(-.1)).normalized()); cp=io(pr(t,TC-.32,TC))
        for h,jo,s in hal:
            h.location=(s*(1-cp)*.42,0,0)
            for q in jo: q.hide_render=cp<=0; 
            h.scale=[max(.001,min(1,cp*2.5))]*3
        g=t-TW; W=sm(pr(g,0,.06))*(1-sm(pr(g,.72,.92))); fl=W*(.80+.20*math.sin(TAU*6.1*t)*math.sin(TAU*2.3*t+1)); an=g/.85*TAU*.9-2.6; wpnt=J+Vector((0,.20*math.sin(an)-.0,.20*math.cos(an))); wpnt.y=min(wpnt.y,-.05)-.03; sr.hide_render=g<0; setE(seam,(22*sm(pr(g,0,.4))*math.exp(-max(0,g-.8)*2.4) if g>0 else 0))
        w.location=wb.location=wpnt; w.hide_render=wb.hide_render=W<=.01; setE(wl,70*fl); setH(wh,.32*fl); wp.location=wpnt+Vector((0,-.35,.1)); wp.data.energy=75*fl
        for o,b0,v,lf in SP:
            h=g-b0; o.hide_render=not 0<h<lf
            if not o.hide_render: o.location=wpnt+v*(1-math.exp(-h*3))/3*1.6+Vector((0,0,-1.3*h*h)); o.scale=[.012*(1-h/lf)+.003]*3
        bub.tick(t); vP=6.2
        for i in range(5):
            if i<2:   # light waiting on the live side, before the repair: arrives and fades at the broken end
                x=((t*2.6+i*4.5)%9)-9.3; on=.45*(1-pr(x,-3.6,-1.4))*(1-pr(t,LT-1.2,LT-.8)); F=Lf
            else: x=-7.+vP*(t-LT+.62)-(i-2)*4.2; on=1.5*(t>LT-.62)*pr(x,-9,-7)*(1-pr(x,8,10)); F=Lf if x<0 else Rf
            ds=.05; A=Lf if x-ds<0 else Rf; Z=Lf if x+ds<0 else Rf; P.put(i,F(x),(Z(x+ds)-A(x-ds)).normalized(),on*(1-.85*math.exp(-(x/.5)**4)))
        c=ks(t,[(a,(-2.4,-9.6,1.25)),(tu,(-1.7,-9.2,1.75)),(TC-.1,(-.75,-7.4,2.35)),(TW+.75,(-.2,-6.5,2.55)),(b+.3,(1.0,-7.8,1.45))]); q=ks(t,[(a,(-.2,0,4.0)),(tu,(0,0,3.45)),(TC-.1,(0,0,3.35)),(TW+.75,(0,0,3.25)),(b+.3,(.1,0,1.55))])
        look(c+hand(t,.028),q+hand(t+2,.02),33,focus=J if t>te-.4 else (0,0,2.),fstop=5.6); nearsnow(B); si.tick(t); ANCH["joint"]=J+Vector((0,0,.2))
    return tick
