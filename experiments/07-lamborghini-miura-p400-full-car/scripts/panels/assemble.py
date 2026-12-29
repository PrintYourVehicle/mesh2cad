"""Join the trimmed skins and the plain-grid sheets into the finished panels: out/panels/<name>.step + .npz (mesh with exact normals)."""
import os,sys,json,numpy as np,cut,loops3,nurbs,secnurbs as Q,skinlib as S,uvtrim as U,details as DT
from shapely.geometry import Polygon,LineString
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
from OCP.Interface import Interface_Static
os.makedirs('out/panels',exist_ok=True)
skin=lambda n:cut.faces(loops3.read(f'out/{n}_skin.brep'))
class Net(U.Face):
    pass
def sheet(n,join=()):
    """faces of a plain-grid cage; their edges are split where the neighbouring faces `join` have vertices"""
    c=Q.load(n);o=[];U.SPLIT.clear();U.SPLIT.extend(verts(join));NT=lay(Q.nets(c),join)
    if n=='rear_face': NT=close(NT,join)
    for W in NT: F=Q.face(W);d=F.dom;U.SPLIT.extend(F.ev(np.array([(d[0],d[2]),(d[1],d[2]),(d[1],d[3]),(d[0],d[3])])))
    for W in NT:
        F=Q.face(W);d=F.dom;B=[(d[0],d[2]),(d[1],d[2]),(d[1],d[3]),(d[0],d[3])];F.nsign=1
        o.append((W,U.cad(F,Polygon(B),{('edge',i):[LineString([B[i],B[(i+1)%4]])] for i in range(4)})))
    U.SPLIT.clear();return o
def edgepts(fs,h=.25):
    from OCP.TopAbs import TopAbs_EDGE
    from OCP.TopExp import TopExp_Explorer
    from OCP.BRepAdaptor import BRepAdaptor_Curve
    o=[]
    for f in fs:
        e=TopExp_Explorer(f,TopAbs_EDGE)
        while e.More():
            c=BRepAdaptor_Curve((getattr(cut.TopoDS,'Edge_s',None) or cut.TopoDS.Edge)(e.Current()));t=np.linspace(c.FirstParameter(),c.LastParameter(),60);p=lambda t:np.array([[q.X(),q.Y(),q.Z()] for q in map(c.Value,t)]);L=np.linalg.norm(np.diff(p(t),axis=0),axis=1).sum()
            o.append(p(np.linspace(t[0],t[-1],int(L/h)+2)));e.Next()
    return np.vstack(o)
def lay(NT,join):
    """a single patch ('irr') whose edge ends on the neighbour's edge but bows off it by up to 1 mm: lay that edge on the neighbour, fading out across the patch"""
    if not join or not any(isinstance(W,tuple) for W in NT): return NT
    from scipy.spatial import cKDTree
    k=cKDTree(edgepts(join));o=[]
    for W in NT:
        if isinstance(W,tuple):
            G=np.array(W[1],float);n=len(G);w=np.linspace(0,1,n)
            for a,r in ((0,0),(0,-1),(1,0),(1,-1)):
                E=np.take(G,r,a);d,i=k.query(E)
                if d[[0,-1]].max()<.15 and .15<d.max()<1:
                    off=k.data[i]-E;off[[0,-1]]=0;v=w if r else 1-w;G=G+(v[:,None,None]*off[None] if a==0 else v[None,:,None]*off[:,None]);print('  patch edge laid on its neighbour, was off',d.max().round(2),'at',E[n//2].round())
            W=('irr',G)
        o.append(W)
    return o
def halve(W,ax):
    """the same uniform cubic net with every span cut in two along ax (exact)"""
    W=np.moveaxis(W,ax,0);n=len(W);O=np.empty((2*n-3,)+W.shape[1:]);O[0::2]=(W[:-1]+W[1:])/2;O[1::2]=(W[:-2]+6*W[1:-1]+W[2:])/8;return np.moveaxis(O,0,ax)
def snap(W,sides,tree,reach):
    """move the named edges (axis, end) of a net with ghost rows onto the curve points in `tree`: fully where they start closer than `reach`, fading to
    nothing at twice that; the three control rows that carry the edge move together, the next two fade out"""
    goal={}
    for it in range(15):
        worst=0
        for ax,end in sides:
            V=np.moveaxis(W,ax,0);V=V[::-1] if end else V;n=V.shape[1];E=(V[0]+4*V[1]+V[2])/6;t=np.linspace(0,n-3,(n-3)*8+1);k=np.minimum(t.astype(int),n-4);u=t-k
            B=np.zeros((len(t),n));r=np.arange(len(t))
            for j,b in enumerate(((1-u)**3/6,(3*u**3-6*u**2+4)/6,(-3*u**3+3*u**2+3*u+1)/6,u**3/6)): B[r,k+j]=b
            P=B@E
            if (ax,end) not in goal: goal[ax,end]=np.clip(2-tree.query(P)[0]/reach,0,1),P
            w,P0=goal[ax,end];q=tree.data[tree.query(P)[1]];R=w[:,None]*(q-P)+((w>0)&(w<1))[:,None]*(1-w)[:,None]*(P0-P);worst=max(worst,np.linalg.norm(R[w==1],axis=1).max() if (w==1).any() else 0)
            x=np.linalg.lstsq(np.vstack([B,1e-3*np.eye(n)]),np.vstack([R,np.zeros((n,3))]),rcond=None)[0]
            for q,z in enumerate((1,1,1,.6,.2)):
                if q<len(V): V[q]+=z*x                      # V is a view of W
    return W,worst
def tip(W,out):
    """the bevel narrows to nothing at one end; its inner edge ran 0.4 mm past that corner and folded back. End both long edges in the same point"""
    P=lambda a,b:np.einsum('i,j,ijk->k',[1/6,4/6,1/6],[1/6,4/6,1/6],(W[::-1] if a else W)[:3,::-1][:, :3] if b else (W[::-1] if a else W)[:3,:3])
    a=int(np.linalg.norm(P(1,0)-P(1,1))<np.linalg.norm(P(0,0)-P(0,1)));D=P(a,out)-P(a,1-out);V=W[::-1] if a else W;m=V.shape[1];w=np.clip((np.arange(m)-1)/(m-3),0,1);w=w if out==0 else 1-w
    # w is 1 on the inner edge and 0 on the outer one
    for q,z in enumerate((1,1,1,.8,.6,.4,.2)): V[q]+=z*w[:,None]*D
    print('  bevel tip closed, was',np.linalg.norm(D).round(2),'now',np.linalg.norm(P(a,out)-P(a,1-out)).round(4));return W
def close(NT,join):
    """rear face: the bevel's outer edge is fitted to the skin's edge, then the flat face is fitted to the bevel's inner edge. (The flat face has a corner
    where the bevel runs through smoothly: they were up to 2.2 mm apart, a slit that opened at the outline.)"""
    from scipy.spatial import cKDTree
    NT=list(NT);bev=[i for i,W in enumerate(NT) if not isinstance(W,tuple) and W.shape[1]==7 and W.shape[0]==15];big=[i for i,W in enumerate(NT) if not isinstance(W,tuple) and W.shape[0]>20 and W.shape[1]>8]
    assert len(bev)==2 and len(big)==1
    sk=cKDTree(edgepts(join,.05));inner=[]
    for i in bev:
        W=halve(halve(NT[i],0),0);t=np.linspace(0,1,12000);row=lambda W,e:(lambda F:F.ev(np.c_[F.dom[0]+(F.dom[1]-F.dom[0])*t,0*t+F.dom[2+e]]))(Q.face(W))
        out=int(np.median(sk.query(row(W,1))[0])<np.median(sk.query(row(W,0))[0]))      # which long edge is the outer one
        W,w=snap(W,[(1,out)],sk,RE);W=tip(W,out);NT[i]=W;inner.append(row(W,1-out));print('  bevel to skin: worst',round(w,3))
    W=halve(halve(NT[big[0]],0),1);W=halve(W,1);NT[big[0]],w=snap(W,[(0,0),(0,1),(1,0)],cKDTree(np.vstack(inner)),3.);print('  flat face to bevel: worst',round(w,3));return NT
def verts(fs):
    from OCP.TopAbs import TopAbs_VERTEX
    from OCP.TopExp import TopExp_Explorer
    o=[]
    for f in fs:
        e=TopExp_Explorer(f,TopAbs_VERTEX)
        while e.More(): v=e.Current();p=(getattr(cut.BRep_Tool,'Pnt_s',None) or cut.BRep_Tool.Pnt)((getattr(cut.TopoDS,'Vertex_s',None) or cut.TopoDS.Vertex)(v));o.append((p.X(),p.Y(),p.Z()));e.Next()
    return [np.array(p) for p in sorted({tuple(np.round(p,3)) for p in o})]
def orient(fs,sg=None): return fs
def rear_face(join):
    """the tail-light openings are cut in the big face"""
    o=[];T=S.load('taillight')[0];U.NEAR[0]=.25
    for W,f in sheet('rear_face',join):
        F=Q.face(W);cs={'tl':np.vstack([T,T[:1]]),'tl~':np.vstack([T,T[:1]])*[-1,1,1]};uv,r=F.inv(cs['tl'])
        if r.max()<4 and F.C.shape[0]>12 and F.C.shape[1]>5:
            d=F.dom;H=[Polygon(F.inv(cs[k])[0]) for k in cs];P=Polygon([(d[0],d[2]),(d[1],d[2]),(d[1],d[3]),(d[0],d[3])],[list(h.exterior.coords) for h in H]);B=[(d[0],d[2]),(d[1],d[2]),(d[1],d[3]),(d[0],d[3])]
            L={('edge',i):[LineString([B[i],B[(i+1)%4]])] for i in range(4)};L.update({k:[LineString(h.exterior.coords)] for k,h in zip(cs,H)});F.nsign=1;print('  tail lights cut, outline off the face',r.max().round(2));o.append(U.cad(F,P,L))
        else: o.append(f)
    U.NEAR[0]=.05
    return o
joined=lambda fs,n:fs+[f for _,f in sheet(n,fs)]
RE=float(os.environ.get("RE","2"))
P={'front_clam':(lambda:skin('front_clam'),.1),
   'door_left':(lambda:joined(skin('door_left'),'door_frame'),.1),
   'cabin':(lambda:joined(skin('quarter_left')+[DT.mirror(f) for f in skin('quarter_left')],'cabin_main'),.6),
   'rear_clam':(lambda:(lambda a:a+rear_face(a))(joined(skin('rear_clam'),'rear_frame')),.3),
   'tail_panel':(lambda:[f for _,f in sheet('tail_panel')],.05),
   'sill_left':(lambda:[f for _,f in sheet('sill_left')],.12)}
def step(sh,f):
    getattr(Interface_Static,'SetCVal_s',getattr(Interface_Static,'SetCVal',None))('write.step.unit','MM');w=STEPControl_Writer();w.Transfer(sh,STEPControl_AsIs);w.Write(f)
def outward(sh,n):
    """every shell turned so that its normals point out of the car (vote against the game mesh)"""
    import trimesh
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_SHELL,TopAbs_FACE
    from OCP.TopoDS import TopoDS_Compound
    from OCP.BRep import BRep_Builder
    m=trimesh.load('targets/%s.obj'%({'front_clam':'front_clam_sym'}.get(n,n)),process=False,force='mesh');b=BRep_Builder();C=TopoDS_Compound();b.MakeCompound(C);out=[]
    def vote(s):
        V,T,K,N=cut.tess(s,nrm=True);w=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1);c=V[T].mean(1);_,d,t=trimesh.proximity.closest_point(m,c);g=(m.face_normals[t]*N[T].mean(1)).sum(1);return float((g*w*(d<6)*(abs(g)>.8)).sum()/w.sum())
    def add(s):
        q=vote(s);out.append(round(q,2));b.Add(C,s if q>0 else s.Reversed())
    e=TopExp_Explorer(sh,TopAbs_SHELL)
    while e.More(): add(e.Current());e.Next()
    e=TopExp_Explorer(sh,TopAbs_FACE,TopAbs_SHELL)
    while e.More(): add(e.Current());e.Next()
    print('   shells, outward vote',out);return C
def save(n,sh):
    V,T,K,N=cut.tess(sh,.12,.09,nrm=True);np.savez(f'out/panels/{n}.npz',X=V,Tri=T,K=K,N=N[T]);step(sh,f'out/panels/{n}.step');(getattr(cut.BRepTools,'Write_s',None) or cut.BRepTools.Write)(sh,f'out/panels/{n}.brep')
if __name__=='__main__':
    for n in sys.argv[1:] or P:
        f,tol=P[n];fs=f();sh,fr,mu=cut.sew(fs,tol);sh=outward(sh,n);L=loops3.loops(sh);print(n,len(cut.faces(sh)),'faces | loops',len(L),'multiple',mu,'valid',BRepCheck_Analyzer(sh).IsValid());print('') if 0 else None;[print('    ',*l) for l in sorted(L,key=lambda l:-l[1]) if l[1]<400 or not l[0]]
        save(n,sh)
        if n.endswith('_left'): save(n.replace('_left','_right'),DT.mirror(sh))
