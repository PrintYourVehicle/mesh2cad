# painter's-algorithm 3D view of a mesh (half or full) with optional overlays (chains, cage edges, creases)
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection, LineCollection
def cam(d, up=(0,0,1)):
    d=np.asarray(d,float); d/=np.linalg.norm(d); r=np.cross(up,d)
    if np.linalg.norm(r)<1e-6: r=np.cross((0,1,0),d)
    r/=np.linalg.norm(r); u=np.cross(d,r); return r,u,d
def draw(ax, V, F, d, lines=(), center=None, light=(0.3,-0.4,1), fc=None, alpha=1.0, title=''):
    r,u,dd=cam(d); C=V.mean(0) if center is None else np.asarray(center)
    P=np.c_[(V-C)@r,(V-C)@u]; depth=(V-C)@dd
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    L=np.asarray(light,float); L/=np.linalg.norm(L)
    sh=0.35+0.65*np.abs(n@L); facing=(n@dd)>0
    col=np.c_[sh*0.85,sh*0.88,sh*0.95] if fc is None else fc*sh[:,None]
    col=np.where(facing[:,None],col,col*np.array([1.0,0.8,0.8]))
    o=np.argsort(depth[F].mean(1))
    ax.add_collection(PolyCollection(P[F[o]],facecolors=np.c_[col[o],np.full(len(o),alpha)],edgecolors='none'))
    for seg,c,w in lines:
        seg=np.asarray(seg); q=np.c_[(seg-C)@r,(seg-C)@u]
        if seg.ndim==3: q=np.stack([np.c_[(s-C)@r,(s-C)@u] for s in seg]); ax.add_collection(LineCollection(q,colors=c,linewidths=w))
        else: ax.plot(q[:,0],q[:,1],'-',color=c,lw=w)
    ax.set_aspect('equal'); ax.autoscale(); ax.axis('off'); ax.set_title(title,fontsize=9)
    return r,u,C
