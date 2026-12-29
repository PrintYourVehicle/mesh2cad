#!/usr/bin/env python3
"""Thicken an open SubD cage into a CLOSED cage (a SubD solid): copy the cage, move the copy inward, flip it, and join the
two skins with one ring of rim quads; rim edges get full sharpness on both skins (like SolidCraft's Form > Thicken with
Sharp rims). With --back, the copy is FITTED to a target "back side" mesh (e.g. the back of an SDF-thickened solid),
which gives a true constant wall instead of a cage-normal offset that subdivision rounds away.

usage: cage_thicken.py cage.json out.json [--thickness 3] [--back back_side.obj] [--mirror-x C] [--inner-creases]
Then: cage_to_nurbs_step.py out.json solid.step --solid   (closed shell -> solid)
"""
import argparse, collections, json, os, sys, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit_subd_cage as F_
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('cage'); ap.add_argument('out'); ap.add_argument('--thickness', type=float, default=3.0)
ap.add_argument('--back'); ap.add_argument('--mirror-x', type=float); ap.add_argument('--no-inner-creases', action='store_true')
ap.add_argument('--free-rims', action='store_true', help='do not pin the inner edge points (old behaviour)')
ap.add_argument('--inner-semi-sharp', action='store_true', help='copy semi-sharp creases to the inner skin as they are')
a = ap.parse_args()
c = json.load(open(a.cage)); P = np.array(c['P'], float); F = c['F']; nv = len(P)
if any(len(q) != 4 for q in F): raise SystemExit('cage must be all quads')
key = lambda x, y: (x, y) if x < y else (y, x)
N = np.zeros_like(P)
for q in F: Q = P[q]; N[q] += np.cross(Q[2] - Q[0], Q[3] - Q[1])
N /= np.linalg.norm(N, axis=1, keepdims=True)          # follows the face winding: the copy goes to the -N side
inner = P - a.thickness * N
if a.back:
    back = trimesh.load(a.back, process=False, force='mesh')
    ci = dict(c); ci['P'] = inner.tolist(); ci.pop('crease_tag', None)
    if not a.inner_semi_sharp and 'crease_s' in ci: ci['crease_s'] = [10.0] * len(ci['crease_s'])
    if a.no_inner_creases: ci['crease'] = []
    pins, pxyz = [], []
    if 'pin_xyz' in c and c.get('pins'):
        pins = list(c['pins']); pxyz = trimesh.proximity.closest_point(back, np.array(c['pin_xyz']))[0].tolist()
    if not a.free_rims:
        # Pin every inner EDGE point exactly one wall thickness behind its outer partner, along the outer surface normal:
        # the rim then is a straight wall at right angles to the surface (as in the SDF solid). Fitted freely, the inner edge
        # points land a little off and the rim twists into small loops at tight corners (tail panel: 8 self-intersections).
        csh = F_._cs(c)
        T_, Qk_, Ck_, _ = F_.limit_operator(nv, F, c.get('crease', []), c.get('corners', []), 4, csh)
        X_ = T_ @ P; Tm = trimesh.Trimesh(X_, np.vstack([Qk_[:, [0, 1, 2]], Qk_[:, [0, 2, 3]]]), process=False)
        Lv = X_[:nv]                                   # limit position of each cage vertex (the fitter pins limit positions)
        nrm = Tm.vertex_normals[:nv]
        if np.mean(np.einsum('ij,ij->i', nrm, N)) < 0: nrm = -nrm
        ecb = collections.Counter(key(q[t], q[(t + 1) % 4]) for q in F for t in range(4))
        bv = sorted(set(v for e, n in ecb.items() if n == 1 for v in e))
        for v in bv:
            tgt = Lv[v] - a.thickness * nrm[v]
            if v in pins: pxyz[pins.index(v)] = tgt.tolist()
            else: pins.append(v); pxyz.append(tgt.tolist())
        ci['P'] = np.array(ci['P']); ci['P'][bv] = P[bv] - a.thickness * nrm[bv]; ci['P'] = ci['P'].tolist()
    ci['pins'], ci['pin_xyz'] = pins, pxyz
    ci, _, _, st = F_.fit(ci, back, None, a.mirror_x, iters=int(os.environ.get('TITERS', '10')), level=4, verbose=False, hold=float(os.environ.get('THOLD', '3')))
    print('inner skin fitted to back side:', json.dumps(st)); inner = np.array(ci['P'])
ec = collections.Counter(key(q[t], q[(t + 1) % 4]) for q in F for t in range(4))
used = set((q[t], q[(t + 1) % 4]) for q in F for t in range(4))
bnd = [e for e, n in ec.items() if n == 1]
Fall = [list(q) for q in F] + [[v + nv for v in q[::-1]] for q in F]
for x, y in bnd:
    if (x, y) not in used: x, y = y, x
    Fall.append([y, x, x + nv, y + nv])
cr = [list(e) for e in c.get('crease', [])]
if not a.no_inner_creases: cr += [[x + nv, y + nv] for x, y in c.get('crease', [])]
cs0 = list(c.get('crease_s', [10.0] * len(c.get('crease', []))))
# The inner skin gets FULLY sharp copies of the creases: behind a convex edge rounded tighter than the wall, the true inner
# surface has a sharp corner; a semi-sharp copy rounds it and pushes the inner skin through the outer one (tail panel fold).
cs = cs0 + ([] if a.no_inner_creases else ([10.0] * len(cs0) if not a.inner_semi_sharp else cs0))
cr += [list(e) for e in bnd] + [[x + nv, y + nv] for x, y in bnd]
cs += [10.0] * (2 * len(bnd))                                     # rims: fully sharp
out = dict(P=np.vstack([P, inner]).tolist(), F=Fall, crease=cr, crease_s=cs, name=c.get('name', 'SubD cage') + ' 3mm solid', corners=list(c.get('corners', [])) + [v + nv for v in c.get('corners', [])])
json.dump(out, open(a.out, 'w'))
und = collections.Counter(key(q[t], q[(t + 1) % 4]) for q in Fall for t in range(4))
print(f'closed cage: {len(out["P"])} points, {len(Fall)} quads, open edges {sum(1 for n in und.values() if n == 1)}, non-manifold {sum(1 for n in und.values() if n > 2)}')
