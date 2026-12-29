"""Pole-free sheets (sec/*.json) -> large exact B-spline faces. Each connected sheet is laid out on an integer grid; the grid is the control net."""
import json,sys,numpy as np,collections,uvtrim as U,skinlib as S
def sheets(c):
    F=c['F'];cs=c.get('crease_s',[10]*len(c['crease']));cr={tuple(sorted(e)):s for e,s in zip(c['crease'],cs)};ef=collections.defaultdict(list)
    for f,q in enumerate(F):
        for k in range(4): ef[tuple(sorted((q[k],q[(k+1)%4])))].append((f,k))
    seen={};out=[]
    for f0 in range(len(F)):
        if f0 in seen: continue
        pos={f0:{F[f0][k]:p for k,p in enumerate(((0,0),(1,0),(1,1),(0,1)))}};seen[f0]=1;st=[f0]
        while st:
            f=st.pop();q=F[f]
            for k in range(4):
                a,b=q[k],q[(k+1)%4];e=tuple(sorted((a,b)))
                if cr.get(e,0)>=1 : continue                      # a crease is a face border
                for g,_ in ef[e]:
                    if g in seen: continue
                    pa,pb=np.array(pos[f][a]),np.array(pos[f][b]);o=np.array(pos[f][q[k-1]])-pa;r=F[g];i=r.index(a);nb=r[(i+1)%4]
                    prv,nxt=r[i-1],r[(i+1)%4]
                    if nxt==b: c2,d2=r[(i+2)%4],r[(i+3)%4]
                    else: c2,d2=r[(i+2)%4],r[(i+1)%4]
                    pos[g]={a:tuple(pa),b:tuple(pb),c2:tuple(pb-o),d2:tuple(pa-o)};seen[g]=1;st.append(g)
        out.append((list(pos),pos))
    return out,cr
def grids(c):
    """-> list of (faces, net without ghosts, full rectangle?)"""
    P=np.array(c['P'],float);o=[]
    for fs,pos in sheets(c)[0]:
        A=np.array([p for d in pos.values() for p in d.values()]);lo=A.min(0);n=A.max(0)-lo+1;G=-np.ones(n,int);bad=0
        for d in pos.values():
            for v,p in d.items():
                q=tuple(np.array(p)-lo);bad+=G[q]>=0 and G[q]!=v;G[q]=v
        o.append((fs,G,len(fs)==(n[0]-1)*(n[1]-1) and (G>=0).all() and not bad))
    return o
def biggest(left):
    """largest all-true rectangle of cells"""
    n,m=left.shape;b=(0,)
    for i in range(n):
        for j in range(m):
            J=m
            for k in range(i,n):
                e=j
                while e<J and left[k,e]: e+=1
                J=e
                if J==j: break
                if (k+1-i)*(J-j)>b[0]: b=((k+1-i)*(J-j),i,k+1,j,J)
    return b[1:]
def nets(c,tol=.03):
    """exact nets with ghost rows, one per largest rectangle of a sheet. Every cell is compared with the Catmull-Clark limit; cells beside a
    kink or an inner corner, where no plain net is exact, become single patches interpolated through their limit points ('irr', grid)."""
    from cage_to_nurbs_step import limit_grids
    P=np.array(c['P'],float);out=[];X,pt=limit_grids(c,4);ids={tuple(sorted(q)):f for f,q in enumerate(c['F'])}
    for fs,G,ok in grids(c):
        n,m=G.shape;fid=-np.ones((n-1,m-1),int);own=set(fs)
        for i in range(n-1):
            for j in range(m-1):
                f=ids.get(tuple(sorted((G[i,j],G[i+1,j],G[i+1,j+1],G[i,j+1]))),-1);fid[i,j]=f if f in own else -1
        bad=np.zeros_like(fid,bool)
        while True:
            left=(fid>=0)&~bad;blocks=[];new=0
            while left.any():
                i0,i1,j0,j1=biggest(left);left[i0:i1,j0:j1]=False;W=np.full((i1-i0+3,j1-j0+3,3),np.nan)
                for i in range(max(i0-1,0),min(i1+2,n)):
                    for j in range(max(j0-1,0),min(j1+2,m)):
                        if G[i,j]>=0: W[i-i0+1,j-j0+1]=P[G[i,j]]
                for a,r,q in ((0,1,2),(-1,-2,-3)):
                    k=np.isnan(W[a,:,0]);W[a,k]=2*W[r,k]-W[q,k];k=np.isnan(W[:,a,0]);W[k,a]=2*W[k,r]-W[k,q]
                for a,r,q in ((0,1,2),(-1,-2,-3)):
                    for b in (0,-1):
                        if np.isnan(W[a,b,0]): W[a,b]=2*W[r,b]-W[q,b]
                F=U.Face(W);blocks.append(W)
                for i in range(i0,i1):
                    for j in range(j0,j1):
                        g=pt[fid[i,j]];h=len(g)//2;L=X[[g[h,h],g[0,h],g[-1,h],g[h,0],g[h,-1]]];o=np.array([[.5,.5],[0,.5],[1,.5],[.5,0],[.5,1]]);p=F.ev(o+[i-i0,j-j0])
                        if max(np.linalg.norm(L[:,None]-p[None],axis=2).min(1).max(),np.linalg.norm(L[0]-p[0]))>tol: bad[i,j]=True;new+=1
            if not new: break
        out+=blocks+[('irr',X[pt[f][::2,::2]]) for f in fid[bad&(fid>=0)]]
    return out
def load(n): return fix(json.load(open(f'sec/{n}.json')))
def fix(c):
    c['crease_s']=[10]*len(c['crease'])
    co={v for v in c['corners'] if abs(c['P'][v][0])>.5}  # points on the centre plane are smooth, never corners
    for fs,G,ok in grids(c):                              # every outer corner of a sheet is a true corner
        k=collections.Counter(v for f in fs for v in c['F'][f]);co|={int(v) for v,q in k.items() if q==1}
    c['corners']=sorted(co);return c
def refine(c):
    """one Catmull-Clark step: same surface, four times the control points"""
    import cc,ccpoly
    class A:
        def __contains__(s,v): return True
    cc.FORCE_SMOOTH_BND=A();cc.FORCE_CORNERS=set(c['corners']);S0,Q1,C1,_=ccpoly.step(len(c['P']),c['F'],c['crease'],vcorner=c['corners'],csharp=[np.inf]*len(c['crease']))
    return dict(name=c['name'],P=(S0@np.array(c['P'],float)).tolist(),F=[[int(v) for v in q] for q in Q1],crease=[[int(v) for v in e] for e in C1],crease_s=[10]*len(C1),corners=[int(v) for v in c['corners']])
def face(W):
    if isinstance(W,tuple):
        from scipy.interpolate import make_interp_spline
        g=W[1];n=len(g);t=np.linspace(0,1,n);a=make_interp_spline(t,g,3);b=make_interp_spline(t,a.c.transpose(1,0,2),3);return U.Face(b.c.transpose(1,0,2),a.t,b.t)
    return U.Face(W)
if __name__=='__main__':
    import viz,trimesh,cut
    for n in ('cabin_main','door_frame','sill_left','rear_frame','rear_face','tail_panel'):
        c=load(n);N=nets(c);X,T,fo,Q=viz.limit(c,4);tm=trimesh.Trimesh(X,T,process=False);fs=[];w=0
        for W in N:
            fs.append(cut.BRepBuilderAPI_MakeFace(face(W).surf,1e-6).Face())
        sh,fr,mu=cut.sew(fs,.02);V,T2,K,NN=cut.tess(sh,nrm=True);d=trimesh.proximity.closest_point(tm,V)[1];print(n,len(N),'faces, off the SubD limit max',d.max().round(3),'at',V[d.argmax()].round(0),'free edges',fr);np.savez(f'out/sec_{n}.npz',X=V,Tri=T2,K=K,N=NN[T2])
