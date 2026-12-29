"""Trim the skin's B-spline faces in their own (u, v) plane: curves -> uv, polygonize, pick the cells of a panel, build the CAD faces."""
import json,sys,numpy as np,trimesh,nurbs,skinlib as S
from scipy.interpolate import BSpline,make_interp_spline
from scipy.spatial import cKDTree
from shapely.geometry import LineString,Polygon,Point,MultiPolygon,box
from shapely.ops import polygonize,unary_union
from OCP.gp import gp_Pnt2d,gp_Pnt
from OCP.collections import HArray1_gp_Pnt2d,Array2_gp_Pnt,Array1_double,Array1_int
from OCP.Geom import Geom_BSplineSurface
from OCP.Geom2dAPI import Geom2dAPI_Interpolate
from OCP.gp import gp_Dir2d,gp_Vec2d
from OCP.Geom2d import Geom2d_Line,Geom2d_TrimmedCurve
def seg2(a,b):
    a,b=np.asarray(a,float),np.asarray(b,float);l=np.linalg.norm(b-a);return Geom2d_TrimmedCurve(Geom2d_Line(gp_Pnt2d(*a),gp_Dir2d(*((b-a)/l))),0.,float(l))
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge,BRepBuilderAPI_MakeWire,BRepBuilderAPI_MakeFace
from OCP.BRepLib import BRepLib
from OCP.ShapeFix import ShapeFix_Face
_st=lambda c,n:getattr(c,n+'_s',None) or getattr(c,n)
MX=np.array([-1,1,1.])
class Face:
    def __init__(s,C,tu=None,tv=None):
        s.C=np.asarray(C,float);n,m=s.C.shape[:2];s.uni=tu is None
        s.tu=np.arange(n+4)-3. if tu is None else tu;s.tv=np.arange(m+4)-3. if tv is None else tv
        s.dom=(s.tu[3],s.tu[n],s.tv[3],s.tv[m]);s.bu=BSpline(s.tu,np.eye(n),3);s.bv=BSpline(s.tv,np.eye(m),3)
        d=s.dom;U,V=np.meshgrid(np.linspace(d[0],d[1],max(9,4*(n-3)+1)),np.linspace(d[2],d[3],max(9,4*(m-3)+1)),indexing='ij');s.gu=np.c_[U.ravel(),V.ravel()];s.kd=cKDTree(s.ev(s.gu))
        if s.uni: s.surf=nurbs.surf(s.C)
        else:
            A=Array2_gp_Pnt(1,n,1,m);[A.SetValue(i+1,j+1,gp_Pnt(*map(float,s.C[i,j]))) for i in range(n) for j in range(m)]
            def kn(t):
                k,c=np.unique(t,return_counts=True);K=Array1_double(1,len(k));M=Array1_int(1,len(k));[(K.SetValue(i+1,float(a)),M.SetValue(i+1,int(b))) for i,(a,b) in enumerate(zip(k,c))];return K,M
            a,b=kn(s.tu);c_,d_=kn(s.tv);s.surf=Geom_BSplineSurface(A,a,c_,b,d_,3,3)
        c=np.array([(d[0]+d[1])/2,(d[2]+d[3])/2])[None];e=1e-3;
        x=s.ev(c);_,sn,_=S.project(x*np.where(x[:,:1]<0,[[-1,1,1]],[[1,1,1]]));sn=sn*np.where(x[:,:1]<0,[[-1,1,1]],[[1,1,1]]);s.nsign=1 if (s.normal(c)*sn).sum()>0 else -1
    def ev(s,uv,du=0,dv=0): return np.einsum('qi,qj,ijk->qk',s.bu(uv[:,0],nu=du),s.bv(uv[:,1],nu=dv),s.C,optimize=True)
    def normal(s,uv): n=np.cross(s.ev(uv,1,0),s.ev(uv,0,1));return n/np.linalg.norm(n,axis=1)[:,None]
    def inv(s,P):
        uv=s.gu[s.kd.query(P)[1]].copy();d=s.dom
        for _ in range(8):
            r=P-s.ev(uv);a=s.ev(uv,1,0);b=s.ev(uv,0,1);aa=(a*a).sum(1);bb=(b*b).sum(1);ab=(a*b).sum(1);ra=(r*a).sum(1);rb=(r*b).sum(1);D=np.maximum(aa*bb-ab*ab,1e-9)
            uv=uv+np.clip(np.c_[(bb*ra-ab*rb)/D,(aa*rb-ab*ra)/D],-.6,.6);uv[:,0]=np.clip(uv[:,0],d[0]-.45,d[1]+.45);uv[:,1]=np.clip(uv[:,1],d[2]-.45,d[3]+.45)
        return uv,np.linalg.norm(P-s.ev(uv),axis=1)
_F=None
SPLIT=[];NEAR=[.05]      # a split point closer than NEAR (mm) to an existing corner uses that corner
def faces():
    global _F
    if _F is None:
        N,c=nurbs.skin_nets();_F={k:Face(n) for k,n in N.items()}
        from cage_to_nurbs_step import limit_grids
        ii,_=nurbs.irregular(c);X,pt=limit_grids(c,4)
        for i in ii:
            G=X[pt[i][::2,::2]];n=G.shape[0];t=np.linspace(0,1,n);a=make_interp_spline(t,G,3);b=make_interp_spline(t,a.c.transpose(1,0,2),3);_F[f'irr{i}']=Face(b.c.transpose(1,0,2),a.t,b.t)
    return _F
def ext(P,l=25.):
    f=lambda a,b:(a-b)/np.linalg.norm(a-b);t0,t1=f(P[0],P[5]),f(P[-1],P[-6]);e=np.linspace(l,2,8)[:,None];return np.vstack([P[0]+t0*e,P,P[-1]+t1*e[::-1]])
def curve3(name,mirror=False,e=25.):
    P,cl=S.load(name);P=np.vstack([P,P[:1]]) if cl else (ext(P,e) if e else P);return P*MX if mirror else P
def cells(F,curves):
    """curves: {label: 3-D polyline} -> list of shapely cells + the labelled uv lines"""
    d=F.dom;lines={}
    B=[(d[0],d[2]),(d[1],d[2]),(d[1],d[3]),(d[0],d[3])]
    for i in range(4): lines[('edge',i)]=[LineString([B[i],B[(i+1)%4]])]
    L=[l[0] for l in lines.values()]
    for k,P in curves.items():
        if F.kd.query(P)[0].min()>60: continue
        uv,r=F.inv(P);ok=r<np.where((np.arange(len(P))<9)|(np.arange(len(P))>=len(P)-9),6.,1.5);run=[];out=[]
        for q,o in zip(uv,ok):
            if o: run.append(q)
            elif run: out.append(run);run=[]
        if run: out.append(run)
        g=[LineString(q).simplify(0) for q in out if len(q)>2]
        g=[x for x in g if x.intersects(box(d[0],d[2],d[1],d[3]))]
        if g: lines[k]=g;L+=g
    U=unary_union(L);R=box(d[0],d[2],d[1],d[3]).buffer(1e-7);return [c for c in polygonize(U) if R.contains(c)],lines
def samples(c,n=40):
    x0,y0,x1,y1=c.bounds;o=[c.representative_point().coords[0]];k=max(4,int(np.sqrt(n*1.6)))
    for a in np.linspace(x0,x1,k+2)[1:-1]:
        for b in np.linspace(y0,y1,k+2)[1:-1]:
            if c.contains(Point(a,b)): o.append((a,b))
    return np.array(o)
def cad(F,poly,lines,step3=9.):
    """shapely polygon -> TopoDS face on F with one smooth edge per source curve"""
    def ring(co,ccw):
        P=np.array(co)[:-1];x=F.ev(P);keep=[0];force=set()
        for i in range(1,len(P)):                       # no two ring points closer than 0.02 mm, so no edge is ever dropped
            if np.linalg.norm(x[i]-x[keep[-1]])>.02: keep.append(i)
        while len(keep)>3 and np.linalg.norm(x[keep[-1]]-x[0])<.02: keep.pop()
        P=P[keep]
        if SPLIT:                                      # the neighbour's edges end at these points: this edge is split there too
            R=LineString(np.vstack([P,P[:1]]));Lq=R.length;s0=[R.project(Point(p)) for p in P];s0=np.array(s0);s0[0]=0;add=[]
            uv,r=F.inv(np.array(SPLIT))
            for z,rr in zip(uv,r):
                if rr>.7: continue
                t=R.project(Point(z));w=np.array(R.interpolate(t).coords[0]);e=np.linalg.norm(F.ev(np.array([w]))[0]-F.ev(z[None])[0])
                if e>.7: continue
                i=int(np.linalg.norm(F.ev(P)-F.ev(np.array([w])),axis=1).argmin())
                if np.linalg.norm(F.ev(P[i:i+1])[0]-F.ev(np.array([w]))[0])<NEAR[0]: force.add(tuple(P[i]))
                elif all(np.linalg.norm(F.ev(np.array([w]))[0]-F.ev(np.array([b]))[0])>.1 for _,b in add): add.append((t,w))
            for t,w in sorted(add,key=lambda a:-a[0]): i=int(np.searchsorted(s0,t));P=np.insert(P,i,w,0);force.add(tuple(w))
            force={i for i in range(len(P)) if tuple(P[i]) in force}
        import shapely
        n=len(P);mid=shapely.points((P+np.roll(P,-1,0))/2);keys=list(lines);bb=Polygon(P).buffer(1e-3)
        DD=np.array([np.min([shapely.distance(l,mid) if l.intersects(bb) else np.full(n,1e9) for l in lines[k]],0) for k in keys]);lab=[keys[i] for i in DD.argmin(0)]
        br=[i for i in range(n) if lab[i]!=lab[i-1] or i in force or kink(P,i,F)]
        if len(br)<2: br=sorted(set(br+[0,n//2])) if br else [0,n//2]
        W=BRepBuilderAPI_MakeWire();E=[]
        for a,b in zip(br,br[1:]+[br[0]+n]):
            q=P[np.arange(a,b+1)%n];x=F.ev(q);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(x,axis=0),axis=1))]
            assert s[-1]>1e-3
            straight=lab[a][0]=='edge' if isinstance(lab[a],tuple) else False
            if straight or len(q)==2: g=seg2(q[0],q[-1])
            else:
                t=stations(s,x,0,s[-1]);m=len(t);r=np.c_[np.interp(t,s,q[:,0]),np.interp(t,s,q[:,1])];r[0],r[-1]=q[0],q[-1]
                A=HArray1_gp_Pnt2d(1,m);[A.SetValue(i+1,gp_Pnt2d(*map(float,z))) for i,z in enumerate(r)];G=Geom2dAPI_Interpolate(A,False,1e-9);G.Perform();g=G.Curve()
            E.append(BRepBuilderAPI_MakeEdge(g,F.surf).Edge())
        for e in E:
            _st(BRepLib,'BuildCurve3d')(e);W.Add(e)
            if not W.IsDone(): raise RuntimeError(f'wire {W.Error()}')
        return W.Wire()
    mk=BRepBuilderAPI_MakeFace(F.surf,ring(poly.exterior.coords,True),True)
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.TopoDS import TopoDS as _T
    for h in poly.interiors:                            # each opening is added on its own and turned if the kernel rejects its direction
        w=ring(h.coords,False);t=BRepBuilderAPI_MakeFace(mk.Face(),w)
        if not BRepCheck_Analyzer(t.Face()).IsValid(): t=BRepBuilderAPI_MakeFace(mk.Face(),(getattr(_T,'Wire_s',None) or _T.Wire)(w.Reversed()))
        mk=t
    f=mk.Face()
    if not BRepCheck_Analyzer(f).IsValid(): fx=ShapeFix_Face(f);fx.Perform();f=fx.Face()
    from OCP.TopoDS import TopoDS
    return f if F.nsign>0 else (getattr(TopoDS,'Face_s',None) or TopoDS.Face)(f.Reversed())
def grade(r,h,g=.45):
    """station spacing 1/r may grow by at most g per unit length, so a dense corner never borders on a long empty span (that makes a cubic swing)"""
    z=1/r
    for i in range(1,len(z)): z[i]=min(z[i],z[i-1]+g*h)
    for i in range(len(z)-2,-1,-1): z[i]=min(z[i],z[i+1]+g*h)
    return 1/z
def stations(s,x,a,b,step=22.,ang=11.,mn=4):
    """interpolation stations on [a,b] of a curve x(s): every `step` mm on the straights, every `ang` degrees in the corners"""
    n=max(4,int((b-a)/.6));q=np.linspace(a,b,n+1);p=np.stack([np.interp(q,s,x[:,k]) for k in range(3)],-1);d=np.diff(p,axis=0);d/=np.linalg.norm(d,axis=1)[:,None]
    t=np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1)));t=np.convolve(t,[.25,.5,.25],'same');t[t<.25]=0;h=(b-a)/n;r=grade(1/step+np.r_[0,t]/ang/h,h);w=np.r_[0,np.cumsum(r*h)];m=max(mn,int(np.ceil(w[-1]))+1);return np.interp(np.linspace(0,w[-1],m),w,q)
def kink(P,i,F,deg=20):
    a,b,c=P[i-1],P[i],P[(i+1)%len(P)];x=F.ev(np.array([a,b,c]));u,v=x[1]-x[0],x[2]-x[1];n=np.linalg.norm(u)*np.linalg.norm(v)
    return n>1e-12 and np.degrees(np.arccos(np.clip(u@v/n,-1,1)))>deg
