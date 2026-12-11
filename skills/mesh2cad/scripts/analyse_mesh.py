"""mesh2cad / analyse_mesh.py: first look at one vehicle part before reverse-engineering it.

Usage:
    python analyse_mesh.py PART.(obj|stl|ply) [--mirror-axis x] [--pair OTHER_SIDE_PART] [--out report.json]

Reports topology, boundary loops, scale and coarseness, crease edges, symmetry, and the
best direction to use as a height field. It ends with a STRATEGY recommendation:
  SPLIT_AND_MIRROR  part is centred on the car's mirror plane and symmetric -> build one half, mirror it
  BUILD_ONE_SIDE    part lies entirely on one side; if --pair is given and matches, mirror the finished part
  WHOLE             asymmetric or unique part -> build all of it
Coordinates are used as given (the mesh's own frame). The car's mirror plane is assumed to be
<mirror-axis> = 0, which is the usual convention for game car exports. Check that with the plane offset reported below.
Needs: numpy, scipy, trimesh, networkx.
"""
import argparse, json, sys
import numpy as np, trimesh, networkx as nx
from scipy.spatial import cKDTree

ap = argparse.ArgumentParser()
ap.add_argument('mesh'); ap.add_argument('--mirror-axis', default='x', choices='xyz')
ap.add_argument('--pair', help='mesh of the opposite-side part (e.g. left door when analysing the right door)')
ap.add_argument('--out', help='write the report as JSON')
a = ap.parse_args()
ax = 'xyz'.index(a.mirror_axis)

def load(p):
    m = trimesh.load(p, force='mesh', process=True)   # process=True welds duplicate vertices
    m.remove_unreferenced_vertices(); return m

m = load(a.mesh); V = m.vertices; R = {}
R['triangles'] = int(len(m.faces)); R['vertices'] = int(len(V))
R['bbox_min'] = V.min(0).round(3).tolist(); R['bbox_max'] = V.max(0).round(3).tolist()
R['extent'] = (V.max(0) - V.min(0)).round(3).tolist(); R['area'] = round(float(m.area), 1)
el = m.edges_unique_length
R['edge_length'] = dict(median=round(float(np.median(el)), 3), p5=round(float(np.percentile(el, 5)), 3), p95=round(float(np.percentile(el, 95)), 3))
R['units_guess'] = 'mm' if max(R['extent']) > 50 else ('m (scale x1000 before CAD!)' if max(R['extent']) < 10 else 'unclear')
R['components'] = int(len(m.split(only_watertight=False)))
R['watertight'] = bool(m.is_watertight); R['euler'] = int(m.euler_number)

# boundary loops
E = np.sort(m.edges, axis=1); u, c = np.unique(E, axis=0, return_counts=True)
bnd = u[c == 1]; R['nonmanifold_edges'] = int((c > 2).sum())
G = nx.Graph(); G.add_edges_from(map(tuple, bnd))
loops = sorted([list(cc) for cc in nx.connected_components(G)], key=len, reverse=True)
R['boundary_loops'] = [dict(vertices=len(L), bbox_min=V[L].min(0).round(1).tolist(), bbox_max=V[L].max(0).round(1).tolist()) for L in loops]

# creases (candidate character lines / feature edges)
ang = np.degrees(m.face_adjacency_angles)
R['crease_edges'] = {f'>{t}deg': int((ang > t).sum()) for t in (10, 20, 30, 45, 60)}

# symmetry about the car's mirror plane (axis = 0)
M = np.ones(3); M[ax] = -1
tree = cKDTree(V)
lo, hi = V[:, ax].min(), V[:, ax].max(); span = hi - lo
straddles = lo < -0.02 * span and hi > 0.02 * span
if straddles:
    off = 0.5 * (hi + lo); R['mirror_plane_offset_mm'] = round(float(off), 3)   # mesh centre vs the plane: shift it out if large
    Q = V * M; Q[:, ax] += 2 * off                                                # mirror about the part's own centre plane
    d, _ = tree.query(Q)
    R['self_symmetry_mm'] = dict(max=round(float(d.max()), 3), mean=round(float(d.mean()), 4), p99=round(float(np.percentile(d, 99)), 3))
else:
    R['self_symmetry_mm'] = None
R['side'] = 'centre (straddles plane)' if straddles else ('+' if lo >= -0.02 * span else '-') + a.mirror_axis + ' side only'
if a.pair:
    p = load(a.pair); d, _ = cKDTree(p.vertices).query(V * M)
    R['pair_mirror_match_mm'] = dict(max=round(float(d.max()), 3), mean=round(float(d.mean()), 4), p99=round(float(np.percentile(d, 99)), 3))

# height-field suitability: best projection direction = area-weighted mean normal (oriented)
N = m.face_normals; A = m.area_faces
n0 = (N * A[:, None]).sum(0); n0 /= np.linalg.norm(n0) + 1e-12
cosv = N @ n0
R['heightfield_dir'] = n0.round(4).tolist()
R['heightfield_ok_fraction'] = round(float(A[cosv > 0.05].sum() / A.sum()), 4)   # area that can be a graph over the plane normal to n0
R['steep_or_overhang_area_fraction'] = round(float(A[cosv <= 0.05].sum() / A.sum()), 4)

# strategy
tol = max(0.5, 0.02 * R['edge_length']['median'] * 10)
if straddles and R['self_symmetry_mm']['p99'] < tol:
    strat = 'SPLIT_AND_MIRROR'
    why = f"centred and symmetric (p99 mirror error {R['self_symmetry_mm']['p99']} mm): build {a.mirror_axis}>=0, tie f_{a.mirror_axis}=0 on the plane, mirror"
elif not straddles:
    strat = 'BUILD_ONE_SIDE'
    why = 'one-sided part; build it whole' + (', then mirror for the other side' if a.pair and R['pair_mirror_match_mm']['p99'] < tol else
                                             ' (give --pair to check whether the opposite part is a true mirror)')
else:
    strat = 'WHOLE'; why = f"straddles the plane but is not symmetric (p99 {R['self_symmetry_mm']['p99']} mm): build all of it"
R['strategy'] = strat; R['why'] = why
if R['heightfield_ok_fraction'] < 0.97:
    R['note_heightfield'] = ('a single height field over the mean-normal plane will not cover this part; split it into patches '
                             '(e.g. top / wrap-around corners / flanges) or use ruled strips for the steep regions')
if R['edge_length']['median'] > 20:
    R['note_coarse'] = 'coarse mesh: fit fair surfaces through the vertices (P-spline), do not chase the facets'

json.dump(R, sys.stdout, indent=1); print()
if a.out: json.dump(R, open(a.out, 'w'), indent=1)
