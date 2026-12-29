"""Fair least-squares fit of small grid sheets: mesh vertices (robust, point to plane) + edge curves + minimum change of curvature."""
import sys;sys.path.insert(0,'.')
import numpy as np,trimesh,scipy.sparse as sp,json
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
import viz
from fit_subd_cage import limit_operator
import viz
from skinlib import dens
class Sheet:
    def __init__(s,name,G,mirror=None):            # G: (nu,nv,3) grid; mirror: 'u0' when the line u=0 lies on x=0
        s.name=name;s.G=np.array(G,float);s.nu,s.nv=s.G.shape[:2];s.mir=mirror;s.curve=[];s.fix={};s.corner=set();s.crease=[]
    def pull(s,axis,k,curve,w=30.): s.curve.append((axis,k,dens(curve,.5),w))   # line k ('u' or 'v') follows a polyline
    def full(s):
        """indices of the full (mirrored) sheet: list of u rows, negative = mirrored"""
        return list(range(-(s.nu-1),s.nu)) if s.mir else list(range(s.nu))
    def cage(s):
        U=s.full();m=len(U);idx=lambda a,j:a*s.nv+j;P=[];hv=[];sg=[]
        for u in U:
            for j in range(s.nv): P.append(s.G[abs(u),j]*([-1,1,1] if u<0 else 1));hv.append(abs(u)*s.nv+j);sg.append(-1 if u<0 else 1)
        F=[[idx(a,j),idx(a+1,j),idx(a+1,j+1),idx(a,j+1)] for a in range(m-1) for j in range(s.nv-1)]
        o=U.index(0) if s.mir else 0;cr=[];cs=[]
        for ax,k,sh in s.crease:
            if ax=='v': e=[[idx(a,k),idx(a+1,k)] for a in range(m-1)]
            else: e=[[idx(o+q,j),idx(o+q,j+1)] for q in ({k,-k} if s.mir else {k}) for j in range(s.nv-1)]
            cr+=e;cs+=[sh]*len(e)
        co=[idx(o+q,j) for u,j in s.corner for q in ({u,-u} if s.mir else {u})]
        return np.array(P),F,cr,cs,co,np.array(hv),np.array(sg),U
    def fit(s,V,N,lam=3e7,iters=6,lim=8.,wd=1.,smooth_v=1.,verbose=True,hold=.3):
        P,F,cr,cs,co,hv,sg,U=s.cage();n=len(P);nh=s.nu*s.nv
        T,Q,C,fo=limit_operator(n,F,cr,co,4,[np.inf if x>=10 else x for x in cs]) ;Tri=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]])
        R=sp.csr_matrix((np.concatenate([sg,np.ones(2*n)]),(np.concatenate([3*np.arange(n)+k for k in range(3)]),np.concatenate([3*hv+k for k in range(3)]))),shape=(3*n,3*nh))
        A=(sp.kron(T,sp.eye(3))@R).tocsr();p=s.G.reshape(-1,3).ravel().copy();p0=p.copy();m=len(U);o=U.index(0) if s.mir else 0
        on=np.arange(s.nv) if s.mir else np.array([],int)
        # which limit points belong to a pulled line: weights of T concentrated -> use the cage line's own curve operator
        rowsC=[]
        for ax,k,D,w in s.curve:
            line=[(u,k) for u in range(s.nu)] if ax=='v' else [(k,j) for j in range(s.nv)]
            # uniform cubic B-spline with reflected ends and corners = the subdivision edge curve
            pcs=[0]+[i for i,q in enumerate(line) if 0<i<len(line)-1 and q in s.corner]+[len(line)-1];RR=[]
            for a,b in zip(pcs[:-1],pcs[1:]):
                L=[line[i][0]*s.nv+line[i][1] for i in range(a,b+1)];nn=len(L);mirror0=s.mir and ax=='v' and a==0 and line[0] not in s.corner
                for i in range(nn-1):
                    for t in np.linspace(0,1,9):
                        B=np.array([(1-t)**3,3*t**3-6*t*t+4,-3*t**3+3*t*t+3*t+1,t**3])/6;r={}
                        for q,bq in zip(range(i-1,i+3),B):
                            if q<0:
                                if mirror0: r.setdefault(('m',L[1]),0);r[('m',L[1])]+=bq
                                else: r[L[0]]=r.get(L[0],0)+2*bq;r[L[1]]=r.get(L[1],0)-bq
                            elif q>=nn: r[L[-1]]=r.get(L[-1],0)+2*bq;r[L[-2]]=r.get(L[-2],0)-bq
                            else: r[L[q]]=r.get(L[q],0)+bq
                        RR.append(r)
            I=[];J=[];W=[]
            for i,r in enumerate(RR):
                for q,b in r.items():
                    mm=isinstance(q,tuple);q=q[1] if mm else q
                    for c in range(3): I.append(3*i+c);J.append(3*q+c);W.append(-b if mm and c==0 else b)
            rowsC.append((sp.csr_matrix((W,(I,J)),shape=(3*len(RR),3*nh)),cKDTree(D),D,w))
        lines=[[a*s.nv+j for a in range(m)] for j in range(s.nv)];lines2=[[a*s.nv+j for j in range(s.nv)] for a in range(m)]
        brk={(ax,k) for ax,k,_ in s.crease}
        for it in range(iters):
            X=(A@p).reshape(-1,3);rows=[];rhs=[]
            if len(V):
                st=trimesh.Trimesh(X,Tri,process=False);cp,d,ti=trimesh.proximity.closest_point(st,V);fn=st.face_normals[ti];sd=np.einsum('ij,ij->i',V-cp,fn)
                ok=(d<max(lim,25-6*it))&(np.abs(np.einsum('ij,ij->i',fn,N))>.75);w=np.where(ok,1/(1+(sd/(2.5 if it>1 else 10))**2),0)*wd*10
                bc=trimesh.triangles.points_to_barycentric(st.triangles[ti],cp);tr=Tri[ti];q=len(V)
                M=sp.csr_matrix((np.concatenate([bc[:,j]*fn[:,k]*w for j in range(3) for k in range(3)]),(np.tile(np.arange(q),9),np.concatenate([3*tr[:,j]+k for j in range(3) for k in range(3)]))),shape=(q,3*len(X)))
                rows.append(M@A);rhs.append(w*np.einsum('ij,ij->i',V,fn))
            for M,tree,D,w in rowsC:
                Y=(M@p).reshape(-1,3);t=D[tree.query(Y)[1]];rows.append(M*w);rhs.append(w*t.ravel())
            Pf=(R@p).reshape(-1,3);I=[];J=[];W=[];ne=0
            for fam,scale,ax in ((lines,1.,'u'),(lines2,smooth_v,'v')):
                for L in fam:
                    h=np.maximum(np.linalg.norm(np.diff(Pf[L],axis=0),axis=1),3);c=np.r_[0,np.cumsum(h)]
                    for o3 in ((4,3) if len(L)>=4 else (3,)):
                        for i in range(len(L)-o3+1):
                            if any((ax,abs(U[i+k]) if ax=='u' else i+k) in brk for k in range(1,o3-1)): continue
                            t=c[i:i+o3];cf=np.array([np.prod(range(1,o3))/np.prod([t[a]-t[b] for b in range(o3) if b!=a]) for a in range(o3)])
                            wt=np.sqrt(lam*scale*(t[-1]-t[0])/(o3-1))*(1. if o3==4 else 2e-5*1e2 if len(L)>=4 else 6e-3)
                            if o3==3: wt=np.sqrt((t[-1]-t[0])/2)*(3 if len(L)>=4 else 30)*np.sqrt(scale)
                            I+=[ne]*o3;J+=[L[i+k] for k in range(o3)];W+=(cf*wt).tolist();ne+=1
            if ne: rows.append(sp.kron(sp.csr_matrix((W,(I,J)),shape=(ne,n)),sp.eye(3))@R);rhs.append(np.zeros(3*ne))
            rows.append(sp.eye(3*nh)*hold);rhs.append(hold*p0)
            fx=[(u*s.nv+j,x) for (u,j),x in s.fix.items()]
            if fx: rows.append(sp.csr_matrix((np.full(3*len(fx),1e4),(np.arange(3*len(fx)),np.concatenate([3*i+np.arange(3) for i,_ in fx]))),shape=(3*len(fx),3*nh)));rhs.append(1e4*np.concatenate([x for _,x in fx]))
            if len(on): rows.append(sp.csr_matrix((np.full(len(on),1e4),(np.arange(len(on)),3*on)),shape=(len(on),3*nh)));rhs.append(np.zeros(len(on)))
            M=sp.vstack(rows).tocsr();p=spsolve((M.T@M).tocsc(),M.T@np.concatenate(rhs))
        g=p.reshape(s.nu,s.nv,3)
        for (u,j),x in s.fix.items(): g[u,j]=x
        if s.mir: g[0,:,0]=0
        s.G=g
        if verbose:
            X=(A@g.ravel()).reshape(-1,3);msg=f'{s.name}: {len(F)} quads'
            if len(V):
                cp,d,ti=trimesh.proximity.closest_point(trimesh.Trimesh(X,Tri,process=False),V);msg+=f' | vertices {len(V)} p50 {np.median(d):.2f} p90 {np.percentile(d,90):.2f} p99 {np.percentile(d,99):.2f} max {d.max():.1f} worst {V[np.argmax(d)].round().tolist()}';s.dev=d;s.V=V
            for (M,tree,D,w),(ax,k,_,_) in zip(rowsC,s.curve): e=tree.query((M@g.ravel()).reshape(-1,3))[0];msg+=f' | edge {ax}{k} max {e.max():.2f}'
            print(msg)
        return s
def join(name,sheets,out,ref):
    """sheets -> one cage JSON; faces turned to the reference mesh's outward normals"""
    P=[];F=[];cr=[];cs=[];co=[];parts=[]
    for s in sheets:
        Q,f,c,h,k,_,_,_=s.cage();o=len(P);f=np.array(f);n=np.cross(Q[f[:,2]]-Q[f[:,0]],Q[f[:,3]]-Q[f[:,1]]);_,_,t=trimesh.proximity.closest_point(ref,Q[f].mean(1))
        if np.sum(np.einsum('ij,ij->i',n,ref.face_normals[t])*1.)<0: f=f[:,::-1]
        parts.append(dict(name=s.name,first_face=len(F),faces=len(f)));P+=Q.tolist();F+=(f+o).tolist();cr+=[[a+o,b+o] for a,b in c];cs+=h;co+=[x+o for x in k]
    Pa=np.array(P)
    json.dump(dict(name=name,P=P,F=F,crease=cr,crease_tag=['edge']*len(cr),crease_s=cs,corners=co,pins=co,pin_xyz=Pa[co].tolist() if co else [],parts=parts),open(out,'w'))
    print(name,len(P),'points',len(F),'quads',len(sheets),'sheets')
