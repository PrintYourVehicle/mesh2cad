from geo import *
_B2=trimesh.util.concatenate([load('dashPad_a.blkleather_mgl',pieces=[2]),load('dashPad_a.blkleather_mgl',pieces=[3])])
bv=np.unique(np.c_[abs(_B2.vertices[:,0]),_B2.vertices[:,1:]].round(1),axis=0)
bv=bv[(bv[:,2]>base(bv[:,:2])-3.5)&(bv[:,2]>582)]
YC=lambda x:-541+0*x
def _T(xy,d):
    # even-ish in x about x=130 (nearly constant section inboard), closing towards x=234
    x=np.maximum(xy[:,0]-120,0)/115;y=(xy[:,1]+540)/65
    return np.stack([x**(0 if i==0 else i+1)*y**j for i in range(4) for j in range(5) if i+j<=d],1)
def fitb(d=5):
    fx=np.array([[x,-482.] for x in (104,120,135,150,163,174)]);M=_T(bv,d);W=.9*_T(fx,d);c=np.linalg.lstsq(np.vstack([M,W,.03*np.eye(M.shape[1])]),np.r_[bv[:,2]-600,.9*(base(fx)-600),np.zeros(M.shape[1])],rcond=None)[0];return c,M@c+600-bv[:,2]
bc,be=fitb()
def bulge(xy):return _T(np.asarray(xy,float).reshape(-1,2),5)@bc+600
BC=np.array([150.,-541.])
def foot(ang,h=base,r1=130):
    """distance along direction ang (from BC) where the bulge meets the pad"""
    r=np.linspace(20,r1,900);P=BC+np.outer(r,[np.cos(ang),np.sin(ang)]);d=bulge(P)-h(P);i=np.argmax(d<0);return P[i-1]+(P[i]-P[i-1])*d[i-1]/(d[i-1]-d[i])
if __name__=='__main__':
    print(len(bv),np.sqrt((be**2).mean()),abs(be).max())
    for p,q in sorted(zip(bv.tolist(),be.round(2)),key=lambda q:-abs(q[1]))[:8]:print(p,q)
    for a in np.radians(np.arange(-90,91,15)):print(np.degrees(a).round(),foot(a).round(1))
    for y0 in(-600,-590,-480,-470):P=np.array([[104.,y0]]);print(y0,bulge(P),base(P))
