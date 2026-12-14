# Find thin double sheets (a panel folded back on itself, e.g. a door window frame) and drop the inner sheet.
import sys, numpy as np, trimesh, networkx as nx
from trimesh.ray.ray_pyembree import RayMeshIntersector
def run(name, src, dst, gap=15.0):
    m = trimesh.load(src, process=False)
    raw = trimesh.load(f'raw_{name}.obj', process=False); esc_raw = np.load(f'vis_{name}.npy')   # visibility with every car part (glass included)
    from scipy.spatial import cKDTree
    j = cKDTree(raw.triangles_center).query(m.triangles_center)[1]; esc = esc_raw[j].astype(float)
    R = RayMeshIntersector(m); c = m.triangles_center; n = m.face_normals
    loc, ri, ti = R.intersects_location(c - 0.05 * n, -n, multiple_hits=False)
    partner = -np.ones(len(c), int); dist = np.full(len(c), np.inf)
    dist[ri] = np.linalg.norm(loc - c[ri], axis=1); partner[ri] = ti
    dbl = (dist < gap) & (partner >= 0)
    dbl[dbl] &= (n[dbl] * n[partner[dbl]]).sum(1) < -0.3
    # per face: the sheet that is harder to see from outside (glass and all parts as occluders) is the inner one;
    # smooth that decision over neighbouring faces so whole sheets go, never speckles
    score = np.zeros(len(c)); score[dbl] = np.sign(esc[partner[dbl]] - esc[dbl])   # +1: I am the inner sheet
    ad = m.face_adjacency
    import scipy.sparse as sp
    A_ = sp.coo_matrix((np.ones(2 * len(ad)), (np.r_[ad[:, 0], ad[:, 1]], np.r_[ad[:, 1], ad[:, 0]])), shape=(len(c),) * 2).tocsr()
    for _ in range(6): score = np.where(dbl, 0.5 * score + 0.5 * (A_ @ score) / np.maximum(np.asarray(A_.sum(1)).ravel(), 1), 0)
    drop = dbl & (score > 0.05)
    # only remove inner-sheet regions that reach the panel edge (return flanges); never punch holes in the middle,
    # and keep any removal that would add a boundary loop
    sys.path.insert(0, '/home/claude/v2'); from load import boundary_loops
    onb = np.zeros(len(m.vertices), bool)
    for l in boundary_loops(m): onb[l] = True
    g = nx.Graph(); g.add_nodes_from(np.where(drop)[0]); g.add_edges_from(map(tuple, ad[drop[ad[:, 0]] & drop[ad[:, 1]]]))
    nl0 = len(boundary_loops(m)); final = np.zeros(len(c), bool)
    for comp in sorted(nx.connected_components(g), key=len, reverse=True):
        comp = np.array(list(comp))
        if not onb[m.faces[comp]].any(): continue
        trial = final.copy(); trial[comp] = True
        t = trimesh.Trimesh(m.vertices, m.faces[~trial], process=False)
        if len(boundary_loops(t)) <= nl0: final = trial
    drop = final
    s = trimesh.Trimesh(m.vertices, m.faces[~drop], process=False); s.remove_unreferenced_vertices()
    parts = s.split(only_watertight=False); A = sum(p.area for p in parts)
    s = trimesh.util.concatenate([p for p in parts if p.area > 0.004 * A]); s.export(dst)
    print(f'{name}: double-sheet faces {dbl.sum()}, inner sheet dropped {drop.sum()} faces ({100*m.area_faces[drop].sum()/m.area:.1f}% of area)')
for n in sys.argv[1:]: run(n, f'skin_pre_{n}.obj', f'skin3_{n}.obj')
