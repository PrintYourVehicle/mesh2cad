# Closed 3 mm SubD solid from the open cage (like SolidCraft's Form "Thicken" with sharp rims): copy the cage, fit the
# copy to the SDF solid's back side (the exact 3 mm offset), flip it, and join the two skins with a ring of rim quads.
import json, sys, os, numpy as np, trimesh, collections
sys.path.insert(0, '/home/claude/skills/mesh-to-subd-nurbs/scripts')
import fit_subd_cage as F_
C = 0.206359; T_MM = 3.0
c = json.load(open(sys.argv[1])); OUT = sys.argv[2]
P = np.array(c['P']); F = c['F']; nv = len(P)
def key(a, b): return (a, b) if a < b else (b, a)
# cage vertex normals (area weighted), pointing up/out
N = np.zeros_like(P)
for q in F: Q = P[q]; N[q] += np.cross(Q[2] - Q[0], Q[3] - Q[1])
N /= np.linalg.norm(N, axis=1, keepdims=True)
if N[:, 1].mean() < 0: N = -N
# ---- target for the inner skin: back side of the SDF solid
sol = trimesh.load('/home/claude/thick/solid_gt3v4.stl', process=False); sol.merge_vertices()
d = np.load('fit_gt.npz'); outer = trimesh.Trimesh(d['X'], d['Tk'], process=False)
import bpy
from mathutils.bvhtree import BVHTree
bo = BVHTree.FromPolygons(outer.vertices.tolist(), outer.faces.tolist(), all_triangles=True)
dd = np.array([bo.find_nearest(v)[3] for v in sol.vertices.tolist()])
back = trimesh.Trimesh(sol.vertices, sol.faces[(dd[sol.faces] > 2.5).all(1)], process=False)
back.remove_unreferenced_vertices()
parts = back.split(only_watertight=False); back = max(parts, key=lambda m: m.area)
back.export('/tmp/back.obj'); print('back side', len(back.faces), 'tris, area m2 %.3f' % (back.area / 1e6))
# ---- inner cage: same topology, start at the outer cage offset inward, fit to the back side
ci = dict(c); ci['P'] = (P - T_MM * N).tolist()
if 'pin_xyz' in c:
    pz = np.array(c['pin_xyz']); ci['pin_xyz'] = (trimesh.proximity.closest_point(back, pz)[0]).tolist()
ci.pop('crease_tag', None)
if os.environ.get('INNER_SMOOTH'): ci['crease'] = []          # inner skin: no character creases, only the rims
ci_fit, Xi, Tri, st = F_.fit(ci, back, None, C, iters=10, level=4, verbose=False)
print('inner skin fit', json.dumps(st))
Pi = np.array(ci_fit['P'])
if os.environ.get('RIBFIX') and 'grid_rows' in c:
    # the rib's two lines are only a few mm apart: give their inner copies one common offset so they cannot cross
    R, NC = c['grid_rows'], c['grid_cols']; vid = np.arange(R * NC).reshape(R, NC)
    for i in range(R):
        for col in (5, 6, NC - 6, NC - 7):
            v = vid[i, col]
            if np.linalg.norm(Pi[v] - (P[v] - T_MM * N[v])) > 0: Pi[v] = P[v] - T_MM * N[v] + (Pi[v] - (P[v] - T_MM * N[v])) @ N[v] * N[v]
# ---- closed cage: outer faces, reversed inner faces, rim quads along every open loop
ec = collections.Counter(key(q[t], q[(t + 1) % 4]) for q in F for t in range(4))
dirE = {}
for q in F:
    for t in range(4): dirE[(q[t], q[(t + 1) % 4])] = True
bnd = [e for e, n in ec.items() if n == 1]
Pall = np.vstack([P, Pi]); Fall = [list(q) for q in F] + [[v + nv for v in q[::-1]] for q in F]
rim = []
for a, b in bnd:
    if (a, b) not in dirE: a, b = b, a                 # (a,b) is the direction used by the outer face
    rim.append([b, a, a + nv, b + nv])
Fall += rim
cr = [list(e) for e in c['crease']] + ([] if os.environ.get('INNER_SMOOTH') else [[a + nv, b + nv] for a, b in c['crease']])
cr += [list(key(a, b)) for a, b in bnd] + [list(key(a + nv, b + nv)) for a, b in bnd]          # sharp rims (both skins)
corners = list(c.get('corners', [])) + [v + nv for v in c.get('corners', [])]
out = dict(P=Pall.tolist(), F=Fall, crease=cr, corners=corners)
json.dump(out, open(OUT, 'w'))
und = collections.Counter(key(q[t], q[(t + 1) % 4]) for q in Fall for t in range(4))
print('closed cage', len(Pall), 'points', len(Fall), 'quads, open edges', sum(1 for n in und.values() if n == 1), 'non-manifold', sum(1 for n in und.values() if n > 2))
