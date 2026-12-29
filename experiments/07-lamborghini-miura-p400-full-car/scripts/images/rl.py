"""Render library (Cycles CPU). Builds the car's stages as separate collections and renders named views."""
import bpy,sys,os,numpy as np,json,math,pickle,time
from mathutils import Vector
H=os.path.expanduser('~/w/');G=pickle.load(open(H+'geo.pkl','rb'))
B=['front_clam','cabin','rear_clam','tail_panel','door_left','door_right','sill_left','sill_right']
PINK=(1,.02,.30);BLUE=(.05,.28,.95);CYAN=(0,.55,.9);ORANGE=(.80,.13,.004)
def srgb(h): c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)
def split_normals(X,T,deg=12):
    fn=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);a=np.linalg.norm(fn,axis=1);u=fn/np.maximum(a,1e-12)[:,None]
    import scipy.sparse as sp
    nt=len(T);I=sp.csr_matrix((np.ones(3*nt),(np.repeat(np.arange(nt),3),T.ravel())),shape=(nt,len(X))).tocsc();c=np.cos(np.radians(deg));cnt=np.diff(I.indptr);tr=T.ravel()
    rows=np.repeat(np.arange(3*nt),cnt[tr]);off=np.arange(len(rows))-np.repeat(np.r_[0,np.cumsum(cnt[tr])[:-1]],cnt[tr]);f=I.indices[np.repeat(I.indptr[tr],cnt[tr])+off];ok=np.einsum('ij,ij->i',u[f],u[rows//3])>c
    o=np.stack([np.bincount(rows[ok],fn[f[ok],j],3*nt) for j in range(3)],-1);return (o/np.maximum(np.linalg.norm(o,axis=1),1e-12)[:,None])
# ---------------------------------------------------------------- materials
def mat(name): m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;[n.nodes.remove(x) for x in list(n.nodes)];o=n.nodes.new('ShaderNodeOutputMaterial');return m,n,o
def emis(name,c,k=1.):
    m,n,o=mat(name);e=n.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);e.inputs[1].default_value=k;n.links.new(e.outputs[0],o.inputs[0]);return m
def twoside(n,o,front,dark=.012):
    q=n.nodes.new('ShaderNodeBsdfDiffuse');q.inputs[0].default_value=(dark,dark,dark,1);g=n.nodes.new('ShaderNodeNewGeometry');x=n.nodes.new('ShaderNodeMixShader');l=n.links
    l.new(g.outputs['Backfacing'],x.inputs[0]);l.new(front,x.inputs[1]);l.new(q.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0])
def paint(name,rgb,rough=.3,coat=1.,metal=0.,two=True):
    m,n,o=mat(name);p=n.nodes.new('ShaderNodeBsdfPrincipled');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.02
    if two: twoside(n,o,p.outputs[0])
    else: n.links.new(p.outputs[0],o.inputs[0])
    return m
def wire(name,rgb,line,px=1.2):
    """flat grey with the triangle edges drawn, for the game mesh"""
    m,n,o=mat(name);l=n.links;p=n.nodes.new('ShaderNodeBsdfPrincipled');p.inputs['Roughness'].default_value=.55;w=n.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=px;x=n.nodes.new('ShaderNodeMix');x.data_type='RGBA'
    l.new(w.outputs[0],x.inputs[0]);x.inputs[6].default_value=(*rgb,1);x.inputs[7].default_value=(*line,1);l.new(x.outputs[2],p.inputs['Base Color']);twoside(n,o,p.outputs[0]);return m
def zebra(name,stripes=22):
    """stripes by the elevation of the mirrored view ray: what a CAD zebra check shows. No lighting."""
    m,n,o=mat(name);l=n.links;N=n.nodes.new
    t=N('ShaderNodeTexCoord');s=N('ShaderNodeSeparateXYZ');l.new(t.outputs['Reflection'],s.inputs[0])
    def M(op,a,b=None):
        k=N('ShaderNodeMath');k.operation=op;l.new(a,k.inputs[0])
        if b is not None: k.inputs[1].default_value=b
        return k.outputs[0]
    f=M('FRACT',M('ADD',M('MULTIPLY',M('ARCSINE',s.outputs[2]),stripes/math.pi/2),50.));g=M('GREATER_THAN',f,.5);r=N('ShaderNodeMix');r.data_type='RGBA';l.new(g,r.inputs[0]);r.inputs[6].default_value=(.004,.004,.005,1);r.inputs[7].default_value=(.86,.86,.86,1)
    e=N('ShaderNodeEmission');l.new(r.outputs[2],e.inputs[0]);twoside(n,o,e.outputs[0],.02);return m
# ---------------------------------------------------------------- geometry
def col(name):
    c=bpy.data.collections.new(name);bpy.context.scene.collection.children.link(c);return c
def mesh(name,X,F,c,m=None,N=None,smooth=True):
    me=bpy.data.meshes.new(name);me.from_pydata(np.asarray(X).tolist(),[],np.asarray(F).tolist() if not isinstance(F,list) else F)
    if m: me.materials.append(m)
    if smooth: me.shade_smooth()
    if N is not None: me.normals_split_custom_set(np.asarray(N).reshape(-1,3).tolist())
    ob=bpy.data.objects.new(name,me);c.objects.link(ob);return ob
def tubes(name,polys,r,c,m,cyclic=False):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=2;cu.materials.append(m)
    for P in polys:
        P=np.asarray(P,float)
        if len(P)<2: continue
        s=cu.splines.new('POLY');s.points.add(len(P)-1);s.points.foreach_set('co',np.c_[P,np.ones(len(P))].ravel());s.use_cyclic_u=cyclic
    ob=bpy.data.objects.new(name,cu);c.objects.link(ob);return ob
def patch_edges(X,T,K):
    """edges of the surface between two CAD faces, and open edges (split vertices are matched by place)"""
    q=np.unique((X/.02).round().astype(np.int64),axis=0,return_inverse=True)[1].ravel();t=q[T];E=np.vstack([t[:,[i,(i+1)%3]] for i in range(3)]);V=np.vstack([T[:,[i,(i+1)%3]] for i in range(3)]);k=np.tile(K,3);S=np.sort(E,1);o=np.lexsort((S[:,1],S[:,0]));S,V,k=S[o],V[o],k[o]
    same=(S[1:]==S[:-1]).all(1);nxt=np.r_[same,False];prv=np.r_[False,same];d=(nxt&~prv&np.r_[k[1:]!=k[:-1],False])|(~nxt&~prv);return X[V[d]]
def chain(E,tol=.03):
    """join loose segments into polylines"""
    from collections import defaultdict
    k=lambda p:tuple((p/tol).round().astype(int));a=defaultdict(list);pt={}
    for i,(p,q) in enumerate(E):
        if k(p)==k(q): continue
        for u,v in((p,q),(q,p)): a[k(u)].append((k(v),i));pt[k(u)]=u
    used=set();out=[]
    for st in sorted(a,key=lambda x:len(a[x])==2):
        for nx,i in a[st]:
            if i in used: continue
            used.add(i);c=[st,nx]
            while len(a[c[-1]])==2:
                z=[(n,j) for n,j in a[c[-1]] if j not in used]
                if not z: break
                used.add(z[0][1]);c.append(z[0][0])
            out.append(np.array([pt[x] for x in c]))
    return out
def spl(X,ids,step=6.):
    from scipy.interpolate import CubicSpline
    p=X[ids];d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return CubicSpline(d,p)(np.linspace(0,d[-1],int(d[-1]/step)))
MIR=np.array([-1,1,1.])
def curve(n):
    import glob
    d=json.load(open(glob.glob(H+'repo/mesh2cad/experiments/07*/output/curves/')[0]+n+'.json'));return np.array(d['pts']),d['closed']
# ---------------------------------------------------------------- scene
def setup(spp=64,exposure=0.):
    sc=bpy.context.scene;sc.unit_settings.scale_length=.001;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=spp;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.03;sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE';sc.cycles.max_bounces=8;sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False;sc.render.use_persistent_data=True;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=exposure;sc.render.image_settings.file_format='PNG';return sc
def studio(kind='dark'):
    sc=bpy.context.scene;w=bpy.data.worlds.new('w');w.use_nodes=True;bg=next(k for k in w.node_tree.nodes if k.type=='BACKGROUND');sc.world=w;c=col('studio_'+kind)
    def area(loc,tgt,sx,sy,W,spread=180,cl=(1,1,1)):
        L=bpy.data.lights.new('a','AREA');L.shape='RECTANGLE';L.size,L.size_y=sx,sy;L.energy=W;L.spread=math.radians(spread);L.color=cl;o=bpy.data.objects.new('a',L);o.location=loc;o.rotation_euler=(Vector(loc)-Vector(tgt)).to_track_quat('Z','Y').to_euler();o.visible_camera=False;c.objects.link(o)
    if kind=='dark':       # long softboxes along the car, so the highlight draws the body line
        bg.inputs[0].default_value=(.09,.095,.11,1);bg.inputs[1].default_value=1.;f=(.055,.057,.062);R=.42
        area((0,0,3300),(0,0,400),800,6500,7.5e7);area((3800,0,1750),(0,0,550),7500,380,5.0e7,110);area((-3800,0,1750),(0,0,550),7500,380,5.0e7,110);area((0,-6800,1700),(0,0,450),4600,450,2.6e7,80);area((0,6800,1900),(0,0,450),4600,450,2.6e7,80)
    else:                  # bright neutral studio for the stage comparisons
        bg.inputs[0].default_value=(.60,.63,.68,1);bg.inputs[1].default_value=1.;f=(.42,.44,.47);R=.55
        area((0,0,4200),(0,0,400),1800,5500,1.0e8);area((5200,-2500,2300),(0,0,400),4500,900,4.5e7);area((-5200,2500,2300),(0,0,400),4500,900,4.5e7)
    z=GROUND;n=64;R0=9000;ring=[];V=[];F=[]                                        # floor with a round cove, no horizon line
    prof=[(0,0),(R0,0)]+[(R0+3500*math.sin(a),3500*(1-math.cos(a))) for a in np.linspace(0,math.pi/2,14)[1:]]+[(R0+3500,14000)]
    for r,h in prof: V+=[(r*math.cos(t),r*math.sin(t),z+h) for t in np.linspace(0,2*math.pi,n,endpoint=False)]
    for i in range(len(prof)-1): F+=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)]
    mesh('floor',V,F,c,paint('floor'+kind,f,R,0,0,False))
    return c,w
GROUND=-125
def shoot(name,eye,tgt,lens,res,q=1.,ortho=None):
    sc=bpy.context.scene;c=bpy.data.cameras.new(name);c.lens=lens;c.clip_start=10;c.clip_end=1e5
    if ortho: c.type='ORTHO';c.ortho_scale=ortho
    o=bpy.data.objects.new(name,c);o.location=eye;d=Vector(eye)-Vector(tgt);o.rotation_euler=(0,0,math.pi/2) if abs(d.normalized().z)>.999 else d.to_track_quat('Z','Y').to_euler();sc.collection.objects.link(o);sc.camera=o;sc.render.resolution_x,sc.render.resolution_y=int(res[0]*q),int(res[1]*q);sc.render.filepath=H+'fr/'+name+'.png';t=time.time();bpy.ops.render.render(write_still=True);print('RENDERED',name,round(time.time()-t,1),'s',flush=True)

def fullcar(paintmat=None,wheels=True):
    """the released car file: panels, lights, glass, trim, interior. Race kit and slot cutters stay hidden."""
    import glob
    with bpy.data.libraries.load(glob.glob(H+'car/*.blend')[0]) as (a,b): b.collections=[c for c in a.collections if c in('Lights, vents, windows, trim','Interior (SubD cages)','Outer panels (mesh of the NURBS)')]
    root=col('fullcar')
    for c in b.collections: root.children.link(c)
    for c in root.children_recursive:
        if c.name in('race_kit','roof_vent_cutters'): c.hide_render=True
    if paintmat:
        for o in root.all_objects:
            for s in o.material_slots:
                if s.material and s.material.name.split('.')[0] in('body paint','paint'): s.material=paintmat
    f=os.path.expanduser('~/w/wheels.blend')
    if wheels and os.path.exists(f):
        with bpy.data.libraries.load(f) as (a,b): b.collections=['wheels_stock_P400']
        root.children.link(b.collections[0])
    return root
