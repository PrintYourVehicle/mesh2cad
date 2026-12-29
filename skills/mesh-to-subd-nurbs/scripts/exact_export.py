"""SubD cage -> STEP with the exact B-spline of the Catmull-Clark limit: after L subdivision steps the refined
points themselves are the control net of a uniform bicubic B-spline, so nothing is interpolated.
Points past an open edge or a full crease are extrapolated; patch corners are set to hit the exact limit point.
The surface beside a pole (3 or 5+ edges) is still only approximate there.

usage: exact_export.py cage.json out.step [L=4]     L must be at least the largest semi-sharp sharpness + 1
Needs cc.py and ccpoly.py from skills/mesh-to-subd-nurbs/scripts (put this file there, or set M2C_SCRIPTS). Works with cadquery-ocp 8 and 7.9."""
import os,sys,json,numpy as np,collections
sys.path.insert(0,os.environ.get('M2C_SCRIPTS',os.path.dirname(os.path.abspath(__file__))))
import cc,ccpoly
def refine(c,L):
    P=np.array(c['P'],float);F=c['F'];co=c.get('corners',[])
    class A:
        def __contains__(s,v): return True
    cc.FORCE_SMOOTH_BND=A();cc.FORCE_CORNERS=set(co)
    cs=[np.inf if x>=10 else float(x) for x in c.get('crease_s',[10]*len(c['crease']))]
    S0,Q1,C1,_=ccpoly.step(len(P),F,c['crease'],vcorner=co,csharp=cs)
    M,Q,C,root,grid=cc.build(S0.shape[0],Q1,C1,L-1,csharp=ccpoly.OUT[0],corig=ccpoly.OUT[1])
    V=M@(S0@P); X=cc.limit_matrix(M.shape[0],Q,C)@V
    n1=2**(L-1); N=2*n1; G=-np.ones((len(F),N+1,N+1),int)
    corner=np.array([[0,0],[1,0],[1,1],[0,1]])
    for k in range(len(Q)):
        f,i=divmod(root[k],4); o=corner[i]; sd=corner[(i+1)%4]-o; td=corner[i-1]-o
        for j in range(4):
            s,t=np.rint(grid[k,j]*n1).astype(int); u=o*N+sd*s+td*t; G[f,u[0],u[1]]=Q[k,j]
    assert (G>=0).all()
    return V,X,G,Q,C
def nets(c,L=4):
    V,X,G,Q,C=refine(c,L); F=c['F']; N=G.shape[1]-1
    hard={tuple(sorted(e)) for e,s in zip(c['crease'],c.get('crease_s',[10]*len(c['crease']))) if s>=10}
    ef=collections.defaultdict(list)
    for f,q in enumerate(F):
        for k in range(4): ef[tuple(sorted((q[k],q[(k+1)%4])))].append((f,k))
    # rows of G along side k, starting at corner k: depth d inward
    def row(f,k,d):
        g=G[f]; return [g[:,d],g[N-d,:],g[::-1,N-d],g[d,::-1]][k]
    out=[]
    for f,q in enumerate(F):
        W=np.full((N+3,N+3,3),np.nan); W[1:-1,1:-1]=V[G[f]]
        def put(k,vals):
            if k==0: W[1:-1,0]=vals
            elif k==1: W[-1,1:-1]=vals
            elif k==2: W[1:-1,-1]=vals[::-1]
            else: W[0,1:-1]=vals[::-1]
        for k in range(4):
            e=tuple(sorted((q[k],q[(k+1)%4]))); o=[x for x in ef[e] if x[0]!=f]
            if o and e not in hard:
                g,j=o[0]; r=row(g,j,1); 
                put(k,V[r[::-1]] if F[g][j]!=q[k] else V[r])
            else: put(k,2*V[row(f,k,0)]-V[row(f,k,1)])
        # outer corner points: solve so that the patch corner hits the exact limit point (regular corners: this IS the 4th diagonal point)
        w=np.array([1,4,1.])/6
        for a,b in ((0,0),(-1,0),(-1,-1),(0,-1)):
            ia=[0,1,2] if a==0 else [-1,-2,-3]; ib=[0,1,2] if b==0 else [-1,-2,-3]
            B=W[np.ix_(ia,ib)]; tot=sum(w[i]*w[j]*B[i,j] for i in range(3) for j in range(3) if (i,j)!=(0,0))
            W[a,b]=(X[G[f][a,b]]-tot)*36
        out.append(W)
    return out,X,G
def write(c,out,L=4,sew=0.01):
    try: from OCP.collections import Array2_gp_Pnt as TColgp_Array2OfPnt,Array1_double as R1,Array1_int as I1      # cadquery-ocp 8
    except ImportError: from OCP.TColgp import TColgp_Array2OfPnt; from OCP.TColStd import TColStd_Array1OfReal as R1,TColStd_Array1OfInteger as I1   # 7.x
    from OCP.gp import gp_Pnt; from OCP.Geom import Geom_BSplineSurface
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace,BRepBuilderAPI_Sewing
    from OCP.BRepCheck import BRepCheck_Analyzer; from OCP.STEPControl import STEPControl_Writer,STEPControl_AsIs
    Ws,X,G=nets(c,L); sw=BRepBuilderAPI_Sewing(sew); err=0
    for f,W in enumerate(Ws):
        n=W.shape[0]; A=TColgp_Array2OfPnt(1,n,1,n)
        for i in range(n):
            for j in range(n): A.SetValue(i+1,j+1,gp_Pnt(*map(float,W[i,j])))
        nk=n+4; K=R1(1,nk); I=I1(1,nk)
        for i in range(nk): K.SetValue(i+1,float(i-3)); I.SetValue(i+1,1)
        s=Geom_BSplineSurface(A,K,K,I,I,3,3); N=n-3; s.Segment(0.,float(N),0.,float(N))
        for i in range(0,N+1,2):
            for j in range(0,N+1,2):
                p=s.Value(float(i),float(j)); err=max(err,np.linalg.norm(np.array([p.X(),p.Y(),p.Z()])-X[G[f][i,j]]))
        sw.Add(BRepBuilderAPI_MakeFace(s,1e-6).Face())
    sw.Perform(); sh=sw.SewedShape(); print(len(Ws),'faces; free edges',sw.NbFreeEdges(),'valid',BRepCheck_Analyzer(sh).IsValid(),'max off limit %.4f mm'%err)
    w=STEPControl_Writer(); w.Transfer(sh,STEPControl_AsIs); w.Write(out)
if __name__=='__main__': write(json.load(open(sys.argv[1])),sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 4)
