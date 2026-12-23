import bpy,sys,math,random,json,numpy as np,time
from mathutils import Vector,Matrix,noise
A=sys.argv[sys.argv.index('--')+1:]; CROP=A[5] if len(A)>5 else 'mush'; G=float(A[0]); OUT=A[1]; W=int(A[2]); SPP=int(A[3]); ROT=float(A[4]) if len(A)>4 else 0
# G: 0 bare casing, 1 mycelium through, 1..2 pins, 2..3 growth to harvest
T0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; rng=random.Random(7); nr=np.random.default_rng(7)
H=1.2; ZT=0; ZC=-.34; ZB=-.78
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
M_crumb=mat('crumbm',soil([(.25,(.045,.024,.013)),(.5,(.12,.068,.037)),(.68,(.19,.115,.066)),(.85,(.28,.19,.115))],9))
M_case=mat('case',soil([(.3,(.05,.027,.014)),(.6,(.13,.075,.040)),(.8,(.22,.14,.08))],26))
M_comp=mat('comp',soil([(.3,(.08,.042,.018)),(.55,(.19,.105,.048)),(.8,(.30,.19,.10))],18))
M_straw=mat('straw',soil([(.3,(.07,.036,.014)),(.7,(.23,.135,.055))],5))
def myf(n,l,b):b.inputs['Base Color'].default_value=(.66,.65,.60,1);b.inputs['Roughness'].default_value=.8;b.inputs['Subsurface Weight'].default_value=.2
M_myc=mat('myc',myf)
def mushf(n,l,b):
    t=tex(n,l,16,9,.68);r=ramp(n,[(.3,(.62,.53,.42)),(.5,(.80,.745,.66)),(.72,(.86,.82,.75))]);l.new(t.outputs[0],r.inputs[0])
    b.inputs['Roughness'].default_value=.52;b.inputs['Subsurface Weight'].default_value=.18;b.inputs['Subsurface Radius'].default_value=(.05,.035,.02);b.inputs['Subsurface Scale'].default_value=.6
    a=n.new('ShaderNodeAttribute');a.attribute_name='dirt';mx=n.new('ShaderNodeMix');mx.data_type='RGBA'
    l.new(a.outputs['Fac'],mx.inputs[0]);l.new(r.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(.20,.12,.07,1);oi=n.new('ShaderNodeObjectInfo');rr=ramp(n,[(0,(.86,.80,.70)),(.5,(1,.98,.95)),(1,(1,1,1))]);l.new(oi.outputs['Random'],rr.inputs[0])
    m2=n.new('ShaderNodeMix');m2.data_type='RGBA';m2.blend_type='MULTIPLY';m2.inputs[0].default_value=1;l.new(mx.outputs[2],m2.inputs[6]);l.new(rr.outputs[0],m2.inputs[7]);l.new(m2.outputs[2],b.inputs['Base Color'])
    bump(n,l,b,t.outputs[0],.35,.02)
M_mush=mat('mush',mushf)
def mesh(name,v,f,m,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(x) for x in v],[],[tuple(x) for x in f]);me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    me.update();return link(bpy.data.objects.new(name,me),root)
def nz(x,y,z,s,o=4):return noise.fractal(Vector((x*s,y*s,z*s)),1.0,2.0,o)
def top(x,y):return .15*math.cos((x-1.2)*math.pi*2/.8)+.035*nz(x,y,3,1.6)+.028*nz(x,y,9,7,5)
def edge(x,y,z):return .035*nz(x,y,z,2.2)+.018*nz(x,y,z,11)
# slab: top grid, sides, base
def grid(P,nu,nv,m,name):
    v=[P(i/(nu-1),j/(nv-1)) for j in range(nv) for i in range(nu)]
    f=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)];return mesh(name,v,f,m)
def rim(x,y):
    k=max(abs(x),abs(y))/H;return 1 if k<.93 else 1
grid(lambda u,v:((lambda x,y:(x+edge(x,y,0)*(abs(x)/H)**6*np.sign(x),y+edge(x,y,0)*(abs(y)/H)**6*np.sign(y),top(x,y)))(-H+2*H*u,-H+2*H*v)),240,240,M_case,'top')
def side(ax,sg,z0,z1,m,n,extra=0):
    def P(u,v):
        a=-H+2*H*u;z=z0+(z1-z0)*v;x,y=(sg*H,a) if ax==0 else (a,sg*H)
        zz=z+(top(x,y) if v>.999 and z1==0 else 0)+(.05*nz(x,y,1,2.5) if abs(z-ZC)<.001 else 0)
        e=edge(x,y,zz)+extra
        fx=(abs(x)/H)**6*np.sign(x);fy=(abs(y)/H)**6*np.sign(y);return (x+e*fx,y+e*fy,zz)
    g=grid(P,240,int(240*(z1-z0)/2.4)+4,m,n)
for ax in(0,1):
    for sg in(-1,1):
        side(ax,sg,ZC,0,M_case,f'c{ax}{sg}');side(ax,sg,ZB,ZC,M_comp,f'm{ax}{sg}')
mesh('base',[(-H,-H,ZB),(H,-H,ZB),(H,H,ZB),(-H,H,ZB)],[(0,3,2,1)],M_comp)
# merged scatter
def scatter(name,bv,bf,mats,m):
    bv=np.array(bv);V=[];F=[]
    for k,X in enumerate(mats):
        R=np.array(X);V.append(bv@R[:3,:3].T+R[:3,3]);F+= [tuple(i+k*len(bv) for i in f) for f in bf]
    return mesh(name,np.concatenate(V),F,m)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1);ic=bpy.context.object
iv=[Vector(v.co)*(1+.45*noise.noise(Vector(v.co)*1.7)) for v in ic.data.vertices];iF=[tuple(p.vertices) for p in ic.data.polygons];bpy.data.objects.remove(ic)
def xf(p,s,eul):return Matrix.Translation(p)@eul.to_matrix().to_4x4()@Matrix.Diagonal((*s,1))
from mathutils import Euler
def re():return Euler((rng.uniform(0,6.3),rng.uniform(0,6.3),rng.uniform(0,6.3)))
L=[]
for _ in range(9000):
    x,y=rng.uniform(-H,H),rng.uniform(-H,H);s=.006+.026*rng.random()**3.2;L.append(xf((x,y,top(x,y)+s*.2),(s,s*.8,s*.7),re()))
def face(z0,z1):
    ax=rng.random()<.5;sg=rng.choice((-1,1));a=rng.uniform(-H,H);z=rng.uniform(z0,z1);x,y=(sg*H,a) if ax else (a,sg*H);e=edge(x,y,z);return ((x+sg*e if ax else x),(y if ax else y+sg*e),z,ax,sg)
for _ in range(5000):
    x,y,z,ax,sg=face(ZC,0);s=.006+.02*rng.random()**2.5;L.append(xf((x,y,z),(s,s*.8,s*.7),re()))
for _ in range(420):
    x,y=rng.uniform(-H*.98,H*.98),rng.uniform(-H*.98,H*.98);s=rng.uniform(.028,.058);L.append(xf((x,y,top(x,y)),(s,s*rng.uniform(.6,.95),s*.6),re()))
scatter('crumb',iv,iF,L,M_crumb)
L=[]
for _ in range(4500):
    x,y,z,ax,sg=face(ZB,ZC-.02);s=.007+.024*rng.random()**2.5;L.append(xf((x,y,z),(s,s*.8,s*.7),re()))
scatter('crumb2',iv,iF,L,M_comp)
cy=[(math.cos(a*math.pi/3),math.sin(a*math.pi/3),z) for z in(-1,1) for a in range(6)];cF=[(i,(i+1)%6,(i+1)%6+6,i+6) for i in range(6)]+[tuple(range(5,-1,-1)),tuple(range(6,12))]
L=[]
for _ in range(120):
    x,y,z,ax,sg=face(ZB+.01,ZC-.03);r=rng.uniform(.002,.0055);h=rng.uniform(.02,.085)
    d=Vector((rng.gauss(0,.09) if ax else rng.gauss(0,1),rng.gauss(0,1) if ax else rng.gauss(0,.09),rng.gauss(0,.4))).normalized()
    L.append(Matrix.Translation((x,y,z))@d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((r,r,h,1)))
scatter('straw',cy,cF,L,M_straw)
# mycelium
def curves(name,paths,m):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=1;c.bevel_resolution=1
    for pts in paths:
        s=c.splines.new('POLY');s.points.add(len(pts)-1)
        for q,(p,r) in zip(s.points,pts):q.co=(*p,1);q.radius=r
    c.materials.append(m);return link(bpy.data.objects.new(name,c),root)
P=[]
grow=min(1.0,G)
def keep(pts,t0,sp):
    q=pts[:max(0,int((grow-t0)/sp))]
    if len(q)>2:P.append(q)
def potf(n,l,b):
    t=tex(n,l,22,9,.7);r=ramp(n,[(.3,(.30,.17,.07)),(.55,(.58,.39,.18)),(.75,(.70,.51,.27))]);l.new(t.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.6;bump(n,l,b,t.outputs[0],.4,.02)
def leaff(n,l,b):
    t=tex(n,l,5,5,.6);r=ramp(n,[(.3,(.018,.065,.012)),(.7,(.075,.19,.03))]);l.new(t.outputs[0],r.inputs[0]);l.new(r.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.62;b.inputs['Specular IOR Level'].default_value=.25;b.inputs['Transmission Weight'].default_value=0
M_pot=mat('pot',potf);M_leaf=mat('leaf',leaff);M_stem=mat('stem',lambda n,l,b:setattr(b.inputs['Base Color'],'default_value',(.12,.22,.05,1)))
M_root=mat('rt',lambda n,l,b:setattr(b.inputs['Base Color'],'default_value',(.55,.42,.27,1)))
rp=random.Random(4);caps=[]
bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=1);us=bpy.context.object;uv=[Vector(v.co) for v in us.data.vertices];uF=[tuple(p.vertices) for p in us.data.polygons];bpy.data.objects.remove(us)
gp=min(1,max(.0,(G-.9)/2.1))**.8;gl=min(1,max(0,G/2.3))**1.15;roots=[];placed=[]
def tuber(x,y,z):
    r=rp.uniform(.085,.14);o=rp.random()*40
    if any((x-a)**2+(y-b)**2+(z-c)**2<(r+q)**2*1.0 for a,b,c,q in placed):return
    placed.append((x,y,z,r))
    if gp<=0:rp.random();rp.random();rp.random();return
    r*=.12+.88*gp;V=[(v.x*r*(1.35)*(1+.12*noise.noise(v*1.1+Vector((o,0,0)))),v.y*r*(1+.12*noise.noise(v*1.1+Vector((0,o,0)))),v.z*r*.9*(1+.10*noise.noise(v*1.3+Vector((0,0,o))))) for v in uv]
    ob=mesh('t',V,uF,M_pot);ob.location=(x,y,z);ob.rotation_euler=(rp.uniform(-.5,.5),rp.uniform(-.6,.6),rp.uniform(0,6.3));caps.append((ob,r))
for xr in(-1.0,-.4,.4,1.05):
    for _ in range(50):tuber(min(H-.02,max(-H+.05,xr+rp.gauss(0,.13))),-H+rp.uniform(-.0,.05),rp.uniform(-.24,.03))
for _ in range(230):tuber(H+rp.uniform(-.02,.04),rp.uniform(-1.1,1.08),rp.uniform(-.27,.04))
lv=[(0,0,0),(.32,.30,.05),(.36,.62,.03),(0,1,-.10),(-.36,.62,.03),(-.32,.30,.05),(0,.33,-.03),(0,.66,-.05)];lf=[(0,1,6),(1,2,7,6),(2,3,7),(0,6,5),(6,7,4,5),(7,3,4)]
L=[];ST=[]
for xr in(-1.1,-.4,.4,1.08):
    for k in range(6):
        y=-.98+k*.39+rp.gauss(0,.03);b=Vector((xr+rp.gauss(0,.03),y,top(xr,y)))
        for q in range(4):
            ph=rp.uniform(0,6.3);ln=rp.uniform(.03,.10)*3
            ST.append([(tuple(b+Vector((math.cos(ph)*.02*m,math.sin(ph)*.02*m,-ln*m/3))+Vector((rp.gauss(0,.02),0,0))),.004) for m in range(4)]) if False else None
        for q in range(rp.randint(7,10)):
            ph=rp.uniform(0,6.3);le=rp.uniform(.25,.42)*(.03+.97*gl);lean=rp.uniform(.25,.95);pts=[]
            for m in range(8):
                t=m/7;p=b+Vector((math.cos(ph)*lean*le*t,math.sin(ph)*lean*le*t,le*(t-.35*lean*t*t)));pts.append((tuple(p),.0085*(1-.6*t)))
                if m>1:
                    for sd in((-1,1) if m<7 else (0,)):
                        an=ph-math.pi/2+sd*rp.uniform(.8,1.3);sz=rp.uniform(.10,.165)*(.06+.94*gl)
                        L.append(Matrix.Translation(p)@Euler((rp.uniform(-.45,.35),rp.uniform(-.35,.35),an),'XYZ').to_matrix().to_4x4()@Matrix.Diagonal((sz,sz,sz,1)))
            ST.append(pts)
def petf(n,l,b):b.inputs['Base Color'].default_value=(.86,.80,.90,1);b.inputs['Roughness'].default_value=.6
M_pet=mat('pet',petf);bl=min(1,max(0,(G-2.1)/.6));FL=[]
for q in range(26):
    pts=ST[rp.randrange(len(ST))];tp=Vector(pts[-1][0]);h=rp.uniform(.03,.09)
    for f in range(4):
        cpos=tp+Vector((rp.gauss(0,.022),rp.gauss(0,.022),h+rp.gauss(0,.012)))
        tilt=Euler((rp.uniform(-.6,.6),rp.uniform(-.6,.6),rp.random()*6)).to_matrix().to_4x4()
        for k in range(5):
            if bl>0:FL.append(Matrix.Translation(cpos)@tilt@Matrix.Rotation(k*1.2566,4,'Z')@Matrix.Diagonal((.05*bl,.042*bl,.05*bl,1)))
if FL:scatter('petals',lv,lf,FL,M_pet)
lo=scatter('leaves',lv,lf,L,M_leaf);sd=lo.modifiers.new('s','SUBSURF');sd.levels=2;sd.render_levels=2
curves('stems',ST,M_stem);print('built',len(caps),len(L))
root.rotation_euler=(0,0,math.radians(ROT))
# camera, light
cd=bpy.data.cameras.new('c');cam=link(bpy.data.objects.new('c',cd));cd.lens=70;cam.location=(5.2,-5.2,4.1);cam.rotation_euler=(Vector((0,0,-.12))-cam.location).to_track_quat('-Z','Y').to_euler();S.camera=cam
def area(p,e,s,c):
    d=bpy.data.lights.new('a','AREA');d.energy=e;d.size=s;d.color=c;o=link(bpy.data.objects.new('a',d));o.location=p;o.rotation_euler=(Vector((0,0,-.1))-Vector(p)).to_track_quat('-Z','Y').to_euler()
area((-4.4,-.6,3.6),430,1.3,(1,.93,.84));area((4.5,3.5,2.6),190,2.5,(.78,.87,1));area((3.0,-5.4,1.6),150,2.4,(1,.95,.88))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.85,1);w.node_tree.nodes['Background'].inputs[1].default_value=.16
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SPP;S.cycles.use_denoising=True;S.cycles.max_bounces=6;S.render.film_transparent=True
S.render.resolution_x=W;S.render.resolution_y=int(W*.8);S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.view_settings.view_transform='AgX';S.view_settings.exposure=.12
S.render.filepath=OUT
from bpy_extras.object_utils import world_to_camera_view as wc
bpy.context.view_layer.update();J=[]
for o,r in caps:
    c=o.matrix_world@Vector((0,0,r*.1));p=wc(S,cam,c);q=wc(S,cam,c+cam.matrix_world.to_3x3()@Vector((r,0,0)));J.append([round(p.x,4),round(1-p.y,4),round(q.x-p.x,4),round(r/2.4*48*2,1)])
json.dump(J,open(OUT+'.json','w'))
bpy.ops.render.render(write_still=True);print('done',round(time.time()-T0,1))
