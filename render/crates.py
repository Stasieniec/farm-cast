import bpy,sys,math,random,json,numpy as np,time
from mathutils import Vector,Matrix,noise
A=sys.argv[sys.argv.index('--')+1:]; G=float(A[0]); OUT=A[1]; W=int(A[2]); SPP=int(A[3]); ROT=0
# G: 0 bare casing, 1 mycelium through, 1..2 pins, 2..3 growth to harvest
T0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; rng=random.Random(7); nr=np.random.default_rng(7)
H=1.2; ZT=0; ZC=-.20; ZB=-.78
def link(o,p=None):
    S.collection.objects.link(o)
    if p:o.parent=p
    return o
root=link(bpy.data.objects.new('root',None))
def mat(name,build):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=next(x for x in n if x.type=='BSDF_PRINCIPLED');build(n,l,b);return m
def ramp(n,stops):
    r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements
    while len(e)<len(stops):e.new(.5)
    for x,(p,c) in zip(e,stops):x.position=p;x.color=(*c,1)
    return r
def tex(n,l,scale,detail=8,rough=.6,co='Object'):
    t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=detail;t.inputs['Roughness'].default_value=rough
    c=n.new('ShaderNodeTexCoord');l.new(c.outputs[co],t.inputs['Vector']);return t
def bump(n,l,b,src,s,d=.02):
    u=n.new('ShaderNodeBump');u.inputs['Strength'].default_value=s;u.inputs['Distance'].default_value=d;l.new(src,u.inputs['Height']);l.new(u.outputs[0],b.inputs['Normal'])
def soil(stops,scale):
    def f(n,l,b):
        t=tex(n,l,scale,10,.72);r=ramp(n,stops);l.new(t.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.95;bump(n,l,b,t.outputs[0],.8,.03)
    return f
M_crumb=mat('crumbm',soil([(.25,(.010,.007,.005)),(.5,(.040,.025,.016)),(.68,(.085,.054,.034)),(.85,(.17,.115,.07))],9))
M_case=mat('case',soil([(.3,(.012,.008,.006)),(.6,(.045,.028,.018)),(.8,(.09,.058,.036))],26))
M_comp=mat('comp',soil([(.3,(.03,.015,.007)),(.55,(.10,.052,.022)),(.8,(.22,.125,.055))],18))
M_straw=mat('straw',soil([(.3,(.07,.036,.014)),(.7,(.23,.135,.055))],5))
def myf(n,l,b):b.inputs['Base Color'].default_value=(.66,.65,.60,1);b.inputs['Roughness'].default_value=.8;b.inputs['Subsurface Weight'].default_value=.2
M_myc=mat('myc',myf)
def mushf(n,l,b):
    t=tex(n,l,16,9,.68);r=ramp(n,[(.28,(.68,.61,.51)),(.48,(.85,.815,.75)),(.72,(.90,.875,.825))]);l.new(t.outputs[0],r.inputs[0])
    b.inputs['Roughness'].default_value=.52;b.inputs['Subsurface Weight'].default_value=.18;b.inputs['Subsurface Radius'].default_value=(.05,.035,.02);b.inputs['Subsurface Scale'].default_value=.6
    a=n.new('ShaderNodeAttribute');a.attribute_name='dirt';mx=n.new('ShaderNodeMix');mx.data_type='RGBA'
    l.new(a.outputs['Fac'],mx.inputs[0]);l.new(r.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.20,.12,.07,1);oi=n.new('ShaderNodeObjectInfo');rr=ramp(n,[(0,(.95,.91,.85)),(.4,(1,.99,.97)),(1,(1,1,1))]);l.new(oi.outputs['Random'],rr.inputs[0])
    m2=n.new('ShaderNodeMix');m2.data_type='RGBA';m2.blend_type='MULTIPLY';m2.inputs[0].default_value=1;l.new(mx.outputs[2],m2.inputs[6]);l.new(rr.outputs[0],m2.inputs[7]);l.new(m2.outputs[2],b.inputs['Base Color'])
    bump(n,l,b,t.outputs[0],.35,.02)
M_mush=mat('mush',mushf)
def mesh(name,v,f,m,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in f]);me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.update();return link(bpy.data.objects.new(name,me),root)
def nz(x,y,z,s,o=4):return noise.fractal(Vector((x*s,y*s,z*s)),1.0,2.0,o)
def top(x,y):return .035*nz(x,y,3,1.6)+.028*nz(x,y,9,7,5)
def edge(x,y,z):return .035*nz(x,y,z,2.2)+.018*nz(x,y,z,11)

# Three crates fill with champignons sorted by size. A: <last sim frame> <first..> see main
from mathutils import Euler
G=9
def nz2():pass
spots=[]
def shroom(i,x,y,R,ph):
    rg2=random.Random(900+i)
    g=(G-1.0-.35*ph)/1.65
    if g<=0:return None
    g=min(1,g);r=R*min(1,g*9)*(.12+.88*g**1.5);young=1-min(1,g*1.7)
    prof=[];N=16;hc=rg2.uniform(.66,.90);cu=rg2.uniform(104,122)
    for k in range(N+1):
        a=math.radians(cu*k/N);z=math.cos(a)*(hc if a<math.pi/2 else .62);prof.append((math.sin(a)*(1-.06*young),z,0))
    sr=.40+.30*young;sh=(1.15+.5*young)
    prof+=[(.80,-.30,0),(sr+.12,-.27,0),(sr,-.30,0),(sr*.97,-.55,0),(sr*1.02,-.3-sh*.6,.15),(sr*1.12,-.3-sh,.9)]
    n=40;V=[];F=[];D=[];sx,sy=rg2.uniform(.91,1.08),rg2.uniform(.91,1.08);off=rg2.random()*50
    for (px,pz,d) in prof:
        for j in range(n):
            t=2*math.pi*j/n;w=1+.075*noise.noise(Vector((math.cos(t)*1.1,math.sin(t)*1.1,pz*.8+off)));V.append((px*r*w*math.cos(t)*sx,px*r*w*math.sin(t)*sy,pz*r));D.append(d)
    for a in range(len(prof)-1):
        for j in range(n):F.append((a*n+j,(a+1)*n+j,(a+1)*n+(j+1)%n,a*n+(j+1)%n))
    F.append(tuple((len(prof)-1)*n+j for j in range(n)))
    o=mesh(f'sh{i}',V,F,M_mush);at=o.data.attributes.new('dirt','FLOAT','POINT');at.data.foreach_set('value',D)
    dx=dy=0
    for a,b,q,_ in spots:
        d=math.hypot(x-a,y-b)
        if 0<d<(R+q)*1.15:dx+=(x-a)/d;dy+=(y-b)/d
    tl=min(.32,.13*math.hypot(dx,dy))*g;ax=Vector((-dy,dx,0)) if tl else Vector((1,0,0))
    lift=r*(.3+sh)*.86;o.matrix_local=Matrix.Translation((x,y,top(x,y)))@Matrix.Rotation(tl+rg2.gauss(0,.05),4,ax.normalized())@Matrix.Translation((0,0,lift));return o,r

rg2=random.Random(5)
M_cr=mat('crate',lambda n,l,b:(setattr(b.inputs['Base Color'],'default_value',(.018,.016,.017,1)),setattr(b.inputs['Roughness'],'default_value',.42)))
bpy.ops.rigidbody.world_add();RW=S.rigidbody_world;RW.substeps_per_frame=20;RW.solver_iterations=20;RW.point_cache.frame_end=400
def rb(o,t,shape,**k):
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.rigidbody.object_add(type=t);o.select_set(False);o.rigid_body.collision_shape=shape
    for a,b in k.items():setattr(o.rigid_body,a,b)
def box(c,d,vis=True,bev=.012):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c);o=bpy.context.object;o.scale=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(M_cr)
    if vis:
        m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=3
    else:o.hide_render=True
    o.select_set(False);return o
LX,LY,HT=.92,1.28,.46;TH=.05
def crate(cx):
    for i in range(7):box((cx,-LY/2+LY*(i+.5)/7,.03),(LX,LY/7-.03,.035))
    for sx in(-1,1):
        for k,z in enumerate((.085,.205,.325,HT-.02)):
            hh=.085 if k<3 else .07
            box((cx+sx*LX/2,0,z),(.035 if k<3 else .06,LY,hh));box((cx,sx*LY/2,z),(LX,.035 if k<3 else .06,hh))
        for sy in(-1,1):box((cx+sx*LX/2,sy*LY/2,HT/2),(.09,.09,HT+.03))
        for q in(-.32,0,.32):box((cx+sx*LX/2,q,HT/2),(.045,.06,HT));
        for q in(-.2,.2):box((cx+q,sx*LY/2,HT/2),(.06,.045,HT))
    for c,d in(((cx,0,-.2),(LX,LY,.5)),((cx-LX/2-.18,0,1.8),(.4,LY+.8,3.6)),((cx+LX/2+.18,0,1.8),(.4,LY+.8,3.6)),((cx,-LY/2-.18,1.8),(LX+.8,.4,3.6)),((cx,LY/2+.18,1.8),(LX+.8,.4,3.6))):
        rb(box(c,d,False),'PASSIVE','BOX',friction=.6,restitution=0)
N=0;gr=random.Random(3)
for cx,R,n in((-1.28,.098,66),(0,.135,34),(1.28,.18,17)):
    crate(cx)
    for k in range(n):
        o,r=shroom(N,0,0,R*gr.uniform(.93,1.07),0);N+=1
        o.parent=None
        # shorten stems: picked mushrooms are cut
        for v in o.data.vertices:
            if v.co.z<-.7*r:v.co.z=-.7*r+(v.co.z+.7*r)*.15
        o.data.attributes['dirt'].data.foreach_set('value',[0.0]*len(o.data.vertices))
        # wait far away, jump above the crate, hold two frames so no speed carries over, then let go
        t=int(4+150*(k+gr.random()*.6)/n)
        drop=(cx+gr.uniform(-.24,.24),gr.uniform(-.40,.40),2.7+gr.uniform(0,.2))
        o.rotation_mode='XYZ';o.rotation_euler=(gr.gauss(0,.9),gr.gauss(0,.9),gr.uniform(0,6.3))
        o.location=(60+N*2,0,0);bpy.context.view_layer.update()
        rb(o,'ACTIVE','CONVEX_HULL',mass=.2,friction=.55,restitution=.05,linear_damping=.12,angular_damping=.35,use_margin=True,collision_margin=.004)
        for f,p in((1,o.location[:]),(t-1,o.location[:]),(t,drop),(t+3,drop)):o.location=p;o.keyframe_insert('location',frame=f)
        o.rigid_body.kinematic=True;o.rigid_body.keyframe_insert('kinematic',frame=1);o.rigid_body.keyframe_insert('kinematic',frame=t+1)
        o.rigid_body.kinematic=False;o.rigid_body.keyframe_insert('kinematic',frame=t+2)
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.012));g=bpy.context.object;g.is_shadow_catcher=True
# camera, light
cd=bpy.data.cameras.new('c');cam=link(bpy.data.objects.new('c',cd));cd.lens=62;cam.location=(2.5,-6.6,4.6);cam.rotation_euler=(Vector((0.02,0,.16))-cam.location).to_track_quat('-Z','Y').to_euler();S.camera=cam
def area(p,e,s,c):
    d=bpy.data.lights.new('a','AREA');d.energy=e;d.size=s;d.color=c;o=link(bpy.data.objects.new('a',d));o.location=p;o.rotation_euler=(Vector((0,0,-.1))-Vector(p)).to_track_quat('-Z','Y').to_euler()
area((-4.4,-.6,3.6),430,1.3,(1,.93,.84));area((4.5,3.5,2.6),190,2.5,(.78,.87,1));area((3.0,-5.4,1.6),150,2.4,(1,.95,.88))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.85,1);w.node_tree.nodes['Background'].inputs[1].default_value=.16
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SPP;S.cycles.use_denoising=True;S.cycles.max_bounces=6;S.render.film_transparent=True
S.render.resolution_x=W;S.render.resolution_y=int(W*.56);S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.view_settings.view_transform='AgX';S.view_settings.exposure=.12

# args: _ <out dir> <width> <samples> <frames to render, comma separated or 'all'>
import os
want=A[4];n=118;fr=[int(1+195*i/(n-1)) for i in range(n)] # n=40 gives every third of these
idx=range(n) if want=='all' else [int(x) for x in want.split(',')]
for f in range(1,198):
    S.frame_set(f)
    for i in idx:
        p=f'{OUT}/{i:03d}.png'
        if fr[i]==f and not os.path.exists(p):S.render.filepath=p;bpy.ops.render.render(write_still=True);print('frame',i,round(time.time()-T0,1),flush=True)
