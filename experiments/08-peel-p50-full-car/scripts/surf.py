"""Pictures of the surfaces: knot lines on the finished body, game mesh, quad cage, zebra stripes. args: names"""
import scene as S
from scene import *
from scipy.spatial import cKDTree
from common import obj,BODY
def lines(name,L,rad,rgb,em=0.):
    cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=rad*.001;cu.bevel_resolution=1
    for l in L:
        s=cu.splines.new('POLY');s.points.add(len(l)-1);s.points.foreach_set('co',np.c_[np.asarray(l)*.001,np.ones(len(l))].ravel())
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Emission Color'].default_value=(*rgb,1);p.inputs['Emission Strength'].default_value=em;p.inputs['Roughness'].default_value=.5
    cu.materials.append(m);o=bpy.data.objects.new(name,cu);bpy.context.scene.collection.objects.link(o)
def knots(step=8):
    """polylines along every cage line, on the limit surface"""
    d=np.load(W+'/skin2.npz');X,Q=d['X'],d['Q'];b=np.repeat(np.arange(len(Q)//64),64);E={}
    for k in range(4):
        for f,(a,c) in enumerate(zip(Q[:,k],Q[:,(k+1)%4])):E.setdefault((min(a,c),max(a,c)),[]).append(b[f])
    return X,d['T'],[e for e,v in E.items() if len(v)<2 or v[0]!=v[1]]
def chain(E):
    A={};[ (A.setdefault(a,[]).append(b),A.setdefault(b,[]).append(a)) for a,b in E];left={tuple(sorted(e)) for e in E};R=[]
    st=[a for a in A if len(A[a])!=2]+list(A)
    for a in st:
        for b in A[a]:
            if tuple(sorted((a,b))) not in left:continue
            p=[a,b];left.discard(tuple(sorted((a,b))))
            while len(A[p[-1]])==2:
                n=[q for q in A[p[-1]] if tuple(sorted((p[-1],q))) in left]
                if not n:break
                left.discard(tuple(sorted((p[-1],n[0]))));p.append(n[0])
            R.append(p)
    return R
def knotlines(rad,rgb,em,parts=('body_upper_moulding','body_lower_moulding','door_outer')):
    X,T,E=knots();print('cage-line edges',len(E));n=trimesh.Trimesh(X,T,process=False).vertex_normals
    if parts:
        ids=np.unique(np.array(E));ok=np.zeros(len(X),bool)
        for q in parts:
            m=trimesh.load(f'{W}/parts/{q}.stl');p,t=trimesh.sample.sample_surface(m,900000,seed=1);D,_=cKDTree(p).query(X[ids],distance_upper_bound=6);r=ids[D<3.0]
            c,dd,_=trimesh.proximity.closest_point(m,X[r]);ok[r[dd<.5]]=True
        E=[e for e in E if ok[e[0]] and ok[e[1]]]
    Y=X+n*.35;L=[Y[c] for c in chain(E)];print('lines',len(L));lines('knots',L,rad,rgb,em)
def solid(name,rgb,ro=.4,me=0,coat=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=ro;p.inputs['Metallic'].default_value=me;p.inputs['Coat Weight'].default_value=coat;return m
def zmat(fr=11):
    m=bpy.data.materials.new('zebra');m.use_nodes=True;t=m.node_tree;t.nodes.clear();N=t.nodes.new;K=t.links.new
    c=N('ShaderNodeTexCoord');s=N('ShaderNodeSeparateXYZ');a=N('ShaderNodeMath');a.operation='MULTIPLY';a.inputs[1].default_value=fr;b=N('ShaderNodeMath');b.operation='SINE';r=N('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.47;r.color_ramp.elements[1].position=.53;r.color_ramp.elements[0].color=(.004,.005,.007,1);r.color_ramp.elements[1].color=(.9,.9,.9,1)
    q=N('ShaderNodeMath');q.operation='MULTIPLY_ADD';q.inputs[1].default_value=.5;q.inputs[2].default_value=.5;e=N('ShaderNodeEmission');o=N('ShaderNodeOutputMaterial')
    K(c.outputs['Reflection'],s.inputs[0]);K(s.outputs[2],a.inputs[0]);K(a.outputs[0],b.inputs[0]);K(b.outputs[0],q.inputs[0]);K(q.outputs[0],r.inputs[0]);K(r.outputs[0],e.inputs[0]);K(e.outputs[0],o.inputs[0]);return m
PAINT=('body_upper_moulding','body_lower_moulding','door_outer','belt_strip')
def run(a,x=1600,y=1000,spp=20):
    wipe();dark=a.startswith('hero');light(**(dict(bg=(.03,.04,.055),floor=(.018,.023,.032)) if dark else {}));f=f'{W}/r/surf_{a}.png';v={'':'front_left','r':'rear_right'}['r' if a.endswith('_rear') else ''];a=a.replace('_rear','')
    if a=='hero':
        O=car();m=solid('nurbs',(.02,.17,.42),.24,.35,.6)
        for n in PAINT:O[n].data.materials[0]=m
        knotlines(1.15,(.25,.85,1.),1.6)
    if a=='zebra':
        O=car();m=zmat()
        for n in PAINT:O[n].data.materials[0]=m
    if a=='skin':
        d=np.load(W+'/skin2.npz');add('skin',d['X'],d['T'],solid('s',(.05,.28,.55),.25,0,.6));knotlines(1.2,(.9,.96,1.),.2,None)
    if a=='mesh':
        E=set()
        for m in [obj(n) for n in BODY]:
            m.merge_vertices();add('mesh',m.vertices,m.faces,solid('g',(.55,.56,.58),.6),ang=20);lines('w',m.vertices[m.edges_unique],.7,(.03,.03,.04))
    if a=='cage':
        c=json.load(open(W+'/skin2.json'));P=np.array(c['P']);F=np.array(c['F']);add('cage',P,F,solid('c',(.86,.62,.22),.6),ang=1);e={tuple(sorted(q)) for f_ in F for q in zip(f_,np.roll(f_,-1))};lines('w',P[np.array(list(e))],1.5,(.05,.04,.03))
    go(v,f,x=x,y=y,spp=spp)
if __name__=='__main__':
    sm=float(sys.argv[2])
    for a in sys.argv[1].split(','):run(a,int(1600*sm),int(1000*sm),int(sys.argv[3]) if len(sys.argv)>3 else 18);print('did',a,flush=True)
