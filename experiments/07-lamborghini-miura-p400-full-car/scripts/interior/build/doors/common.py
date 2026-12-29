from itk import *
from shapely.geometry import Polygon,LineString,Point
from scipy.interpolate import RBFInterpolator,PchipInterpolator
A=load('doorCardLF_a.blkleather_bump_mgl',pieces=[0])
CY,CZ=-177.7,391.2                       # crank axis = dish centre
CEN=np.array([CY,CZ]);RE=98.5
ang=lambda p:np.degrees(np.arctan2(p[...,1]-CZ,p[...,0]-CY))
# ---- outline (y,z), from the mesh loop
L=loops(A)[0][:-1,1:];LX=loops(A)[0][:-1,0]
top=np.array([[-479.2,529.3],[-392.9,533.2],[-337.4,536.5],[-287.7,539.8],[-251.3,543.1],[-223,549.7],[-209.3,557.4],[-188.1,577],[-167.5,597],[-151.2,613.6],[-140,617.1],[100,616.3],[349.9,615.4],[450.2,620.5],[491.5,631.8],[522.4,646.2],[543.2,662.3],[555.6,673.6],[576.8,696.5],[597.5,722.5],[617.9,752.6],[636.9,779.8],[658.1,813.9],[688.2,857]])
rear=np.array([[368.5,206.5],[398.2,255.6],[431.4,309.3],[480.4,396.4],[531.4,493.1],[586.4,597.5],[603.6,633.9],[619.1,669.1],[635.1,705.8],[649.5,737.6],[662.8,765.5],[680,804.9],[703,857]])
bottom=np.array([[-479.2,203.7],[368.5,207.0]])
rear[0]=bottom[1]
def smooth(P,s,n=400,tight=()):
    """Gaussian smoothing along the arc, ends kept (point reflection)."""
    Q=resample(P,n);h=np.linalg.norm(np.diff(P,axis=0),axis=1).sum()/(n-1);k=int(4*s/h)+1;k=min(k,n-2)
    e=np.vstack([2*Q[0]-Q[k:0:-1],Q,2*Q[-1]-Q[-2:-k-2:-1]]);w=np.exp(-.5*(np.arange(-k,k+1)*h/s)**2);w/=w.sum()
    return np.stack([np.convolve(e[:,i],w,'valid') for i in range(2)],1)
kc=np.array([-147.5,617.15])           # step corner stays tight
i=10
a=np.vstack([top[:9],[[-151.5,612.8]],kc[None]]);b=np.vstack([kc[None],top[11:]])
TOP=np.vstack([smooth(a,11),smooth(b,16)[1:]]);TOP=smooth(TOP,5.0,900);REAR=smooth(rear,22)
OUT=Polygon(np.vstack([bottom,REAR[1:],TOP[::-1]]))
# ---- groove line E: rib panel outline (bottom of the groove)
ZT,ZB=471.3,323.4
def rounded(poly,r):return poly.buffer(-r,quad_segs=32).buffer(r,quad_segs=32)
def outline_E():
    # rear side from the mesh groove
    rr=np.array([[333,ZB],[371,ZB],[383,331],[394,344],[416.5,380],[443.5,430],[455,452],[460,ZT],[400,ZT]])
    big=Polygon([(-200,ZB)]+[tuple(p) for p in [(371,ZB),(388.5,332.5),(416.5,380),(443.7,430),(455,455),(462.5,ZT)]]+[(-200,ZT)])
    p=big.difference(Point(CY,CZ).buffer(RE,quad_segs=128))
    p=max(p.geoms,key=lambda g:g.area if g.centroid.x>0 else 0) if p.geom_type!='Polygon' else p
    # big radii on the two rear corners, small on the two noses
    rearp=rounded(p,17);front=rounded(p,5)
    from shapely.geometry import box
    return front.intersection(box(-300,0,100,900)).union(rearp.intersection(box(100,0,900,900))).buffer(.01)
EP=outline_E()
def ringpts(poly):
    q=np.array(poly.exterior.coords)[:-1]
    if Polygon(q).exterior.is_ccw is False:q=q[::-1]
    return q
def outer_d(p,line):   # distance of points to a polyline
    l=LineString(line);return np.array([l.distance(Point(*q)) for q in np.atleast_2d(p)])
# ---- base surface x=B(y,z)
def _base():
    p,fi=trimesh.sample.sample_surface(A,14000,seed=3);n=A.face_normals[fi];q=p[:,1:]
    r=np.hypot(*(q-CEN).T);inE=np.array([EP.contains(Point(*v)) for v in q]);dE=np.array([EP.exterior.distance(Point(*v)) for v in q])
    rw=np.interp(q[:,1],[640,700,760,857],[21,17,10,4]);ok=(np.abs(n[:,0])>np.where(q[:,0]>540,.6,.8))&(r>124)&(outer_d(q,TOP)>rw)&(dE>10)&(outer_d(q,np.vstack([bottom,rear[1:]]))>np.interp(q[:,1],[640,800,857],[9,5,2.5]))&(p[:,0]>560)
    # rib flats: drop samples in the flutes
    ok&=~inE|(np.abs(n[:,1]*1.0+.0)<.1)
    p=p[ok];ref=np.linalg.lstsq(np.c_[np.ones(len(p)),p[:,1:],p[:,1]**2,p[:,1]*p[:,2],p[:,2]**2],p[:,0],rcond=None)[0]
    h=p[p[:,2]>640];p=np.vstack([p[p[:,2]<=640]]);k=np.random.default_rng(0).permutation(len(p))[:2300];return np.vstack([p[k],h])
import pickle
if os.path.exists('base.pkl'):BP=pickle.load(open('base.pkl','rb'))
else:BP=_base();pickle.dump(BP,open('base.pkl','wb'))
_rb=RBFInterpolator(BP[:,1:]/100,BP[:,0],kernel='thin_plate_spline',smoothing=np.interp(BP[:,2],[600,700],[4.,.6]),degree=1)
B=lambda q:_rb(np.atleast_2d(q)/100)
if __name__=='__main__':
    e=B(BP[:,1:])-BP[:,0];print('base resid',np.percentile(abs(e),[50,95,99,100]),len(BP));w=np.argsort(-abs(e))[:300:30];print(np.c_[BP[w],e[w]].round(1))
    # groove bottom of the mesh against E
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    f,ax=plt.subplots(figsize=(26,15));ax.triplot(A.vertices[:,1],A.vertices[:,2],A.faces,lw=.4,color='.6');E=ringpts(EP);ax.plot(*np.vstack([E,E[:1]]).T,'r');ax.plot(*np.array(EP.buffer(9).exterior.coords).T,'b');ax.plot(*TOP.T,'g');ax.plot(*REAR.T,'g')
    G=np.meshgrid(np.linspace(-480,700,240),np.linspace(200,860,140));g=np.c_[G[0].ravel(),G[1].ravel()];v=B(g);m=np.array([OUT.contains(Point(*t)) for t in g]);v[~m]=np.nan
    c=ax.contour(G[0],G[1],v.reshape(G[0].shape),levels=np.arange(560,705,1.),cmap='viridis',linewidths=.8);ax.clabel(c,fontsize=7)
    ax.set_aspect('equal');ax.invert_xaxis();f.tight_layout();f.savefig('plan.png',dpi=70)
