from loc import *
from panel import A,uA,CEN
import bpy;from mathutils.bvhtree import BVHTree
c=Cage.of(json.load(open('/root/work/parts/stack/gauge_needles/gauge_needles.json')));X,T,*_=limit(c,4);t=BVHTree.FromPolygons(X.tolist(),T.tolist())
P=[(a,b) for a,b in t.overlap(t) if a<b and not set(T[a])&set(T[b])];C=W(CEN)[3]
n=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]])
for a,b in P:p=X[T[a]].mean(0)-C;print(np.round([p@EX,p@uA,p@A],3),n[a]@A,n[b]@A)
