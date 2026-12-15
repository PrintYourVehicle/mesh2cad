#!/usr/bin/env python3
"""Thicken an open SubD cage into a CLOSED cage (a SubD solid): copy the cage, move the copy inward, flip it, and join the
two skins with one ring of rim quads; rim edges get full sharpness on both skins (like SolidCraft's Form > Thicken with
Sharp rims). With --back, the copy is FITTED to a target "back side" mesh (e.g. the back of an SDF-thickened solid),
which gives a true constant wall instead of a cage-normal offset that subdivision rounds away.

usage: cage_thicken.py cage.json out.json [--thickness 3] [--back back_side.obj] [--mirror-x C] [--inner-creases]
Then: cage_to_nurbs_step.py out.json solid.step --solid   (closed shell -> solid)
"""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'fit'))
import argparse, collections, json, os, sys, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit_subd_cage as F_
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('cage'); ap.add_argument('out'); ap.add_argument('--thickness', type=float, default=3.0)
ap.add_argument('--back'); ap.add_argument('--mirror-x', type=float); ap.add_argument('--no-inner-creases', action='store_true')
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
    if a.no_inner_creases: ci['crease'] = []
    if 'pin_xyz' in c: ci['pin_xyz'] = trimesh.proximity.closest_point(back, np.array(c['pin_xyz']))[0].tolist()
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
cs = cs0 + ([] if a.no_inner_creases else cs0)
cr += [list(e) for e in bnd] + [[x + nv, y + nv] for x, y in bnd]
cs += [10.0] * (2 * len(bnd))                                     # rims: fully sharp
out = dict(P=np.vstack([P, inner]).tolist(), F=Fall, crease=cr, crease_s=cs, name=c.get('name', 'SubD cage') + ' 3mm solid', corners=list(c.get('corners', [])) + [v + nv for v in c.get('corners', [])])
json.dump(out, open(a.out, 'w'))
und = collections.Counter(key(q[t], q[(t + 1) % 4]) for q in Fall for t in range(4))
print(f'closed cage: {len(out["P"])} points, {len(Fall)} quads, open edges {sum(1 for n in und.values() if n == 1)}, non-manifold {sum(1 for n in und.values() if n > 2)}')
