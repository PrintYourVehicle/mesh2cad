"""Fair fit: robust pull of the limit surface to mesh vertices (which sit on the intended surface) + weak facets, with bending
fairness along the cage strands. Point layout held tangentially."""
from src import *
from itk import _cp
def strands(F,cr,nb_break=()):
    nbf=collections.defaultdict(set);ef=collections.defaultdict(list)
    for i,q in enumerate(F):
        for a,b in zip(q,q[1:]+q[:1]):nbf[a].add(b);nbf[b].add(a);ef[frozenset((a,b))].append(i)
    fs=[set(q) for q in F];out=[]
    for v,n in nbf.items():
        if len(n)!=4 or any(len(ef[frozenset((v,w))])!=2 for w in n):continue
        n=list(n);a=n[0];op=[w for w in n[1:] if not any({v,a,w}<=f for f in fs if v in f)]
        if len(op)!=1:continue
        o=op[0];r=[w for w in n if w not in(a,o)]
        for x,y,c in((a,o,r),(r[0],r[1],[a,o])):
            # do not bend-penalise across a crease line
            if all(tuple(sorted((v,w))) in cr for w in c):continue
            out.append((x,v,y))
    return out
def ffit(c,target,skipfaces=(),sym=None,iters=12,lam=.02,lam3=.02,hold=.5,facet=.15,lines={},pinw={},level=3,verbose=True,rob=1.0,skipv=None):
    d=c.json();P=np.array(d['P'],float);P0=P.copy();nv=len(P);F=d['F']
    X,Tri,T,C,Q,root=limit(d,level);sk=set(skipfaces);ok=np.array([root[i%len(Q)] not in sk for i in range(len(Tri))]);T=T.tocsr()
    org=FS.limit_operator(nv,F,d['crease'],d['corners'],level,FS._cs(d)) and FS.limit_operator.origin
    tg={}
    for e,o in zip(C,org):tg.setdefault(d['crease_tag'][o],set()).update(map(int,e))
    lt={k:(np.array(sorted(tg[k])),cKDTree(FS.densify(v,.5))) for k,v in lines.items()}
    V=target.vertices if skipv is None else target.vertices[~skipv]
    st=strands(F,c.cr);r=np.arange(len(st));a,b,e=np.array(st).T
    Pn=P0;la=np.linalg.norm(Pn[a]-Pn[b],axis=1);lb=np.linalg.norm(Pn[e]-Pn[b],axis=1);h=(la+lb)/2
    # non-uniform second difference, scaled to mm
    D2=sp.csr_matrix((np.r_[h/la,h/lb,-h/la-h/lb],(np.r_[r,r,r],np.r_[a,e,b])),shape=(len(st),nv))
    bw=1/(1+np.linalg.norm(D2@P0,axis=1)/6);D2=sp.diags(bw)@D2 if 0 else D2
    key={(x,v):i for i,(x,v,y) in enumerate(st)};key.update({(y,v):i for i,(x,v,y) in enumerate(st)});R=[]
    for i,(x,v,y) in enumerate(st):
        for w in(x,y):
            j=key.get((v,w))
            if j is not None and j>i:R.append((i,j))
    R=np.array(R);D3=sp.csr_matrix((np.r_[np.ones(len(R)),-np.ones(len(R))],(np.r_[np.arange(len(R))]*2 if 0 else np.r_[np.arange(len(R)),np.arange(len(R))],np.r_[R[:,0],R[:,1]])),shape=(len(R),len(st)))@D2;D3=sp.diags(np.minimum(bw[R[:,0]],bw[R[:,1]]))@D3;D2=sp.diags(bw)@D2
    if sym is not None:
        M=P0.copy();M[:,0]=2*sym-M[:,0];dd,mir=cKDTree(P0).query(M);assert dd.max()<.5,dd.max()
    I3=sp.eye(3);k3=lambda A:sp.kron(A,I3,format='csr')
    N0=trimesh.Trimesh(X,Tri,process=False).vertex_normals[:nv]
    def plane(R,N,Y,w):
        R=R.tocoo();return sp.csr_matrix((np.concatenate([R.data*N[R.row,k]*w[R.row] for k in range(3)]),(np.tile(R.row,3),np.concatenate([R.col*3+k for k in range(3)]))),shape=(R.shape[0],3*nv)),w*(N*Y).sum(1)
    used=np.unique(Tri[ok]);sel=used
    for it in range(iters):
        rb=max(rob,8*.65**it);X=T@P;S=trimesh.Trimesh(X,Tri[ok],process=False);Bl=[]
        cp,ds,ti=_cp(S,V);bc=trimesh.triangles.points_to_barycentric(S.triangles[ti],cp);rr=np.repeat(np.arange(len(V)),3)
        Rm=sp.csr_matrix((bc.ravel(),(rr,np.arange(len(rr)))),shape=(len(V),len(rr)))@T[S.faces[ti].ravel()]
        N=S.face_normals[ti];sd=((V-cp)*N).sum(1);w=1/(1+(sd/rb)**2)**.5;w[ds>15]=0;Bl.append(plane(Rm,N,V,w))
        cp,dt,ti=_cp(target,X[sel]);w=facet/(1+(dt/rb)**2)**.5*(dt<15);Bl.append(plane(T[sel],target.face_normals[ti],cp,w))
        for k,(ids,t) in lt.items():
            _,j=t.query(X[ids]);Bl.append((k3(T[ids])*1.5,(t.data[j]*1.5).ravel()))
        Bl.append((k3(D2)*lam,np.zeros(3*len(st))));Bl.append((k3(D3)*lam3,np.zeros(3*D3.shape[0])))
        hw=np.full(nv,hold)
        for v in range(nv):
            pass
        E1=np.cross(N0,[1,0,.3]);E1/=np.linalg.norm(E1,axis=1)[:,None]+1e-12;E2=np.cross(N0,E1)
        for E in(E1,E2):Bl.append(plane(sp.identity(nv,format='csr'),E,P0,hw))
        if pinw:
            i=np.array(list(pinw));w=np.array([pinw[k] for k in i]);J=sp.csr_matrix((w,(np.arange(len(i)),i)),shape=(len(i),nv));Bl.append((k3(J),(P0[i]*w[:,None]).ravel()))
        A=sp.vstack([x[0] for x in Bl]).tocsr();y=np.concatenate([x[1] for x in Bl]);P=spsolve((A.T@A+1e-9*sp.eye(3*nv)).tocsc(),A.T@y).reshape(-1,3)
        if sym is not None:
            M=P[mir].copy();M[:,0]=2*sym-M[:,0];P=(P+M)/2
    if verbose:print('verts->surf p50 %.2f p95 %.2f p99 %.2f max %.2f | surf->mesh p99 %.2f'%(*np.percentile(ds[ds<15],[50,95,99,100]),np.percentile(dt[dt<15],99)))
    o=Cage.of(dict(d,P=P.tolist()));return o
