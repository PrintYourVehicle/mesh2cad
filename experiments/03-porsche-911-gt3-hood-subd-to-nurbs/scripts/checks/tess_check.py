import sys, numpy as np, trimesh
from OCP.BRepTools import BRepTools
from OCP.TopoDS import TopoDS_Shape
from OCP.BRep import BRep_Builder
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
sh = TopoDS_Shape(); BRepTools.Read_s(sh, sys.argv[1], BRep_Builder())
BRepMesh_IncrementalMesh(sh, 0.05, False, 0.2, True)
w = StlAPI_Writer(); w.Write(sh, sys.argv[2])
m = trimesh.load(sys.argv[2]); m.merge_vertices()
import bpy
from mathutils.bvhtree import BVHTree
t = BVHTree.FromPolygons(m.vertices.tolist(), m.faces.tolist(), all_triangles=True, epsilon=0.0); F = m.faces
pr = [(a, b) for a, b in t.overlap(t) if not set(F[a]) & set(F[b])]
print('tris', len(F), 'watertight', m.is_watertight, 'volume cm3 %.1f' % (abs(m.volume) / 1e3), 'self-intersecting pairs', len(pr))
if pr:
    C = m.triangles_center[np.unique(np.array(pr).ravel())]; print('  around', np.round(C.mean(0)), 'spread', np.round(np.ptp(C, 0)))
    np.save(sys.argv[2] + '.x.npy', C)
