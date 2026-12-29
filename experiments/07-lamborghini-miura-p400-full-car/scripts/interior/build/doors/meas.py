from itk import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
A=load('doorCardLF_a.blkleather_bump_mgl')
C=load('doorCardLF_a.chrome');R=load('doorCardLF_a.rubbertrim');T=load('doorCardLF_a.metalpainted_001')
seg=lambda m,o,n:trimesh.intersections.mesh_plane(m,n,o)
f,ax=plt.subplots(4,1,figsize=(28,17))
for a,z in zip(ax,[300,380,430,560]):
    for m,c in((A,'k'),(C,'orange'),(T,'g'),(R,'m')):
        s=seg(m,(0,0,z),(0,0,1));a.add_collection(LineCollection(s[:,:,[1,0]],colors=c));a.plot(s[:,:,1].ravel(),s[:,:,0].ravel(),'.',ms=3,color=c)
    a.set_xlim(720,-500);a.set_aspect('equal');a.set_title(z);a.grid(alpha=.4)
f.tight_layout();f.savefig('sec_z.png',dpi=70)
f,ax=plt.subplots(1,8,figsize=(26,16))
for a,y in zip(ax,[-470,-300,-180,-100,0,200,450,560]):
    for m,c in((A,'k'),(C,'orange'),(T,'g'),(R,'m')):
        s=seg(m,(0,y,0),(0,1,0));a.add_collection(LineCollection(s[:,:,[0,2]],colors=c));a.plot(s[:,:,0].ravel(),s[:,:,2].ravel(),'.',ms=3,color=c)
    a.set_xlim(640,745);a.set_ylim(190,690);a.set_aspect('equal');a.set_title(y);a.grid(alpha=.4)
f.tight_layout();f.savefig('sec_y.png',dpi=75)
