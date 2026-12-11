import numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from collections import Counter
m=trimesh.load('work/hood_sc.ply',process=False); V=m.vertices
ang=np.degrees(m.face_adjacency_angles); ed=m.face_adjacency_edges; cv=m.face_adjacency_convex
fig,axs=plt.subplots(1,2,figsize=(18,9),gridspec_kw={'width_ratios':[3,1]})
for ax,(xl,zl) in zip(axs,[((80,470),(1030,1450)),((-5,45),(1300,1400))]):
    for (a,b),A,c in zip(ed,ang,cv):
        P=V[[a,b]]
        if not (P[:,0].max()>xl[0] and P[:,0].min()<xl[1] and P[:,2].max()>zl[0] and P[:,2].min()<zl[1]): continue
        if A>12: ax.plot(P[:,2],P[:,0],color='red' if c else 'blue',lw=1+A/30)
    e=np.sort(m.edges,axis=1); cnt=Counter(map(tuple,e))
    for k,v in cnt.items():
        if v==1: P=V[list(k)]; ax.plot(P[:,2],P[:,0],'k-',lw=2)
    ax.triplot(V[:,2],V[:,0],m.faces,lw=0.2,color='gray')
    s=(V[:,0]>xl[0])&(V[:,0]<xl[1])&(V[:,2]>zl[0])&(V[:,2]<zl[1])
    for i in np.where(s)[0][::1]:
        if ax is axs[1] or i%2==0: ax.text(V[i,2],V[i,0],'%.0f'%V[i,1],fontsize=5,color='green')
    ax.set_xlim(*zl);ax.set_ylim(*xl);ax.set_aspect('equal');ax.set_xlabel('Z');ax.set_ylabel('X')
axs[0].set_title('Vent region: red=convex crease, blue=concave crease, black=open boundary, green=Y values')
axs[1].set_title('Badge recess')
fig.tight_layout();fig.savefig('log_img/09_crease_map.png',dpi=90)
