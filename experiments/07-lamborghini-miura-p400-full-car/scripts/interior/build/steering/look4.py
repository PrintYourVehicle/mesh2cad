from fr import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
np.set_printoptions(precision=2,suppress=True,linewidth=170)
s=load('steeringWheel_a.chrome',pieces=[0]);P=L(s.vertices);print(len(P))
n=s.face_normals@ax
f,A=plt.subplots(1,2,figsize=(26,12))
for l in loops(s):
    q=L(l);A[0].plot(q[:,0],q[:,1],'-o',ms=3);print(len(q),q.min(0),q.max(0))
A[0].set_aspect('equal')
r=np.hypot(P[:,0],P[:,1]);A[1].plot(r,P[:,2],'.');A[1].set_aspect('equal');A[1].grid();plt.tight_layout();plt.savefig('l4.png',dpi=65)
# bottom spoke verts
import collections
fr=n>.5;bk=n<-.5;print('area front',s.area_faces[fr].sum(),'back',s.area_faces[bk].sum(),'side',s.area_faces[~fr&~bk].sum())
b=P[(abs(P[:,0])<45)&(P[:,1]<-30)];print(b[np.lexsort((b[:,0],b[:,2],b[:,1]))])
