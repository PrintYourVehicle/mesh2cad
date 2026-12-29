from common import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
C=load('doorCardLF_a.chrome');R=load('doorCardLF_a.rubbertrim')
f,ax=plt.subplots(2,5,figsize=(26,13));ax=ax.ravel()
for a,t in zip(ax,[(500,560),(560,600),(590,650),(605,690),(620,715),(633,740),(645,765),(660,795),(675,820),(690,845)]):
    n=np.array([0,.42,.91]);o=np.array([0,*t]);u=np.array([0,-.91,.42]) # u: towards front/up
    for m,c in((A,'k'),(C,'orange'),(R,'m')):
        s=trimesh.intersections.mesh_plane(m,n,o)
        for q in s:a.plot((q-o)@-u,q[:,0],c+'.-' if c!='orange' else '-',color=c,ms=3)
    k=np.linspace(-60,90,60);P=o+k[:,None]*-u;ins=np.array([OUT.contains(Point(*p[1:])) for p in P]);a.plot(k[ins],B(P[:,1:])[ins],'b')
    a.set_aspect('equal');a.set_title(t);a.grid(alpha=.3)
f.tight_layout();f.savefig('horn.png',dpi=65)
