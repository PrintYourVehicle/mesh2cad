from belt import *
import bpy;from mathutils.bvhtree import BVHTree
for q in(tongue,buck,short):
    X,T_=limit(q)[:2];t=BVHTree.FromPolygons(X.tolist(),T_.tolist());P_=[(a,b) for a,b in t.overlap(t) if a<b and not set(T_[a])&set(T_[b])]
    n=np.cross(X[T_][:,1]-X[T_][:,0],X[T_][:,2]-X[T_][:,0]);A=np.linalg.norm(n,axis=1);n/=A[:,None]
    print(q.name,len(P_),'min tri area',A.min());
    for a,b in P_[:6]:
        print('  dot',round(float(n[a]@n[b]),4),'plane dist',round(float(abs((X[T_[b]].mean(0)-X[T_[a]].mean(0))@n[a])),5),'in-plane centre dist',np.linalg.norm(X[T_[b]].mean(0)-X[T_[a]].mean(0)).round(3),'min vertex dist',cKDTree(X[T_[a]]).query(X[T_[b]])[0].min().round(4),'size',np.sqrt(A[[a,b]]).round(2),X[T_[a]].mean(0).round(1))
    # folded triangles: against the plate normal
    if q is not short:
        up=n[np.argmax(A)];print('  tilted',np.sum((abs(abs(n@up)-1)>1e-3)&(abs(n@up)>1e-2)))
