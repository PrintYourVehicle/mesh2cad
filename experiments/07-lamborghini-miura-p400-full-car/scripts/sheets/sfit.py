"""Fair refit of a small creased cage to mesh vertices (robust), edges on given curves, least change of curvature along grid lines."""
import sys;sys.path.insert(0,'.')
import json,collections,numpy as np,trimesh,scipy.sparse as sp,viz
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from fit_subd_cage import limit_operator,_cs,densify
def sub(c,keep):
    """keep the listed quads, renumber"""
    F=[c['F'][i] for i in keep];u=sorted({v for q in F for v in q});m={v:i for i,v in enumerate(u)};E={tuple(sorted((q[i],q[(i+1)%4]))) for q in F for i in range(4)}
    k=[i for i,e in enumerate(c['crease']) if tuple(sorted(e)) in E]
    pin=[(p,x) for p,x in zip(c['pins'],c['pin_xyz']) if p in m]
    return dict(name=c['name'],P=[c['P'][v] for v in u],F=[[m[v] for v in q] for q in F],crease=[[m[a] for a in c['crease'][i]] for i in k],crease_tag=[c['crease_tag'][i] for i in k],crease_s=[c['crease_s'][i] for i in k],corners=[m[v] for v in c['corners'] if v in m],pins=[m[p] for p,_ in pin],pin_xyz=[x for _,x in pin]),m
def edges(F): 
    e=collections.Counter(tuple(sorted((q[i],q[(i+1)%4]))) for q in F for i in range(4));return e
def gridlines(F,crease,mir=None):
    """maximal straight lines through valence-4 vertices; vertices where a line crosses a crease are flagged"""
    E=edges(F);nb=collections.defaultdict(set);fv=collections.defaultdict(list)
    for a,b in E: nb[a].add(b);nb[b].add(a)
    for i,q in enumerate(F):
        for v in q: fv[v].append(i)
    bnd={v for e,n in E.items() if n==1 for v in e};S=[set(q) for q in F]
    def opp(a,v):
        if v in bnd:
            if len(nb[v])!=3: return None
            be=[x for x in nb[v] if E[tuple(sorted((v,x)))]==1]
            return next((x for x in be if x!=a),None) if a in be else None
        if len(nb[v])!=4: return None
        for x in nb[v]:
            if x!=a and not any(a in S[i] and x in S[i] for i in fv[v]): return x
    seen=set();L=[]
    for e in E:
        if e in seen: continue
        l=list(e);seen.add(e)
        for _ in range(2):
            while True:
                x=opp(l[-2],l[-1])
                if x is None: break
                k=tuple(sorted((l[-1],x)))
                if k in seen: break
                seen.add(k);l.append(x)
            l=l[::-1]
        L.append(l)
    cr={tuple(sorted(e)) for e in crease};cv={v for e in cr for v in e}
    return L,cr,cv
def fit(c,V,N,A,bnds,lines=(),lam=1e8,lamf=None,iters=10,level=3,mirror=False,hold=9.,wb=60.,wl=25.,crease_w=0.,dmax=(15,10,6,5),nrm=.8,verbose=True,scale=(6,3,2,1.5),bmax=12):
    P=np.array(c['P'],float);F=c['F'];n=len(P);T,Q,C,fo=limit_operator(n,F,c['crease'],c['corners'],level,_cs(c));Tri=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]])
    I3=sp.eye(3)
    if mirror:
        mir=np.array(c['mir']);nh=[i for i in range(n) if P[i,0]>=-1e-6];ix={v:i for i,v in enumerate(nh)};r=[];s=[];v=[]
        for a in nh:
            for k in range(3):
                if mir[a]==a and k==0: continue
                r.append(3*a+k);s.append(3*ix[a]+k);v.append(1.)
                if mir[a]!=a: r.append(3*mir[a]+k);s.append(3*ix[a]+k);v.append(-1. if k==0 else 1.)
        S=sp.csr_matrix((v,(r,s)),shape=(3*n,3*len(nh)));p=P[nh].ravel().copy()
    else: S=sp.eye(3*n,format='csr');p=P.ravel().copy();nh=list(range(n))
    T3=sp.kron(T,I3,format='csr')@S;p0=p.copy()
    ec=collections.Counter(tuple(sorted(e)) for q in Q for e in zip(q,np.roll(q,-1)));be=np.array(sorted({v for e,k in ec.items() if k==1 for v in e}))
    if mirror: be=be[(T@P)[be][:,0]>-1e-6]
    bt=cKDTree(np.vstack([densify([b],1.) for b in bnds])) if len(bnds) else None
    lids=np.array(sorted({v for e in C for v in np.asarray(e).ravel()}),int) if len(C) else np.array([],int);lids=np.setdiff1d(lids,be);lt=cKDTree(densify(lines,1.)) if len(lines) else None
    GL,cr,cv=gridlines(F,c['crease']);GLm=[]
    pins=np.array(c['pins'],int);px=np.array(c['pin_xyz'],float)
    if mirror and len(pins): k=P[pins][:,0]>=-1e-6;pins=pins[k];px=px[k]
    for it in range(iters):
        X=(T3@p).reshape(-1,3);st=trimesh.Trimesh(X,Tri,process=False);cp,d,ti=trimesh.proximity.closest_point(st,V);fn=st.face_normals[ti];sd=np.einsum('ij,ij->i',V-cp,fn);ca=np.einsum('ij,ij->i',fn,N);j=min(it,3)
        ok=(d<dmax[j])&(np.abs(ca)>nrm);w=np.where(ok,1/(1+(sd/scale[j])**2),0)*np.sqrt(A)
        bc=trimesh.triangles.points_to_barycentric(st.triangles[ti],cp);tr=Tri[ti];m=len(V)
        R=sp.csr_matrix((np.concatenate([bc[:,a]*fn[:,k]*w for a in range(3) for k in range(3)]),(np.tile(np.arange(m),9),np.concatenate([3*tr[:,a]+k for a in range(3) for k in range(3)]))),shape=(m,3*len(X)))
        rows=[R@T3];rhs=[w*np.einsum('ij,ij->i',V,fn)]
        Pf=(S@p).reshape(-1,3);I=[];J=[];W=[];ne=0
        for l in GL:
            if len(l)<3: continue
            L=np.array(l);h=np.maximum(np.linalg.norm(np.diff(Pf[L],axis=0),axis=1),3);s=np.r_[0,np.cumsum(h)]
            for o in (4,3):
                for q in range(len(L)-o+1):
                    if o==3 and len(L)>3: continue
                    ids=L[q:q+o];inn=ids[1:-1];wt=1. if lamf is None else np.sqrt(lamf(Pf[ids].mean(0)))
                    if any((v in cv) and tuple(sorted((v,ids[i+2]))) not in cr and tuple(sorted((v,ids[i]))) not in cr for i,v in enumerate(inn)): wt*=crease_w
                    if wt==0: continue
                    t=s[q:q+o];f=6. if o==4 else 2.;co=np.array([f/np.prod([t[i]-t[k] for k in range(o) if k!=i]) for i in range(o)]);hm=(t[-1]-t[0])/(o-1)
                    if o==3: co*=.3/max(hm,1)
                    I+=[ne]*o;J+=ids.tolist();W+=(co*np.sqrt(lam*hm*60.)*wt).tolist();ne+=1
        if ne: G=sp.csr_matrix((W,(I,J)),shape=(ne,n));rows.append(sp.kron(G,I3,format='csr')@S);rhs.append(np.zeros(3*ne))
        def pt(ids,Y,w): 
            K=T3[np.concatenate([[3*i,3*i+1,3*i+2] for i in ids])];ww=np.repeat(w,3);rows.append(sp.diags(ww)@K);rhs.append(ww*np.asarray(Y).ravel())
        if bt: dd,bj=bt.query(X[be]);k=dd<bmax; pt(be[k],bt.data[bj[k]],np.full(k.sum(),wb/4))
        if lt and len(lids): dd,bj=lt.query(X[lids]);k=dd<6; pt(lids[k],lt.data[bj[k]],np.full(k.sum(),wl/4)) if k.any() else None
        if len(pins): pt(pins,px,np.full(len(pins),400.))
        vn=viz.vnormals(Pf,np.vstack([np.array(F)[:,[0,1,2]],np.array(F)[:,[0,2,3]]]))[nh];t1=np.cross(vn,[.13,.2,1.]);t1/=np.maximum(np.linalg.norm(t1,axis=1),1e-9)[:,None]
        for t in (t1,np.cross(vn,t1)):
            m_=len(nh);D=sp.csr_matrix((np.concatenate([t[:,k]*hold for k in range(3)]),(np.tile(np.arange(m_),3),np.concatenate([3*np.arange(m_)+k for k in range(3)]))),shape=(m_,3*m_));rows.append(D);rhs.append(D@p0)
        rows.append(sp.eye(3*len(nh))*.3);rhs.append(.3*p)
        M=sp.vstack(rows).tocsr();b=np.concatenate(rhs);p=spsolve((M.T@M).tocsc(),M.T@b)
    c=dict(c);c['P']=(S@p).reshape(-1,3).tolist()
    if mirror and False: pass
    X=(T3@p).reshape(-1,3);st=trimesh.Trimesh(X,Tri,process=False);cp,d,ti=trimesh.proximity.closest_point(st,V);ca=np.abs(np.einsum('ij,ij->i',st.face_normals[ti],N));sd=np.einsum('ij,ij->i',V-cp,st.face_normals[ti]);ok=(d<8)&(ca>nrm)
    g=np.abs(sd[ok]);st_=dict(p50=round(float(np.median(g)),2),p90=round(float(np.percentile(g,90)),2),p99=round(float(np.percentile(g,99)),2),max=round(float(g.max()),2),used=int(ok.sum()),left_out=int((~ok).sum()))
    if bt is not None: e=bt.query(X[be])[0];st_['edge_p50']=round(float(np.median(e)),2);st_['edge_max']=round(float(e.max()),2)
    if verbose: 
        print(st_)
        for i in np.argsort(-np.where(ok,np.abs(sd),0))[:8]: print('   worst',V[i].round(0).tolist(),round(float(sd[i]),1))
        for i in np.where(~ok)[0][:0]: pass
    return c,X,Q,Tri,fo,st_,V[~ok]
def poles(c):
    E=edges(c['F']);val=collections.Counter(v for e in E for v in e);b={v for e,n in E.items() if n==1 for v in e};cv={v for e in c['crease'] for v in e}
    p=[v for v in val if v not in b and val[v]!=4];return len(p),sum(v in cv for v in p)
def mesh(n):
    m=trimesh.load(f'./targets/{n}.obj',process=False,force='mesh');m.merge_vertices();return m
def vdata(m,sel=None,splitn=25):
    """vertices with one normal per smooth fan (crease vertices appear once per side)"""
    V=np.array(m.vertices);T=m.faces;N=viz.split_normals(V,T,splitn).reshape(-1,3);v=T.ravel();a=np.repeat(m.area_faces/3,3);key=np.c_[v,(N*8).round()].astype(int);u,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel()
    A=np.bincount(inv,a);NN=np.stack([np.bincount(inv,a*N[:,k]) for k in range(3)],-1);NN/=np.maximum(np.linalg.norm(NN,axis=1),1e-12)[:,None];X=V[u[:,0]];k=A>1e-3
    if sel is not None: k&=sel(X)
    return X[k],NN[k],np.clip(A[k],10,6000)
def sharp(m,deg=18,sel=None):
    a=np.degrees(m.face_adjacency_angles);e=m.face_adjacency_edges[a>deg];S=np.array(m.vertices)[e];return [s for s in S if sel is None or sel(s.mean(0))]
def bsegs(m,sel=None):
    e=m.edges_sorted;u,c=np.unique(e,axis=0,return_counts=True);S=np.array(m.vertices)[u[c==1]];return [s for s in S if sel is None or sel(s.mean(0))]
