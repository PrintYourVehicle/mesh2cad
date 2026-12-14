# Half (x >= 0) of a cleaned panel with small holes filled, ready for QuadWild.
import sys, numpy as np, trimesh
sys.path.insert(0, '/home/claude/v2'); from load import boundary_loops
name, sym = sys.argv[1], sys.argv[2] == 'sym'
m = trimesh.load(f'skin_{name}.obj', process=False); V = m.vertices.copy(); F = m.faces.copy()
newF = []; Vl = list(V)
for l in boundary_loops(m):
    per = np.linalg.norm(V[l] - V[np.roll(l, -1)], axis=1).sum()
    if per < 200:                                   # pinholes / slots: fill with a fan
        c = len(Vl); Vl.append(V[l].mean(0))
        for a, b in zip(l, np.roll(l, -1)): newF.append([b, a, c])
V = np.array(Vl); F = np.vstack([F, np.array(newF, int).reshape(-1, 3)]) if newF else F
m = trimesh.Trimesh(V, F, process=False)
trimesh.repair.fix_normals(m) if False else None
if sym:
    m = trimesh.intersections.slice_mesh_plane(m, [1, 0, 0], [0, 0, 0])
else:
    parts = m.split(only_watertight=False); m = max([p for p in parts if p.centroid[0] > 0], key=lambda p: p.area)
m.merge_vertices(); m.remove_unreferenced_vertices()
m.export(f'qw/{name}.obj')
print(name, 'half:', len(m.faces), 'tris, area %.0f cm2' % (m.area / 100), 'loops', [len(l) for l in boundary_loops(m)], 'filled', len(newF) > 0)
