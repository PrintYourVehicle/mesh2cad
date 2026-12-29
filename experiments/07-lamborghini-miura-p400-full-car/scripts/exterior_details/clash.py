"""Boolean-free clash test between all parts: BVH triangle overlaps, then sampled penetration depth."""
import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *; import bpy, trimesh; from mathutils.bvhtree import BVHTree
D=pickle.load(open(f'{OUT}/final.pkl','rb')); P=[(g,k,V,T) for g,R in D.items() if g!='roof_vent_cutters' for k,(V,T,m) in R.items() if not k.endswith('_right')]
B_=[BVHTree.FromPolygons(V.tolist(),T.tolist()) for _,_,V,T in P]; lo=[V.min(0) for *_,V,_ in P]; hi=[V.max(0) for *_,V,_ in P]
def depth(i,j,ids):
    """deepest of up to 150 vertices of i next to the crossing, inside j, mm (ray parity in 3 directions)"""
    V=P[i][2][np.unique(P[i][3][ids])]; V=V[((V>lo[j])&(V<hi[j])).all(1)]
    if len(V)>150: V=V[np.linspace(0,len(V)-1,150).astype(int)]
    w=0
    for v in V:
        n=B_[j].find_nearest(v)
        if n[3]<=w: continue
        c=0
        for d in ((.31,.17,.935),(-.7,.5,.51),(.2,-.95,.24)):
            q=v; h=0
            while h<60:
                r=B_[j].ray_cast(tuple(q),d)
                if r[0] is None: break
                h+=1; q=np.array(r[0])+np.array(d)*.01
            c+=h%2
        if c>=2: w=n[3]
    return w
R=[]
for i in range(len(P)):
    for j in range(i+1,len(P)):
        if (lo[i]<hi[j]).all() and (lo[j]<hi[i]).all() and (o:=B_[i].overlap(B_[j])):
            o=np.array(o); d=max(depth(i,j,np.unique(o[:,0])),depth(j,i,np.unique(o[:,1])))
            if d>.3: R.append((round(float(d),2),P[i][1],P[j][1]))
R.sort(reverse=True); json.dump(R,open(f'{OUT}/clash.json','w')); [print(*r) for r in R[:45]]; print(len(R))
