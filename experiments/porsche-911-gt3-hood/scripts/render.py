import numpy as np, trimesh, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
def render(m, path, views, title='', facecolors=None, edges=None, extra=None, figsize=(16,9)):
    fig=plt.figure(figsize=figsize)
    n=len(views)
    for i,(elev,azim,t) in enumerate(views):
        ax=fig.add_subplot(1,n,i+1,projection='3d')
        tris=m.vertices[m.faces]
        if facecolors is None:
            light=np.array([0.3,0.8,0.5]);light/=np.linalg.norm(light)
            s=np.abs(m.face_normals@light)*0.7+0.25
            fc=np.c_[s,s,s*1.05,np.ones_like(s)].clip(0,1)
        else: fc=facecolors
        pc=Poly3DCollection(tris,facecolors=fc,edgecolors=(0,0,0,0.15),linewidths=0.2)
        ax.add_collection3d(pc)
        if edges is not None:
            for seg,col in edges:
                for s in seg: ax.plot(*s.T,color=col,lw=1.2)
        if extra: extra(ax)
        b=m.bounds; c=b.mean(0); r=(b[1]-b[0]).max()/2
        ax.set_xlim(c[0]-r,c[0]+r);ax.set_ylim(c[1]-r,c[1]+r);ax.set_zlim(c[2]-r,c[2]+r)
        ax.set_box_aspect((1,1,1)); ax.view_init(elev,azim,vertical_axis='y'); ax.set_title(t)
        ax.set_xlabel('X');ax.set_ylabel('Y');ax.set_zlabel('Z')
    fig.suptitle(title); fig.tight_layout(); fig.savefig(path,dpi=90); plt.close(fig)
