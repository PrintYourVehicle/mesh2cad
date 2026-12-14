# Trim tightly rolled return lips at the panel edges (the part that curls back into the gap), then tidy pinches.
import sys, numpy as np, trimesh, collections
from scipy.spatial import cKDTree
sys.path.insert(0, '/home/claude/v2'); from load import boundary_loops
def tidy(m):
    for _ in range(10):   # drop faces hanging on by one vertex or with 2+ open edges (pinches, slivers)
        F = m.faces; ec = collections.Counter(map(tuple, np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)))
        be = np.array([[ec[tuple(sorted((f[k], f[(k + 1) % 3])))] == 1 for k in range(3)] for f in F])
        vb = collections.Counter(v for e, c in ec.items() if c == 1 for v in e)
        pinch = np.array([v for v, c in vb.items() if c > 2], int)
        pm = np.zeros(len(m.vertices), bool); pm[pinch] = True
        drop = (be.sum(1) >= 2) | pm[F].any(1)
        if not drop.any(): break
        m = trimesh.Trimesh(m.vertices, F[~drop], process=False); m.remove_unreferenced_vertices()
    parts = m.split(only_watertight=False); A = sum(p.area for p in parts)
    return trimesh.util.concatenate([p for p in parts if p.area > 0.004 * A])
def peel(name, src, dst, band=12.0, ang=60.0):
    m = trimesh.load(src, process=False); a0 = m.area; L0 = len(boundary_loops(m))
    for it in range(3):
        bl = np.concatenate(boundary_loops(m)); db = cKDTree(m.vertices[bl]).query(m.triangles_center)[0]
        fn = m.face_normals; c = m.triangles_center
        ref = np.where((db > band + 8) & (db < band + 40))[0]
        if not len(ref): break
        j = cKDTree(c[ref]).query(c)[1]; a = np.degrees(np.arccos(np.clip((fn * fn[ref[j]]).sum(1), -1, 1)))
        onb = np.zeros(len(m.vertices), bool); onb[bl] = True
        cand = (db < band) & (a > ang); seed = cand & onb[m.faces].any(1)
        nb = collections.defaultdict(list)
        for x, y in m.face_adjacency: nb[x].append(y); nb[y].append(x)
        pe = seed.copy(); st = list(np.where(seed)[0])
        while st:
            f = st.pop()
            for g in nb[f]:
                if cand[g] and not pe[g]: pe[g] = True; st.append(g)
        if not pe.any(): break
        m = trimesh.Trimesh(m.vertices, m.faces[~pe], process=False); m.remove_unreferenced_vertices(); m = tidy(m)
    m.export(dst); print(f'{name}: trimmed {100*(1-m.area/a0):.2f}% of area; boundary loops {L0} -> {len(boundary_loops(m))}')
if __name__ == '__main__':
    for n in sys.argv[1:]: peel(n, f'skin_pre_{n}.obj', f'skinp_{n}.obj')
