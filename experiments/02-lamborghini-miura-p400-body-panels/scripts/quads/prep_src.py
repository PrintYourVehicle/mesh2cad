# prep.py variant that reads a given skin file
import sys, numpy as np, trimesh
sys.path.insert(0, '/home/claude/v2'); from load import boundary_loops
name, sym, src, dst = sys.argv[1], sys.argv[2] == 'sym', sys.argv[3], sys.argv[4]
m = trimesh.load(src, process=False)
if sym: m = trimesh.intersections.slice_mesh_plane(m, [1, 0, 0], [0, 0, 0])
else:
    parts = m.split(only_watertight=False); m = max([p for p in parts if p.centroid[0] > 0], key=lambda p: p.area)
m.merge_vertices(); m.remove_unreferenced_vertices(); m.export(dst); print(name, len(m.faces), 'tris', [len(l) for l in boundary_loops(m)])
