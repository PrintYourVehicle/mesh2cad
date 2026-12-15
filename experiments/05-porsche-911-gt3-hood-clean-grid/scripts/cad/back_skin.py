# Back skin of an SDF-thickened solid, as the target for fitting the inner copy of a SubD cage (cage_thicken.py --back).
# Keep every solid face deeper than 1.5 mm EXCEPT the edge walls (faces whose nearest outer-surface point lies on an open
# edge). Two wrong targets we tried first: "deeper than 1 mm" keeps part of the edge walls, so the inner skin's edge is
# pulled up and the wall thins toward every opening (down to 1.6 mm); "faces facing away" also drops the rib's step faces,
# leaving holes along the rib whose edges attract the inner skin's edge points (12 self-intersections).
# usage: back_skin.py solid.stl design_surface.stl back.obj
import sys, numpy as np, trimesh
from scipy.spatial import cKDTree
s = trimesh.load(sys.argv[1]); d = trimesh.load(sys.argv[2])
cp, dist, tri = trimesh.proximity.closest_point(d, s.triangles_center)
E = d.edges_sorted; u, cnt = np.unique(E, axis=0, return_counts=True); be = u[cnt == 1]
bpts = np.vstack([np.linspace(d.vertices[a], d.vertices[b], 6) for a, b in be])
onedge = cKDTree(bpts).query(cp)[0] < 0.3
back = s.submesh([np.where((dist > 1.5) & ~onedge)[0]], append=True)
back = max(back.split(only_watertight=False), key=lambda m: m.area)
back.export(sys.argv[3]); print('back skin', len(back.faces), 'faces, boundary loops', len(back.outline().entities))
