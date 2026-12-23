import bpy,sys,math,random,json,numpy as np,time
from mathutils import Vector,Matrix,noise
A=sys.argv[sys.argv.index('--')+1:]; CROP=A[5] if len(A)>5 else 'mush'; G=float(A[0]); OUT=A[1]; W=int(A[2]); SPP=int(A[3]); ROT=float(A[4]) if len(A)>4 else 0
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
for _ in range(2600):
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
def walk_side(ax,sg,a,z,ang,n,r,lvl,zmax,t0):
    pts=[]
    for i in range(n):
        x,y=(sg*H,a) if ax else (a,sg*H);e=edge(x,y,z)+.012+.006*rng.random()
        pts.append(((x+sg*e if ax else x,y if ax else y+sg*e,z),r*(1-.75*i/n)))
        ang+=rng.gauss(0,.33);a+=.017*math.cos(ang);z+=.017*math.sin(ang)
        if abs(a)>H*.995 or z<ZB+.01 or z>zmax:break
        if lvl<3 and rng.random()<.13:walk_side(ax,sg,a,z,ang+rng.choice((-1,1))*rng.uniform(.5,1.1),int(n*.65),r*.68,lvl+1,zmax,t0+i*.008)
    keep(pts,t0,.008)
zmax=-.015
for ax in(True,False):
    for sg in(-1,1):
        for _ in range(105):walk_side(ax,sg,rng.uniform(-H,H),rng.uniform(ZB,ZC-.05),rng.uniform(0,6.3),30,rng.uniform(.0010,.0028),0,ZC+.02,rng.uniform(-.6,.25))
        for _ in range(60):walk_side(ax,sg,rng.uniform(-H,H),ZC-.03,rng.uniform(.9,2.2),30,rng.uniform(.0010,.0028),0,zmax,rng.uniform(.05,.5))
def walk_top(x,y,ang,n,r,lvl,t0):
    pts=[]
    for i in range(n):
        pts.append(((x,y,top(x,y)+.010+.008*rng.random()),r*(1-.75*i/n)));ang+=rng.gauss(0,.36);x+=.017*math.cos(ang);y+=.017*math.sin(ang)
        if max(abs(x),abs(y))>H*.99:break
        if lvl<3 and rng.random()<.16:walk_top(x,y,ang+rng.choice((-1,1))*rng.uniform(.5,1.2),int(n*.65),r*.7,lvl+1,t0+i*.009)
    keep(pts,t0,.009)
for _ in range(120):
    x,y=rng.uniform(-H,H),rng.uniform(-H,H)
    if nz(x,y,5,1.3)<-.12:continue
    t0=rng.uniform(.4,.75)
    for k in range(5):walk_top(x,y,k*1.26+rng.random(),26,rng.uniform(.0012,.0030),0,t0)
curves('myc',P,M_myc)
# mushrooms
rg=random.Random(21);spots=[]
cl=[(rg.uniform(-.95,.95),rg.uniform(-.95,.95)) for _ in range(22)]
for _ in range(9000):
    if len(spots)>=96:break
    c=rg.choice(cl);x=c[0]+rg.gauss(0,.2);y=c[1]+rg.gauss(0,.2)
    if max(abs(x),abs(y))>H-.07:continue
    R=rg.choice((.10,.12,.135,.15,.165,.185))*rg.uniform(.9,1.08)
    if all((x-a)**2+(y-b)**2>(.86*(R+q))**2 for a,b,q,_ in spots):spots.append((x,y,R,rg.random()))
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
    o=mesh(f'sh{i}',V,F,M_mush);at=o.data.attributes.new('dirt','FLOAT','POINT');at.data.foreach_set('value',D)
    dx=dy=0
    for a,b,q,_ in spots:
        d=math.hypot(x-a,y-b)
        if 0<d<(R+q)*1.15:dx+=(x-a)/d;dy+=(y-b)/d
    tl=min(.32,.13*math.hypot(dx,dy))*g;ax=Vector((-dy,dx,0)) if tl else Vector((1,0,0))
    lift=r*(.3+sh)*.86;o.matrix_local=Matrix.Translation((x,y,top(x,y)))@Matrix.Rotation(tl+rg2.gauss(0,.05),4,ax.normalized())@Matrix.Translation((0,0,lift));return o,r
rg2=random.Random(5);caps=[]
for i,s in enumerate(spots):
    z=shroom(i,*s)
    if z:caps.append(z)
print('built',len(caps),'caps',len(P),'threads',round(time.time()-T0,1))
root.rotation_euler=(0,0,math.radians(ROT))
# camera, light
cd=bpy.data.cameras.new('c');cam=link(bpy.data.objects.new('c',cd));cd.lens=70;cam.location=(5.2,-5.2,4.1);cam.rotation_euler=(Vector((0,0,-.16))-cam.location).to_track_quat('-Z','Y').to_euler();S.camera=cam
def area(p,e,s,c):
    d=bpy.data.lights.new('a','AREA');d.energy=e;d.size=s;d.color=c;o=link(bpy.data.objects.new('a',d));o.location=p;o.rotation_euler=(Vector((0,0,-.1))-Vector(p)).to_track_quat('-Z','Y').to_euler()
area((-4.4,-.6,3.6),430,1.3,(1,.93,.84));area((4.5,3.5,2.6),190,2.5,(.78,.87,1));area((3.0,-5.4,1.6),150,2.4,(1,.95,.88))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.85,1);w.node_tree.nodes['Background'].inputs[1].default_value=.16
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=SPP;S.cycles.use_denoising=True;S.cycles.max_bounces=6;S.render.film_transparent=True
S.render.resolution_x=W;S.render.resolution_y=int(W*.8);S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.view_settings.view_transform='AgX';S.view_settings.exposure=.12
S.render.filepath=OUT
from bpy_extras.object_utils import world_to_camera_view as wc
bpy.context.view_layer.update();J=[]
# per cap: centre x, y, half width, half height (fractions of the image, y ones of its height), diameter in cm
for o,r in caps:
    q=[wc(S,cam,o.matrix_world@v.co) for v in o.data.vertices[:680]] # the cap comes first in the mesh, the stem after
    x0,x1=min(p.x for p in q),max(p.x for p in q);y0,y1=1-max(p.y for p in q),1-min(p.y for p in q)
    J.append([round(v,4) for v in((x0+x1)/2,(y0+y1)/2,(x1-x0)/2,(y1-y0)/2)]+[round(r/2.4*48*2,1)])
json.dump(J,open(OUT+'.json','w'))
bpy.ops.render.render(write_still=True);print('done',round(time.time()-T0,1))
