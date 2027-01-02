# demo.py watch|ship OUTDIR FRAMES(a-b or list) SCALE SAMPLES [stepFps]
import bpy,sys,math,os,time
from mathutils import Vector,Euler
what,out,fr,sc,smp=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
K='/tmp/claude-0/s/922586850155/scratchpad/vs/kits/'
FPS=30;DUR=5.6
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.fps=FPS
def ease(a,b,t):
    x=min(1,max(0,(t-a)/(b-a)));return x*x*x*(x*(x*6-15)+10)
def mix(a,b,x):return Vector(a).lerp(Vector(b),x)
W=bpy.data.worlds.new('w');S.world=W;W.use_nodes=True;nt=W.node_tree;bg=nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground')
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(cam);S.camera=cam
def look(p,tgt,lens):
    cam.location=p;cam.rotation_euler=(Vector(tgt)-Vector(p)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
def area(p,t,size,e,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=size;l.color=col
    if sy:l.shape='RECTANGLE';l.size_y=sy
    o=bpy.data.objects.new('a',l);o.location=p;o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o);return o
cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24
if what=='watch':
    bpy.ops.import_scene.gltf(filepath=K+'mechanical-animation-builder/examples/inside-the-watch/source/v2/movement_v2.glb')
    parts={o.name:o for o in bpy.data.objects if o.type=='MESH'}
    for n in ('Strap and lugs',):pass
    root=bpy.data.objects.new('root',None);S.collection.objects.link(root);root.scale=(100,)*3
    hold={}
    for n,o in parts.items():
        h=bpy.data.objects.new('h_'+n,None);S.collection.objects.link(h);h.parent=root;o.parent=h;hold[n]=h
    off={'Crystal':.0335,'Bezel':.028,'Seconds':.0235,'Minute':.0215,'Hour':.0195,'Spindle':.0165,'Dial':.0165,'Chapter ring':.0125,
     'Left bridge':.0095,'Right bridge':.0095,'Balance cock':.0095,'Barrel':.0065,'Third wheel':.0055,'Fourth wheel':.005,'Escape wheel':.0045,'Pallet fork':.0035,'Balance':.0065,'Hairspring':.0075,'Stud':.0075,'Mainplate':.0015}
    side={'Left bridge':-.0045,'Right bridge':.0045,'Crown':.006,'Barrel':.002,'Fourth wheel':-.002}
    for i in range(1,8):off[f'Screw 0{i}']=.0128+.0006*(i%3)
    order=sorted(off.items(),key=lambda k:-k[1])
    delay={n:i/len(order)*.55 for i,(n,_) in enumerate(order)}
    nt.links.clear();bg.inputs[0].default_value=(.02,.024,.032,1);bg.inputs[1].default_value=.5
    if not nt.nodes.get('World Output'):
        wo=nt.nodes.new('ShaderNodeOutputWorld')
    wo=[n for n in nt.nodes if n.type=='OUTPUT_WORLD'][0];nt.links.new(bg.outputs[0],wo.inputs[0])
    area((-7,-1,6),(0,0,1.5),3,1100,(1,.95,.88),6);area((6,-2,2),(0,0,1.5),2,700,(.75,.86,1),7);area((3,-3,9),(0,0,1),3,260);area((0,7,3),(0,0,1.5),5,700,(.6,.75,1))
    def pose(t):
        # stand the watch on its back: dial axis (-Y) becomes up
        x=ease(0,1,0)
        openx=lambda n:ease(.1+delay[n],1.15+delay[n],t)-ease(2.0+.55-delay[n],2.75+.55-delay[n],t)
        g=ease(0,1.4,t)-ease(2.2,3.25,t)
        root.rotation_euler=Euler((math.radians(mix((-24,0,0),(-90+17,0,0),g).x),0,math.radians(-26+t*16)),'XYZ')
        for n,h in hold.items():
            e=openx(n) if n in off else g
            h.location=(side.get(n,0)*e,-off.get(n,0)*e*.92,0)
        c=mix((0,-10.5,.9),(0,-12.5,3.9),g);look(c,mix((0,0,.1),(0,0,1.6),g),mix((54,0,0),(44,0,0),g).x)
        root.location=(0,0,-.35*g)
        S.frame_set(int(t*FPS)%120+1)
else:
    bpy.ops.import_scene.gltf(filepath=K+'cutaway-animation-builder/examples/whats-inside-a-cruise-ship/source/scene/Voyage.glb')
    ob={o.name:o for o in bpy.data.objects if o.type=='MESH'}
    sky=nt.nodes.new('ShaderNodeTexGradient');wo=nt.nodes.get('World Output') or nt.nodes.new('ShaderNodeOutputWorld');nt.links.new(bg.outputs[0],wo.inputs[0])
    ge=nt.nodes.new('ShaderNodeNewGeometry');sx=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');nt.links.new(ge.outputs['Incoming'],sx.inputs[0])
    mm=nt.nodes.new('ShaderNodeMath');mm.operation='ABSOLUTE';nt.links.new(sx.outputs[2],mm.inputs[0]);nt.links.new(mm.outputs[0],cr.inputs[0]);nt.links.new(cr.outputs[0],bg.inputs[0])
    cr.color_ramp.elements[0].color=(.95,.74,.52,1);cr.color_ramp.elements[1].position=.45;cr.color_ramp.elements[1].color=(.05,.2,.52,1);e=cr.color_ramp.elements.new(.12);e.color=(.42,.62,.82,1);bg.inputs[1].default_value=.8
    l=bpy.data.lights.new('sun','SUN');l.energy=3.6;l.angle=.03;l.color=(1,.93,.82);so=bpy.data.objects.new('sun',l);so.rotation_euler=(math.radians(55),0,math.radians(-28));S.collection.objects.link(so)
    bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,0,2));sea=bpy.context.object
    m=bpy.data.materials.new('sea');m.use_nodes=True;n=m.node_tree;b=[q for q in n.nodes if q.type=='BSDF_PRINCIPLED'][0];b.inputs['Base Color'].default_value=(.005,.16,.22,1);b.inputs['Roughness'].default_value=.12
    nz=n.nodes.new('ShaderNodeTexNoise');nz.noise_dimensions='4D';nz.inputs['Scale'].default_value=.09;nz.inputs['Detail'].default_value=7;tc=n.nodes.new('ShaderNodeTexCoord');bp=n.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=3
    n.links.new(tc.outputs['Object'],nz.inputs['Vector']);n.links.new(nz.outputs[0],bp.inputs['Height']);n.links.new(bp.outputs[0],b.inputs['Normal']);sea.data.materials.append(m)
    for x in range(-75,80,10):
        for z in (12,21,28,36):
            q=bpy.data.lights.new('p','POINT');q.energy=700;q.color=(1,.82,.6);q.shadow_soft_size=1.5;po=bpy.data.objects.new('p',q);po.location=(x,-7,z);S.collection.objects.link(po)
    def pose(t):
        ob['Sliding shell'].location.x=-172*ease(.25,1.35,t)
        k=ease(-.3,1.5,t);d=ease(1.1,3.1,t)
        p=mix((150,-165,80),(36,-108,40),k);p=p.lerp(Vector((-2,-64,30)),d)
        g=mix((28,0,18),(0,0,25),k).lerp(Vector((-10,0,25)),d)
        look(p,g,mix((27,0,0),(30,0,0),k).x);nz.inputs['W'].default_value=t*.35
        S.frame_set(1)
S.render.resolution_x=1080;S.render.resolution_y=1920;S.render.resolution_percentage=sc
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=smp;S.cycles.use_denoising=True;S.cycles.max_bounces=6;S.cycles.transparent_max_bounces=12;S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=False;S.cycles.use_adaptive_sampling=True;S.cycles.adaptive_threshold=.04
S.render.use_persistent_data=True;S.view_settings.exposure=.45 if what=='watch' else .5
S.view_settings.view_transform='AgX'
try:S.view_settings.look='AgX - Punchy'
except Exception as e:print(e)
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
os.makedirs(out,exist_ok=True)
fs=range(*(lambda a,b:(a,b+1))(*map(int,fr.split('-')))) if '-' in fr else map(int,fr.split(','))
for f in fs:
    p=f'{out}/{f:04d}.jpg'
    if os.path.exists(p):continue
    t0=time.time();pose(f/FPS);S.render.filepath=p;bpy.ops.render.render(write_still=True);print('FRAME',f,round(time.time()-t0,1),flush=True)
