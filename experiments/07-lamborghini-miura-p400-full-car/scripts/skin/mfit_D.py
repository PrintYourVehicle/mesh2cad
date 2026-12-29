"""Fair fit of the skin cage: game-mesh VERTICES only (never the flat facets), robust weights, and minimum change of curvature
along every grid line. usage: mfit.py in.json out.json [lambda] [iters]"""
import sys,json,numpy as np,trimesh,scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
import viz
from fit_subd_cage import limit_operator
def bnd_pts(m,keep=lambda X:np.ones(len(X),bool),step=2.):
    e=m.edges_sorted;u,c=np.unique(e,axis=0,return_counts=True);b=m.vertices[u[c==1]];o=[]
    for p,q in b: 
        if keep(np.array([(p+q)/2]))[0]: o.append(np.linspace(p,q,max(2,int(np.linalg.norm(q-p)/step)+1)))
    return np.vstack(o)
def data():
    V=[];N=[];A=[];TAG=[]
    for i,(n,rules) in enumerate(dict(
        front_clam_sym=[(lambda X:(X[:,0]>440)&(X[:,1]<-1560)&(X[:,1]>-2060)&(X[:,2]>330),27),(lambda X:(X[:,0]<440)&(X[:,1]<-1400)&(X[:,1]>-1760)&(X[:,2]>440),24),
                        (lambda X:(X[:,0]>780)&(X[:,1]>-1600)&(X[:,1]<-820),30),(lambda X:(X[:,1]<-1960)&(X[:,2]<210)&(X[:,2]>100),4)],
        door_left=[(lambda X:X[:,2]>640,60)],cabin=[(lambda X:X[:,2]>1e9,0)],rear_clam=[(lambda X:(X[:,0]>780)&(X[:,1]>900)&(X[:,1]<1700),34),(lambda X:(X[:,1]>2000)&(X[:,2]>160),9)]).items()):
        m=trimesh.load(f'targets/{n}.obj',process=False,force='mesh');m.merge_vertices();X=np.array(m.vertices)
        a=np.zeros(len(X));np.add.at(a,m.faces.ravel(),np.repeat(m.area_faces/3,3));ok=(X[:,0]>-1)&(a>0)
        for sel,r in rules:
            if r: 
                try:B=bnd_pts(m,sel)
                except ValueError: continue
                ok&=cKDTree(B).query(X)[0]>r
        if i==0: ok&=~((X[:,0]<12.5)&(X[:,1]>-1920)&(X[:,1]<-735))
        if n=='door_left': ok&=X[:,2]<618
        if n=='cabin': ok&=((X[:,1]>560)&(X[:,0]>600)&(X[:,2]<890))
        # smooth area weight: isolated big-triangle vertices carry more area, but never dominate
        V.append(X[ok]);N.append(np.array(m.vertex_normals)[ok]);A.append(np.clip(a[ok],20,9000));TAG.append(np.full(ok.sum(),i))
    return np.vstack(V),np.vstack(N),np.concatenate(A),np.concatenate(TAG)
def main(inp,outp,lam=3e8,iters=8,level=3,crest=.02,extra=None):
    c=json.load(open(inp));P=np.array(c['P']);F=c['F'];nh=c['half'];mir=np.array(c['mir']);n=len(P);on=mir[:nh]==np.arange(nh)
    # half dof -> full
    r=[];cc_=[];v=[]
    for i in range(nh):
        for k in range(3):
            if k==0 and on[i]: continue
            r.append(3*i+k);cc_.append(3*i+k);v.append(1.)
            if not on[i]: r.append(3*mir[i]+k);cc_.append(3*i+k);v.append(-1. if k==0 else 1.)
    S=sp.csr_matrix((v,(r,cc_)),shape=(3*n,3*nh))
    T,Q,_,fo=limit_operator(n,F,[],[],level);half_f=fo<len(F)//2;Q=Q[half_f];fo=fo[half_f];Tri=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]])
    T3S=(sp.kron(T,sp.eye(3),format='csr')@S).tocsr()
    V,N,A,TAG=data();print('data',len(V))
    key={tuple(k):i for i,k in enumerate(map(tuple,c['keys']))};iD,iR,iA,iDoor,NU=c['iD'],c['iR'],c['iA'],c['iDoor'],c['NU']
    lines=[]
    for a,b,l in c['lines']:
        if a=='v' : l=[int(mir[q]) for q in l[2:0:-1]]+l
        if a in('u',) and c['keys'][l[0]][0]=='h' and c['keys'][l[0]][1]==0 and iR<=b<=iA: l=[int(mir[q]) for q in l[2:0:-1]]+l
        if a=='u' and c['keys'][l[-1]][0]=='e': l=l+[int(mir[q]) for q in l[-2:-4:-1]]
        if a=='e': pass
        lines.append((a,b,l))
    bj=lambda q:(c['keys'][q][2] if c['keys'][q][0]=='b' else None) if q<nh else None
    p=P[:nh].ravel().copy();p0=p.copy()
    b0=[key[('b',k,0)] for k in range(NU)]
    for it in range(iters):
        X=(T3S@p).reshape(-1,3);st=trimesh.Trimesh(X,Tri,process=False)
        cp,d,ti=trimesh.proximity.closest_point(st,V);fn=st.face_normals[ti];sd=np.einsum('ij,ij->i',V-cp,fn);ca=np.abs(np.einsum('ij,ij->i',fn,N))
        lim=[40,20,12,8][min(it,3)];ok=(d<lim)&(ca>.8);w=np.where(ok,1/(1+(sd/([20,8,4,2.5][min(it,3)]))**2),0)*np.sqrt(A)
        bc=trimesh.triangles.points_to_barycentric(st.triangles[ti],cp);tr=Tri[ti]
        m=len(V);R=sp.csr_matrix((np.concatenate([bc[:,j]*fn[:,k]*w for j in range(3) for k in range(3)]),(np.tile(np.arange(m),9),np.concatenate([3*tr[:,j]+k for j in range(3) for k in range(3)]))),shape=(m,3*len(X)))
        rows=[R@T3S];rhs=[w*np.einsum('ij,ij->i',V,fn)]
        # fairness: third derivative by divided differences on the current spacing
        Pf=(S@p).reshape(-1,3);I=[];J=[];W=[];ne=0
        for a,b,l in lines:
            L=np.array(l);h=np.linalg.norm(np.diff(Pf[L],axis=0),axis=1);h=np.maximum(h,3);s=np.r_[0,np.cumsum(h)]
            for q in range(len(L)-3):
                t=s[q:q+4];co=np.array([6/np.prod([t[i]-t[j] for j in range(4) if j!=i]) for i in range(4)])
                len_=(t[3]-t[0])/3;ym=Pf[L[q:q+4]].mean(0);zf=1.
                if ym[1]<-1750 and abs(ym[0])>380: zf=.5 if ym[2]>300 else .06
                elif ym[1]<-1950: zf=.3
                if ym[1]>1990: zf=.02 if ym[2]<520 else .06
                if a in('u',) and b<=iA and -1700<ym[1]<-600 and ym[2]>480 : zf*=.32
                wt=np.sqrt(lam*zf*len_*90.)
                if a=='u':
                    js=[bj(x) for x in L[q:q+4]];z=[x for x in js if x is not None and -1<=x<=2]
                    if len(z)>=(3 if ym[1]<-1500 and abs(ym[0])>250 else 2): wt*=crest
                I+=[ne]*4;J+=L[q:q+4].tolist();W+=(co*wt).tolist();ne+=1
        G=sp.csr_matrix((W,(I,J)),shape=(ne,n));rows.append(sp.kron(G,sp.eye(3),format='csr')@S);rhs.append(np.zeros(3*ne))
        # hold: no sliding inside the surface; body line held on its curve across
        vn=viz.vnormals(Pf,np.vstack([np.array(F)[:,[0,1,2]],np.array(F)[:,[0,2,3]]]))[:nh]
        t1=np.cross(vn,[0,0,1.]);t1/=np.maximum(np.linalg.norm(t1,axis=1),1e-9)[:,None];t2=np.cross(vn,t1);wh=np.full(nh,9.);wh[b0]=60
        for t in (t1,t2):
            D=sp.csr_matrix((np.concatenate([t[:,k]*wh for k in range(3)]),(np.tile(np.arange(nh),3),np.concatenate([3*np.arange(nh)+k for k in range(3)]))),shape=(nh,3*nh));rows.append(D);rhs.append(D@p0)
        rows.append(sp.eye(3*nh)*.05);rhs.append(.05*p)
        M=sp.vstack(rows).tocsr();b=np.concatenate(rhs);p=spsolve((M.T@M).tocsc(),M.T@b)
        p.reshape(-1,3)[on,0]=0
        g=np.abs(sd[ok]);print(it,f'used {ok.sum()}  p50 {np.median(g):.2f} p90 {np.percentile(g,90):.2f} p99 {np.percentile(g,99):.2f} max {g.max():.1f}',flush=True)
    c['P']=(S@p).reshape(-1,3).tolist();json.dump(c,open(outp,'w'))
    X=(T3S@p).reshape(-1,3);st=trimesh.Trimesh(X,Tri,process=False);cp,d,ti=trimesh.proximity.closest_point(st,V);fn=st.face_normals[ti];sd=np.einsum('ij,ij->i',V-cp,fn);ok=(d<8)&(np.abs(np.einsum('ij,ij->i',fn,N))>.8)
    np.savez(outp.replace('.json','_dev.npz'),V=V,sd=sd,ok=ok,tag=TAG,X=X,Tri=Tri,Q=Q,fo=fo)
    for i,nm in enumerate(('front clam','door','cabin','rear clam')):
        g=np.abs(sd[ok&(TAG==i)]);print(nm,f'p50 {np.median(g):.2f} p90 {np.percentile(g,90):.2f} p99 {np.percentile(g,99):.2f}  left out {(~ok&(TAG==i)).sum()}/{(TAG==i).sum()}')
    return c
if __name__=='__main__':
    main(sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 3e8,int(sys.argv[4]) if len(sys.argv)>4 else 8)
