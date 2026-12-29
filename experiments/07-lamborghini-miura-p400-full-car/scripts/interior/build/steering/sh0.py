from fr import *
np.set_printoptions(precision=1,suppress=True,linewidth=220)
s=load('steeringColumn_a.carpet_001')
l=loops(s)[1];c0,a,R,e=fit_circle(l);a=unit([0,-abs(a[1]),-abs(a[2])]);print('front',c0,a,R)
xx=np.array([1.,0,0]);up=np.cross(xx,a);up=up*np.sign(up[2]);print('up',up)
def cutp(o,n):
    sg=trimesh.intersections.mesh_plane(s,n,o);return np.asarray(sg).reshape(-1,2,3)
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
fig,A=plt.subplots(3,6,figsize=(33,18));A=A.ravel()
for i,h in enumerate((0.5,3,10,20,30,45,60,80,95,105,115,125,133,140,150,160,170,185)):
    S=(cutp(c0+a*h,a)-c0);A[i].add_collection(LineCollection([np.c_[q@xx,q@up] for q in S],colors='k'));A[i].set_xlim(-60,60);A[i].set_ylim(-75,60);A[i].set_aspect('equal');A[i].grid();A[i].set_title(h)
    P=S.reshape(-1,3)
    if len(P):print(h,(P@xx).min(),(P@xx).max(),(P@up).min(),(P@up).max())
plt.tight_layout();plt.savefig('sh0.png',dpi=48)
fig,A=plt.subplots(1,2,figsize=(30,15))
S=cutp(c0+.01*xx,xx)-c0;A[0].add_collection(LineCollection([np.c_[q@a,q@up] for q in S],colors='k'));
for z in(-20,0,20):
    S=cutp(c0+z*up,up)-c0;A[1].add_collection(LineCollection([np.c_[q@a,q@xx] for q in S],colors='k'if z==0 else 'b'))
for q in A:q.set_xlim(-5,220);q.set_ylim(-100,80);q.set_aspect('equal');q.grid()
plt.tight_layout();plt.savefig('sh1.png',dpi=50)
