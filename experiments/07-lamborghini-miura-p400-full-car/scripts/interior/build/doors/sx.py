import small
from itk import *
import bpy
from mathutils.bvhtree import BVHTree
c,_=small.latch();X,T,*_=limit(c,4)
t=BVHTree.FromPolygons(X.tolist(),T.tolist());P=[(a,b) for a,b in t.overlap(t) if a<b and not set(T[a])&set(T[b])]
import scipy.sparse.csgraph as cg
lab=trimesh.graph.connected_component_labels(trimesh.Trimesh(X,T,process=False).face_adjacency,node_count=len(T))
print(len(P));m=np.array([X[T[a]].mean(0) for a,b in P]);print(m.min(0),m.max(0),collections.Counter((lab[a],lab[b]) for a,b in P))
