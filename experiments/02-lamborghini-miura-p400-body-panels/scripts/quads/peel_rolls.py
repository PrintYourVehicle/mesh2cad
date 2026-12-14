# Remove rolled return edges (the panel turning into a gap or opening) from a cleaned skin.
# Faces are peeled only by growing inward from the boundary, and only while their normal is turned >ang away from
# the surface just inside the band, so nothing in the middle of a panel can be cut out.
import sys, numpy as np, trimesh, collections
from scipy.spatial import cKDTree
sys.path.insert(0, '/home/claude/v2'); from load import boundary_loops
def peel(name, band=9.0, ang=40.0):
    m = trimesh.load(f'skin_{name}.obj', process=False); V, F = m.vertices, m.faces
    loops0 = len(boundary_loops(m))
    bl = np.concatenate(boundary_loops(m)); db = cKDTree(V[bl]).query(m.triangles_center)[0]; fn = m.face_normals
    c = m.triangles_center; ref = np.where((db > band + 6) & (db < band + 30))[0]
    j = cKDTree(c[ref]).query(c)[1]; a = np.degrees(np.arccos(np.clip((fn * fn[ref[j]]).sum(1), -1, 1)))
    cand = (db < band) & (a > ang)
    onb = np.zeros(len(V), bool); onb[bl] = True
    seed = cand & onb[F].any(1)
    nbr = collections.defaultdict(list)
    for x, y in m.face_adjacency: nbr[x].append(y); nbr[y].append(x)
    peel = seed.copy(); stack = list(np.where(seed)[0])
    while stack:
        f = stack.pop()
        for g in nbr[f]:
            if cand[g] and not peel[g]: peel[g] = True; stack.append(g)
    s = trimesh.Trimesh(V, F[~peel], process=False); s.remove_unreferenced_vertices()
    parts = s.split(only_watertight=False); A = sum(p.area for p in parts)
    s = trimesh.util.concatenate([p for p in parts if p.area > 0.004 * A])
    loops1 = len(boundary_loops(s))
    print(f'{name}: peeled {peel.sum()} faces ({100*m.area_faces[peel].sum()/m.area:.1f}% of area); boundary loops {loops0} -> {loops1}')
    s.export(f'skin2_{name}.obj')
for n in sys.argv[1:]: peel(n)
