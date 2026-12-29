from itk import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
np.set_printoptions(suppress=True,linewidth=200)
a=unit((0,.956,-.293));w=np.array([0,.293,.956])
h=load('handBrake_a.metalpainted_001',pieces=[0]);t=load('handBrake_a.metalpainted_001',pieces=[2]);g=load('handBrake_a.blkleather_mgl');o=np.array([110.6,104.,310.6])
f,ax=plt.subplots(3,4,figsize=(24,17));ax=ax.ravel();k=0
for s in(-7,-3,2,50,94,100,104,115,130):
    A=ax[k];k+=1
    for m,c in((h,'k'),(t,'r'),(g,'b')):
        for q in trimesh.intersections.mesh_plane(m,a,o+a*(s+.01)):p=q-o;A.plot(p[:,0],p@w,c+'.-')
    A.set_title(f's={s}');A.set_aspect('equal');A.grid()
f.tight_layout();f.savefig('hb1.png',dpi=55)
f,ax=plt.subplots(2,4,figsize=(24,12));ax=ax.ravel()
for A,y in zip(ax,(233.8,240,265,290,320,350,372,376)):
    for q in trimesh.intersections.mesh_plane(g,(0,1.,0),(0,y+.01,0)):A.plot(q[:,0],q[:,2],'b.-')
    for q in trimesh.intersections.mesh_plane(h,(0,1.,0),(0,y+.01,0)):A.plot(q[:,0],q[:,2],'k.-')
    A.set_title(y);A.set_aspect('equal');A.grid()
f.tight_layout();f.savefig('hb2.png',dpi=55)
for m,n in((h,'grip'),(t,'tip')):
    V=np.unique(m.vertices.round(2),axis=0);s=(V-o)@a;print(n,np.c_[s,V[:,0]-110.6,(V-o)@w][np.argsort(s)].round(1).tolist())
