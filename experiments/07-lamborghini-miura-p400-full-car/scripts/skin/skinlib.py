"""Shared helpers for experiment 07. The master skin (out/skin8.json) is frozen; every panel edge that lies on it is a fair curve
saved in curves/<name>.json as {"pts": [[x,y,z]...], "closed": bool} (right half, x >= 0, points on the skin)."""
import json,os,numpy as np,trimesh,viz
from scipy.interpolate import make_lsq_spline
HERE=os.path.dirname(os.path.abspath(__file__)); SKIN=os.path.join(HERE,'out/skin8.json')
_c={}
def skin(level=5):
    if level not in _c:
        f=f'{SKIN[:-5]}_L{level}.npz'
        if not os.path.exists(f) or os.path.getmtime(f)<os.path.getmtime(SKIN):
            c=json.load(open(SKIN));X,T,fo,Q=viz.limit(c,level);k=fo<len(c['F'])//2;np.savez(f,X=X,T=T[k])
        d=np.load(f);_c[level]=trimesh.Trimesh(d['X'],d['T'],process=False)
    return _c[level]
def project(P,level=5):
    """nearest points on the skin -> (points, unit normals outward, distance)"""
    m=skin(level);q,d,t=trimesh.proximity.closest_point(m,np.asarray(P,float))
    bc=trimesh.triangles.points_to_barycentric(m.triangles[t],q);n=np.einsum('ij,ijk->ik',bc,m.vertex_normals[m.faces[t]]);return q,n/np.linalg.norm(n,axis=1)[:,None],d
def dens(P,step=2.):
    P=np.asarray(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];q=np.linspace(0,s[-1],max(3,int(s[-1]/step)+1));return np.stack([np.interp(q,s,P[:,k]) for k in range(3)],-1)
def fair(P,span=150.,ends=True,step=2.):
    """open polyline -> fair cubic with a knot every `span` mm, passing through its two end points"""
    D=dens(P,step);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(D,axis=0),axis=1))];n=max(1,int(round(s[-1]/span)));k=np.linspace(0,s[-1],n+1);t=np.r_[[0]*4,k[1:-1],[s[-1]]*4]
    w=np.ones(len(D))
    if ends: w[[0,-1]]=1e3
    return make_lsq_spline(s,D,t,3,w=w)(s)
def fair_closed(P,harmonics=4,n=400):
    """closed polyline -> smooth closed curve from a few Fourier harmonics (arc-length parameter)"""
    D=dens(np.vstack([P,P[:1]]) if not np.allclose(P[0],P[-1]) else P,1.)[:-1];F=np.fft.fft(D,axis=0)/len(D);q=np.arange(n)/n;o=np.zeros((n,3))
    for h in range(-harmonics,harmonics+1): o+=np.real(np.exp(2j*np.pi*h*q)[:,None]*F[h])
    return o
def save(name,P,closed=False): json.dump(dict(pts=np.round(P,4).tolist(),closed=closed),open(os.path.join(HERE,f'curves/{name}.json'),'w'))
def load(name): d=json.load(open(os.path.join(HERE,f'curves/{name}.json')));return np.array(d['pts']),d['closed']
def rel(P,name): 
    from scipy.spatial import cKDTree
    return cKDTree(dens(load(name)[0],.5)).query(P)
