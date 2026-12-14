import numpy as np, pickle, sys, trimesh; sys.path.insert(0,'work')
from matplotlib.path import Path
from scipy.interpolate import BSpline
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']
def grid_tris(nu,nv):
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv-1),indexing='ij'); a=i*nv+j; b=a+nv; 
    return np.r_[np.c_[a.ravel(),b.ravel(),(a+1).ravel()],np.c_[(a+1).ravel(),b.ravel(),(b+1).ravel()]]
def hf_region(f,outer,holes=(),step=1.0):
    lo=outer.min(0)-step; hi=outer.max(0)+step
    xs=np.arange(lo[0],hi[0]+step,step); zs=np.arange(lo[1],hi[1]+step,step)
    X,Z=np.meshgrid(xs,zs,indexing='ij'); pts=np.c_[X.ravel(),Z.ravel()]
    ins=Path(outer).contains_points(pts)
    for h in holes: ins&=~Path(h).contains_points(pts)
    Y=np.full(len(pts),np.nan); Y[ins]=f.ev(pts[ins,0],pts[ins,1])
    V=np.c_[pts[:,0],Y,pts[:,1]]; T=grid_tris(len(xs),len(zs)); T=T[ins[T].all(1)]
    return V,T
def ruled_tess(R,nu=3000,nv=None):
    tu=R['tu']; u=np.linspace(tu[0],tu[-1],nu); rows=[BSpline(tu,R['net'][:,k],3)(u) for k in range(R['net'].shape[1])]
    V=np.vstack([np.stack(rows,1).reshape(-1,3)]); T=grid_tris(nu,len(rows)); return V,T
xz=lambda n: C[n][:,[0,2]]
outerS=np.vstack([xz('CinA'),xz('CinB'),xz('symF'),xz('Tb'),xz('symR')]); holeS=np.vstack([xz('T'),xz('CL')])
parts=[hf_region(d['S'],outerS,[holeS],step=float(sys.argv[2]) if len(sys.argv)>2 else 1.0),
       hf_region(d['F'],np.vstack([xz('CL'),xz('Bi'),xz('Ot'),xz('Bo')[::-1]]),step=0.5),ruled_tess(d['L'],800),
       hf_region(d['Fb'],np.vstack([xz('Bb'),xz('symB')]),step=0.3),
       ruled_tess(d['W']),ruled_tess(d['Wb'],600),ruled_tess(d['R'],3000),ruled_tess(d['R2'],4000)]
Vs=[];Ts=[];o=0
for V,T in parts: Vs.append(V); Ts.append(T+o); o+=len(V)
mesh=trimesh.Trimesh(np.vstack(Vs),np.vstack(Ts),process=False); mesh.remove_unreferenced_vertices()
mesh.export(sys.argv[1] if len(sys.argv)>1 else 'work/cad_tess_py.stl'); print('tess tris',len(mesh.faces),'area',round(mesh.area))
