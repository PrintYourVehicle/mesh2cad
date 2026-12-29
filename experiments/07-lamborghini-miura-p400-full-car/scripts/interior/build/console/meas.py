from itk import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
L='CenterConsoleStructure_a.blkleather_mgl'
P=[load(L,pieces=[i]) for i in range(6)]+[load('handBrake_a.blkleather_mgl'),load('handBrake_a.metalpainted_001')]
cols=['k','r','g','b','orange','m','c','y']
def seg(m,o,n):return trimesh.intersections.mesh_plane(m,np.array(n,float),np.array(o,float))
def pl(a,k,v,axes):
    o=[0,0,0];o[k]=v+.013;n=[0,0,0];n[k]=1
    for m,c in zip(P,cols):
        s=seg(m,o,n)
        for q in s:a.plot(q[:,axes[0]],q[:,axes[1]],'.-',color=c,lw=1,ms=4)
    a.set_title(f'{"xyz"[k]}={v}');a.set_aspect('equal');a.grid(alpha=.4)
f,ax=plt.subplots(4,3,figsize=(30,34));ax=ax.ravel()
for a,y in zip(ax,[-600,-500,-400,-340,-280,-160,-60,30,80,200,300,440]):pl(a,1,y,(0,2))
f.tight_layout();f.savefig('secy.png',dpi=62)
f,ax=plt.subplots(6,1,figsize=(30,60));ax=ax.ravel()
for a,x in zip(ax,[0,-90,-120,-130,120,130]):pl(a,0,x,(1,2))
f.tight_layout();f.savefig('secx.png',dpi=55)
