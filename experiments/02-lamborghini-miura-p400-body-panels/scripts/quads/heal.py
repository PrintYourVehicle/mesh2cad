# Heal small openings (slots, pinholes): cut back a small collar around each, then fill with a smooth biharmonic
# patch that continues the surrounding surface (all original vertices stay fixed, so tangents carry across).
import sys, numpy as np, trimesh, igl
from scipy.spatial import cKDTree
sys.path.insert(0, '/home/claude/v2'); from load import boundary_loops

def perim(V, l): return np.linalg.norm(V[l] - V[np.roll(l, -1)], axis=1).sum()

def heal(m, max_perimeter=200.0, collar=0.0):
    allL = boundary_loops(m)
    small = [l for l in allL if perim(m.vertices, l) < max_perimeter]
    bigpts = np.vstack([m.vertices[l] for l in allL if perim(m.vertices, l) >= max_perimeter])
    if not small: return m, 0
    centres = np.array([m.vertices[l].mean(0) for l in small])
    pts = np.vstack([m.vertices[l] for l in small])
    d = cKDTree(pts).query(m.vertices)[0]
    keep = ~(d[m.faces] < collar).any(1) if collar > 0 else np.ones(len(m.faces), bool)
    m = trimesh.Trimesh(m.vertices, m.faces[keep], process=False); m.remove_unreferenced_vertices()
    V = np.asarray(m.vertices).copy(); F = np.asarray(m.faces).copy(); n0 = len(V)
    tc = cKDTree(centres); nfill = 0
    for l in boundary_loops(m):
        c = V[l].mean(0)
        if cKDTree(bigpts).query(V[l])[0].min() < 1e-6: continue        # never fill the real outline / big openings
        a, b = l[0], l[1]
        has_ab = any(((F[:, k] == a) & (F[:, (k + 1) % 3] == b)).any() for k in range(3))
        rings = [np.asarray(l)]
        for t in (0.75, 0.5, 0.25):                       # concentric rings: no new vertex on the existing edge
            ids = np.arange(len(V), len(V) + len(l)); V = np.vstack([V, c + t * (V[l] - c)]); rings.append(ids)
        ci = len(V); V = np.vstack([V, c]); tri = []
        for r0, r1 in zip(rings[:-1], rings[1:]):
            for k in range(len(l)):
                p, q = r0[k], r0[(k + 1) % len(l)]; p2, q2 = r1[k], r1[(k + 1) % len(l)]
                tri += [[p, q, q2], [p, q2, p2]]
        r = rings[-1]; tri += [[r[k], r[(k + 1) % len(l)], ci] for k in range(len(l))]
        tri = np.array(tri)
        if has_ab: tri = tri[:, ::-1]
        F = np.vstack([F, tri]); nfill += 1
    # biharmonic fill: every vertex that existed before the fill is fixed
    b = np.arange(n0); bc = V[:n0]
    W = igl.harmonic(V, F.astype(np.int64), b.astype(np.int64), bc, 2)
    V[n0:] = W[n0:]
    out = trimesh.Trimesh(V, F, process=False); out.merge_vertices()
    return out, nfill

if __name__ == '__main__':
    name = sys.argv[1]
    m = trimesh.load(f'skin_{name}.obj', process=False)
    h, n = heal(m)
    print(name, 'healed openings:', n, 'loops before', len(boundary_loops(m)), 'after', len(boundary_loops(h)))
    h.export(f'skinh_{name}.obj')
