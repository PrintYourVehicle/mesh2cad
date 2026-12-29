"""Flanges, lips and the nose recess: exact B-spline strips that start on a trim curve of the skin."""
import numpy as np,skinlib as S,uvtrim as U
from scipy.interpolate import make_interp_spline
from OCP.gp import gp_Pnt
from OCP.collections import Array2_gp_Pnt,Array1_double,Array1_int
from OCP.Geom import Geom_BSplineSurface
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
def arc(P): return np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
def at(P,q):
    s=arc(P);return np.stack([np.interp(q*s[-1],s,P[:,k]) for k in range(3)],-1)
def unit(v): return v/np.linalg.norm(v,axis=-1,keepdims=True)
def strip(rows,step=9.,closed=False,cuts=None):
    """rows: control rows across (2 = ruled, 3 = quadratic), each an (n,3) curve on common stations -> one or two faces"""
    rows=[np.asarray(r,float) for r in rows];s=arc(rows[0] if not closed else np.vstack([rows[0],rows[0][:1]]));out=[]
    if closed: rows=[np.vstack([r,r[:1]]) for r in rows]
    spl=[make_interp_spline(s,r,3,bc_type='periodic' if closed else None) for r in rows]
    for a,b in (zip(np.r_[0,s[cuts]],np.r_[s[cuts],s[-1]]) if cuts is not None else [(0,s[-1]/2),(s[-1]/2,s[-1])] if closed else [(0,s[-1])]):
        t=U.stations(s,rows[0],a,b,mn=5);c=[]
        if cuts is not None:            # each row has its corners at its own stations: use both sets
            t=np.sort(np.r_[t,U.stations(s,rows[-1],a,b,mn=5)[1:-1]]);t=t[np.r_[True,np.diff(t)>.25]];t=np.r_[t[:-1][t[:-1]<b-.25],b]
        for f in spl:
            d0,d1=f(a,1),f(b,1);g=make_interp_spline(t,f(t),3,bc_type=([(1,d0)],[(1,d1)]));c.append(g.c)
        kt=g.t;C=np.array(c).transpose(1,0,2);n,k=C.shape[:2];A=Array2_gp_Pnt(1,n,1,k);[A.SetValue(i+1,j+1,gp_Pnt(*map(float,C[i,j]))) for i in range(n) for j in range(k)]
        u,cu=np.unique(kt,return_counts=True);K=Array1_double(1,len(u));M=Array1_int(1,len(u));[(K.SetValue(i+1,float(x)),M.SetValue(i+1,int(y))) for i,(x,y) in enumerate(zip(u,cu))]
        K2=Array1_double(1,2);K2.SetValue(1,0.);K2.SetValue(2,1.);M2=Array1_int(1,2);M2.SetValue(1,k);M2.SetValue(2,k)
        out.append(BRepBuilderAPI_MakeFace(Geom_BSplineSurface(A,K,K2,M,M2,3,k-1),1e-6).Face())
    return out
def onskin(P):
    """snap to the exact faces, so a strip's first row is the panel's own trimmed edge"""
    P=np.asarray(P,float);best=np.full(len(P),1e9);Q=P.copy()
    for F in U.faces().values():
        w=F.kd.query(P)[0]<90
        if not w.any(): continue
        uv,r=F.inv(P[w]);d=F.dom;r=np.where((uv[:,0]>=d[0]-1e-6)&(uv[:,0]<=d[1]+1e-6)&(uv[:,1]>=d[2]-1e-6)&(uv[:,1]<=d[3]+1e-6),r,1e9);i=np.where(w)[0];b=r<best[i];best[i[b]]=r[b];Q[i[b]]=F.ev(uv[b])
    return Q
def frame(P,closed,toward=None):
    _,n,_=S.project(P);t=unit((np.roll(P,-1,0)-np.roll(P,1,0)) if closed else np.gradient(P,axis=0));b=unit(np.cross(n,t))
    if toward is not None and np.einsum('ij,ij->i',toward-P,b).mean()<0: b=-b
    return n,b
def match(A,B,n):
    """closed curves A, B -> n stations each, B started and turned to lie closest to A"""
    q=np.arange(n)/n;a=at(np.vstack([A,A[:1]]),q);best=None
    for R in (B,B[::-1]):
        b=at(np.vstack([R,R[:1]]),q);X=sum(np.fft.irfft(np.conj(np.fft.rfft(a[:,k]))*np.fft.rfft(b[:,k]),n) for k in range(3));k=int(X.argmax())
        if best is None or X[k]>best[0]: best=(X[k],np.roll(b,-k,0))
    return a,best[1]
def smooth(v,closed,w):
    from scipy.ndimage import gaussian_filter1d
    return gaussian_filter1d(v,w,axis=0,mode='wrap' if closed else 'nearest')
def headlight():
    o=S.load('hl_outer')[0];a,m=match(o,S.load('hl_mid')[0],600);_,i=match(o,S.load('hl_inner')[0],600);a=onskin(a);return strip([a,m],6,True)+strip([m,i],6,True)
def hole(name,inward,depth):
    P=S.load(name)[0][:-1] if np.allclose(S.load(name)[0][0],S.load(name)[0][-1]) else S.load(name)[0];n=int(arc(np.vstack([P,P[:1]]))[-1]/1.);a=onskin(at(np.vstack([P,P[:1]]),np.arange(n)/n));N,b=frame(a,True,a.mean(0));N=smooth(N,True,8);b=unit(smooth(b,True,3))
    return strip([a,a+inward*b-depth*N],4,True)
def mouth():
    u,l=S.load('mouth_up')[0],S.load('mouth_low')[0];P=np.vstack([u,l[::-1][1:]]);a=onskin(P);N,b=frame(a,False,np.array([[200.,-2100,245]]))
    # Upper lip: runs on down along the skin as far as the car's own edge does, then turns back. Lower lip: flat back, on the 25 mm band where the car has one.
    from scipy.spatial import cKDTree
    b=unit(smooth(b,False,6));bk=np.array([0,1.,.03]);drop=np.interp(a[:,0],[0,350,480,560],[7,6.5,2.5,1.])[:,None];x=np.abs(a[:,0])
    band=S.dens(S.load('chin_band')[0],.5);k=cKDTree(band[:,:1]).query(a[:,:1])[1];f=np.clip((x-500)/60,0,1);f=(f*f*(3-2*f))[:,None];low=(band[k]-a)*(1-f)+25*bk*f
    sa=arc(a);w=np.clip((sa-sa[np.argmax(a[:,0])]+15)/45,0,1);w=(w*w*(3-2*w))[:,None]
    g=lambda up,lo:(lambda d:(d.__setitem__((slice(None),0),d[:,0]*np.minimum(1,x/40)),d)[1])(smooth(up*(1-w)+lo*w,False,6))
    return strip([a,a+g(drop*b,low/3),a+g(drop*b+8*bk,2*low/3),a+g(drop*b+22*bk,low)],8)
def arch(front=True):
    A,B=S.load('arch_front_base' if front else 'arch_rear_base')[0],S.load('arch_front_edge' if front else 'arch_rear_edge')[0];n=int(arc(A)[-1]/4);q=np.linspace(0,1,n);a=onskin(at(A,q));b=at(B,q)
    N,t=frame(a,False,b);N=smooth(N,False,4);d=b-a;l=np.einsum('ij,ij->i',d,t);m=a+.5*l[:,None]*t       # leaves the skin tangentially
    f=strip([a,m,b],9)
    if not front: f+=strip([b,b-10*N],9)
    return f
def recess(depth=1.4):
    """1.4 mm centre groove: outline on the skin, sloped sides, flat floor"""
    def outline(w0,w1,y0,y1):
        y=np.linspace(y0,y1+w1,240);w=np.interp(y,[-1907,-1800,-1100,-742],[w1,w1+.3,w0,w0]);th=np.linspace(0,np.pi,40)[1:-1]
        r=4.;c=np.linspace(0,np.pi/2,12)

        right=np.c_[w,y];tip=np.c_[w[-1]*np.cos(th),y[-1]-w[-1]*np.sin(th)];left=np.c_[-w[::-1],y[::-1]];k=np.c_[w[0]-r+r*np.sin(c),y[0]+r*np.cos(c)]
        P=np.vstack([k[:-1],np.c_[w[1:],y[1:]],tip,left[:-1],np.c_[-k[::-1][:,0],k[::-1][:,1]]]);return P
    def lift(P):
        m=S.skin(5);o=np.c_[P[:,0],P[:,1],np.full(len(P),900.)];o2=o.copy();o2[:,0]=np.abs(o2[:,0])+1e-4;loc,ir,_=m.ray.intersects_location(o2,np.tile([0,0,-1.],(len(P),1)),multiple_hits=False);Q=np.zeros((len(P),3));Q[ir]=loc;Q[:,0]=P[:,0];return Q
    return lift(outline(10.6,8.6,-746,-1908.)),lift(outline(7.1,5.4,-749.5,-1904.5))

def mirror(f):
    from OCP.gp import gp_Trsf,gp_Ax2,gp_Dir
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    t=gp_Trsf();t.SetMirror(gp_Ax2(gp_Pnt(0,0,0),gp_Dir(1,0,0)));return BRepBuilderAPI_Transform(f,t,True).Shape()
def recess_faces(depth=1.4):
    """floor = the hood face offset by the depth, trimmed by the inner outline; sides = one ruled strip"""
    from shapely.geometry import Polygon,LineString
    o,i=recess();H=U.faces()['hood'];n=len(H.C);g=lambda C,a:C
    uu=[np.convolve(H.tu[1:-1],[1/3]*3,'valid'),np.convolve(H.tv[1:-1],[1/3]*3,'valid')]            # Greville points
    A,B=np.meshgrid(np.clip(uu[0],*H.dom[:2]),np.clip(uu[1],*H.dom[2:]),indexing='ij');q=np.c_[A.ravel(),B.ravel()];N=H.normal(q)*H.nsign
    G=U.Face(H.C-depth*N.reshape(H.C.shape),H.tu,H.tv)
    n=5000;a=at(np.vstack([o,o[:1]]),np.arange(n)/n);_,b=match(o,i,n);uv,r=H.inv(a);a=H.ev(uv);ui,_=G.inv(b);b=G.ev(ui)
    
    near=lambda x,y:int(np.where(np.sign(a[:,0])==x,np.abs(a[:,1]-y),1e9).argmin());cuts=sorted([near(1,-757),near(1,-1330),near(1,-1893),near(-1,-1893),near(-1,-1330),near(-1,-757)])    # short pieces: ends apart from the long sides
    U.SPLIT.extend([q[i] for q in (a,b) for i in [0]+cuts]);P=Polygon(ui);f=U.cad(G,P,{'rec_in':[LineString(np.vstack([ui,ui[:1]]))]});print('  recess: outline off the hood face',r.max().round(3),'floor depth',np.round([depth],2))
    return strip([a,b],4,True,cuts)+[f]
