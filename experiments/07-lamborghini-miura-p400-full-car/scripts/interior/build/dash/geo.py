"""Analytic, smooth description of the dash pad (driver side, +x), measured from the game mesh vertices."""
from dk import *
from scipy.interpolate import LSQUnivariateSpline,UnivariateSpline,CubicSpline
_a=load('dashPad_a.blkleather_mgl',pieces=[0]);_b=load('dashPad_a.blkleather_mgl',pieces=[1])
DRV,PAS=(_b,_a) if _a.bounds[0,0]<0 else (_a,_b)
def flip(m):
    m=m.copy();m.vertices[:,0]*=-1;m.faces=m.faces[:,::-1];return m
PASm=flip(PAS)
V=DRV.vertices
def outline(m):
    """top view outline (rim outer edge): vertices with z in 614..620 lowest of the roll"""
    return m
def _curve(P,k,ends=True):
    P=np.asarray(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    f=[UnivariateSpline(s,P[:,i],k=4,s=len(P)*k*k) for i in range(P.shape[1])];return s[-1],lambda t:np.stack([g(t) for g in f],-1)
# rim outer edge: walk the vertices that have the largest outward position
def rim_pts():
    c=np.array([330.,-150.]);W=V[(V[:,2]>612)];a=np.arctan2(W[:,0]-c[0],-(W[:,1]-c[1]));r=np.hypot(W[:,0]-c[0],W[:,1]-c[1]);o=np.argsort(a);W,a,r=W[o],a[o],r[o];out=[]
    for i in range(len(W)):
        near=abs(a-a[i])<.035
        if r[i]>=r[near].max()-.3:out.append(W[i])
    return np.array(out)
RP=rim_pts()
if __name__=='__main__':
    for p in RP:print(p.round(1).tolist())
from scipy.spatial import cKDTree
LX,rimf=_curve(np.vstack([RP]),.35)
RIM=rimf(np.linspace(0,LX,6000));_rt=cKDTree(RIM[:,:2])
def tn(xy):
    """arc parameter 0..1 along the rim and distance inwards from it"""
    xy=np.asarray(xy,float).reshape(-1,2);d,i=_rt.query(xy);i=np.clip(i,1,5998)
    T=RIM[i+1,:2]-RIM[i-1,:2];L=np.linalg.norm(T,axis=1);T/=L[:,None];q=xy-RIM[i,:2];s=i+(q*T).sum(1)/(L/2);return s/5999,q[:,0]*-T[:,1]+q[:,1]*T[:,0]
def lip_pts():
    m=DRV;W=V[(V[:,2]>573)&(V[:,2]<600)];t,n=tn(W[:,:2]);o=[]
    for x in W[(W[:,1]>-370)|((W[:,0]>600)&(W[:,1]>-360))]:pass
    return W
# --- ramp z=r(t,n): spline in t (9 basis) x quadratic+cubic in n
from scipy.interpolate import BSpline
_k=np.r_[[0]*4,.2,.38,.54,.68,.8,.9,[1]*4];_nb=len(_k)-4
def _B(t):t=np.clip(t,0,1);return BSpline.design_matrix(np.clip(t,1e-9,1-1e-9),_k,3).toarray()
def _A(t,n):
    b=_B(t);u=(np.asarray(n)-40)/40;return np.hstack([b*(u**j)[:,None] for j in range(4)])
_FL=lambda x,y:np.c_[np.ones(len(x)),(x-350)/200,((x-350)/200)**2,(y+450)/80,((y+450)/80)**2,(x-350)/200*(y+450)/80]
# floor: inner valley row + lip row
_t,_n=tn(V[:,:2])
FP=np.array([[97,-544,586.7],[183,-541.5,587.2],[237,-537.5,587.7],[296,-529.5,588.1],[349,-520.5,588.3],[392,-511.5,588.4],[430,-501,588.3],[471,-486,588],[509.5,-469,587.6],[542.7,-449.7,587.1],[571,-425.5,586.3],[593.5,-400,585.2],[110,-473.5,584.8],[110,-367.3,581.7],[230,-367.6,581.7],[284,-367.4,581.7],[334,-367,581.7],[377,-367.4,581.8],[418,-367,581.8],[459,-366.4,581.8],[502,-366,581.8],[546.5,-365,581.9],[585,-362.5,581.9]])
fl=np.linalg.lstsq(np.vstack([_FL(FP[:,0],FP[:,1]),.3*np.diag([0,0,1,0,1,1])]),np.r_[FP[:,2],np.zeros(6)],rcond=None)[0]
def floor_(xy):xy=np.asarray(xy,float).reshape(-1,2);return _FL(xy[:,0],xy[:,1])@fl
LP=np.array([[60,-359.2],[110,-359.2],[170,-359.2],[231,-359.2],[284,-359.2],[334,-359.2],[377,-359.2],[417.4,-359.2],[459,-359.2],[502.4,-358.8],[548.4,-357.5],[586.3,-355.5],[605.9,-353.1],[615.7,-348.8],[624.4,-341.1],[632.9,-331.2],[646.1,-312.3],[659.3,-291.2],[671,-267],[680.5,-244.2]])
LL,lipf=_curve(LP,.5);LIP=lipf(np.linspace(0,LL,6000));_lt=cKDTree(LIP)
dlip=lambda xy:_lt.query(np.asarray(xy,float).reshape(-1,2))[0]
_z=V[:,2];sel=(_z>580.5)&(_n>4.5)&(_n<100)&(V[:,1]<-248)&((_z>floor_(V[:,:2])+1.2)|((_z>586)&(_n<69.9)))
# points of the ramp mesh, keep only true top-skin vertices (normal up)
_vn=DRV.vertex_normals[:,2]>.25;sel&=_vn&(dlip(V[:,:2])>4.4)
_pt=np.linspace(0,.6,13);_pn=np.full(13,105.);_pz=588-.42*(_pn-76)
A=_A(_t[sel],_n[sel]);reg=np.hstack([np.zeros((_nb-2,_nb*j)) if 0 else np.zeros((_nb-2,0)) for j in range(1)])
D2=np.diff(np.eye(_nb),2,axis=0);R=np.kron(np.diag([.1,.1,.15,.2]),D2);R2=np.kron(np.diag([0,0,.02,.1]),np.eye(_nb))
rc=np.linalg.lstsq(np.vstack([A,.5*_A(_pt,_pn),R,R2]),np.r_[_z[sel],.5*_pz,np.zeros(len(R)+len(R2))],rcond=None)[0]
def ramp(xy):t,n=tn(xy);m=np.clip(n,-10,105);return _A(t,m)@rc-.42*(n-m)*(n>50)
def base(xy,k=1.2):
    a=ramp(xy);b=floor_(xy)-250*np.maximum(tn(xy)[0]-.8,0)**2;d=a-b;u=np.clip((tn(xy)[0]-.5)/.3,0,1);k=k+6.*u*u*(3-2*u);return b+.5*(d+np.sqrt(d*d+k*k))-0*k
if __name__=='__main__':
    print('rim fit',np.abs(cKDTree(RIM).query(RP)[0]).max().round(2));print('floor',(floor_(FP[:,:2])-FP[:,2]).round(2).tolist())
    e=ramp(V[sel][:,:2])-_z[sel];print('ramp',sel.sum(),np.sqrt((e**2).mean()).round(3),abs(e).max().round(2))
    for p,n,q in sorted(zip(V[sel].round(0).tolist(),_n[sel].round(0),e.round(2)),key=lambda q:-abs(q[2]))[:12]:print(p,n,q)
    s=_vn&(_n>5)&(_z>579)&(V[:,1]<-248)&(dlip(V[:,:2])>4.4);e=base(V[s][:,:2])-_z[s];print('base',np.percentile(abs(e),[50,90,100]).round(2));
    for p,n,q in sorted(zip(V[s].round(0).tolist(),_n[s].round(0),e.round(2)),key=lambda q:-abs(q[2]))[:10]:print(p,n,q)
    print('lip',(_lt.query(LP)[0]).max());W=V[:0];0*V[(V[:,2]>573)&(V[:,2]<610)&((V[:,1]>-361)|((V[:,0]>590)&(V[:,1]>-352)))]
    for p in sorted(W.round(1).tolist()):print(p,end=' ')
