from fr import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
np.set_printoptions(precision=2,suppress=True,linewidth=170)
s=load('steeringWheel_a.chrome',pieces=[0]);t=s.copy()
P=L(s.vertices);n=s.face_normals@ax
t.update_faces(n>.9);t.remove_unreferenced_vertices();ls=[L(l) for l in loops(t)]
f,A=plt.subplots(1,1,figsize=(26,20))
for q in ls:A.plot(q[:,0],q[:,1],'k-o',ms=3)
ar=np.radians(np.arange(0,360,1))
print([len(q) for q in ls])
print('outline',ls[0]);
for q in ls[1:]:print(q)
# rotated side spokes
for a in(98,99,100,101,102):
    a=np.radians(a);R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    b=ls[0][ls[0][:,1]<-60][:,:2]@R.T
    from scipy.spatial import cKDTree
    d=cKDTree(resample(ls[0],4000)[:,:2]).query(b)[0];print(np.degrees(a),d.mean(),d.max())
    if abs(np.degrees(a)-100)<.1:A.plot(b[:,0],b[:,1],'r.')
A.set_aspect('equal');A.grid();A.set_xlim(-180,60);plt.tight_layout();plt.savefig('l6.png',dpi=60)
r=np.hypot(P[:,0],P[:,1]);T=L(t.vertices);r=np.hypot(T[:,0],T[:,1]);o=np.argsort(r);print(np.c_[r[o],T[o]][::4])
