from fr import *
np.set_printoptions(precision=2,suppress=True,linewidth=200)
rod=load('steeringColumn_a.metalpainted_001',pieces=[0]);V=rod.vertices;k=V[:,0]<480;p0,p1=V[k].mean(0),V[~k].mean(0);d=unit(p1-p0);print('rod',p0,p1,d,'r',np.linalg.norm((V[k]-p0)-((V[k]-p0)@d)[:,None]*d,axis=1).max(),np.linalg.norm((V[~k]-p1)-((V[~k]-p1)@d)[:,None]*d,axis=1).max(),np.linalg.norm(p1-p0))
g=load('steeringColumn_a.blkplastic_lgl',pieces=[1]);G=g.vertices;c,_,Vt=np.linalg.svd(G-G.mean(0),full_matrices=False);print('pca',Vt,G.mean(0))
gd=Vt[0]*np.sign(Vt[0][0]);w=Vt[1];h=Vt[2];c=G.mean(0)
t=(G-c)@gd
def cutp(o,n):return np.asarray(trimesh.intersections.mesh_plane(g,n,o)).reshape(-1,2,3)
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
T=np.r_[np.linspace(t.min()+.5,t.max()-.3,15)];fig,A=plt.subplots(3,6,figsize=(30,15));A=A.ravel();pr=[]
for i,q in enumerate(T):
    S=cutp(c+gd*q,gd)-c;A[i].add_collection(LineCollection([np.c_[s@w,s@h] for s in S]));A[i].set_xlim(-14,14);A[i].set_ylim(-10,10);A[i].set_aspect('equal');A[i].set_title(round(q,1));A[i].grid();P=S.reshape(-1,3);print(round(q,1),(P@w).min(),(P@w).max(),(P@h).min(),(P@h).max())
for a,(n,m,l) in zip(A[15:],((h,w,0),(w,h,0))):
    S=cutp(c,n)-c;a.add_collection(LineCollection([np.c_[s@gd,s@m] for s in S]));a.set_xlim(t.min()-1,t.max()+1);a.set_ylim(-14,14);a.set_aspect('equal')
A[17].remove()
plt.tight_layout();plt.savefig('st0.png',dpi=50)
print('t range',t.min(),t.max(),'levels',np.unique(t.round(0),return_counts=True))
for i in(1,2):
    b=load('steeringColumn_a.metalpainted_001',pieces=[i]);print('bolt',b.vertices[np.argsort(b.vertices[:,0])])
