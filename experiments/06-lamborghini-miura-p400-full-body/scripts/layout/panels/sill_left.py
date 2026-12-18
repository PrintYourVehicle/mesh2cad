# Left sill cover (Miura P400, experiment 06). Not a centre panel: the whole left piece is laid out, no mirror.
# Target: targets/sill_left.obj, made by sill_make_target.py (cleaning damage of the underside flange restored from the raw
# game mesh, end returns and rolled edges peeled). Read out/sill_left_NOTES.md for the measurements behind every line.
#
# Cross-section (bottom -> top): flat underside flange, KNEE (two bends; behind y = 171 the lower part of the wall turns
# into a vertical FOOT), straight slanted wall, top FOLD (rounded ~115 deg corner; from y ~ 171 a small LEDGE + bead forms
# under it, widening towards the intake), flat top return flange (LIP) under the door.
# Along the car: front part = a slowly twisting extrusion; the INTAKE (a real diagonal opening, y 545..627) is the open
# forward face of a step where the rear BULGE (ahead of the rear wheel) stands ~45-60 mm proud of the front wall; the bulge
# has a soft KNUCKLE at y ~ 875 and ends at the diagonal rear edge.
#
# Rows (lines along the car), bottom -> top:   R0 flange edge | R1 knee lower / foot bottom | R2 knee upper / foot top /
#   intake bottom | (wall: 3 segments) | T ledge inner / intake top | S ledge outer | P main fold | Q lip start (rear: lip ridge) | RE lip edge
# Columns (lines across), front -> rear:   K0 front edge | K1 | K2 (y 171: foot and ledge start) | K3 (y 394) |
#   KA intake front edge (front wall end) | KB intake rear edge = bulge leading fold | K5 | K6 knuckle | K7 rear edge
import sys, json; sys.path.insert(0, '/home/claude/v9')
import numpy as np, trimesh
from layout import Panel
p = Panel('sill_left', '/home/claude/v9/targets/sill_left.obj', half=False, sharp_deg=8)

def uvx(xyz):
    """flat-map position of a 3D point: closest point on the mesh, barycentric on the map (finer than nearest-vertex)."""
    xyz = np.atleast_2d(np.asarray(xyz, float))
    cp, _, tid = trimesh.proximity.closest_point(p.m, xyz)
    bc = trimesh.triangles.points_to_barycentric(p.m.triangles[tid], cp)
    return np.einsum('ij,ijk->ik', bc, p.UV[p.F[tid]])

# ---------------------------------------------------------------- nodes: 3D anchors (measured; see NOTES)
cols = ['K0', 'K1', 'K2', 'K3', 'KA', 'KB', 'K5', 'K6', 'K7']
rows = ['R0', 'R1', 'R2', 'T', 'S', 'P', 'Q', 'RE']
A = {}
# K0 front edge (y = -838): fold P is the sharp tip of the end profile; T, S are plain wall lines below the fold here
A['K0'] = dict(R0=(644, -837, 6), R1=(726, -836, 20), R2=(748, -836, 30), T=(825, -838, 130), S=(839, -838, 148),
               P=(846, -838, 158), Q=(842, -838, 161), RE=(784, -838, 166))
A['K1'] = dict(R0=(644, -330, 6), R1=(729, -330, 16), R2=(750, -330, 27.5), T=(820, -330, 135), S=(834, -330, 153),
               P=(841, -330, 163), Q=(837, -330, 166.5), RE=(784, -330, 166))
# K2 (y = 171): the knee is pinched to one bend here (foot starts); the ledge lines start under the fold
A['K2'] = dict(R0=(644, 171, 6), R1=(728, 171, 13), R2=(736, 171, 21), T=(835, 171, 162), S=(838, 172, 164.5),
               P=(838, 171, 168), Q=(833, 171, 171), RE=(784, 171, 172))
A['K3'] = dict(R0=(644, 393, 6), R1=(724, 393, 10), R2=(732, 393, 33), T=(835, 394, 163), S=(837, 394, 166),
               P=(836, 394, 169), Q=(831, 394, 174), RE=(784, 392, 172))
# KA intake front edge: foot end -> opening front edge (bnd) -> across the ledge -> lip
A['KA'] = dict(R0=(642, 495, 5), R1=(725, 515, 8), R2=(732, 545, 44), T=(816, 610, 164), S=(830, 594, 163),
               P=(836, 590, 171), Q=(826, 585, 176), RE=(783, 585, 172))
# KB bulge leading fold: flange -> fold below the opening -> opening rear edge (bnd) -> top corner -> lip
A['KB'] = dict(R0=(640, 565, 4), R1=(741, 535, 5), R2=(778, 561, 30), T=(857, 623, 160), S=(860, 634, 166),
               P=(853, 635, 171), Q=(824, 638, 176), RE=(781, 645, 172))
A['K5'] = dict(R0=(639, 700, 2), R1=(731, 700, 13), R2=(795, 700, 52), T=(857, 700, 146), S=(860, 700, 164),
               P=(857, 700, 169), Q=(822, 720, 178), RE=(779, 720, 172))
A['K6'] = dict(R0=(635, 880, 0), R1=(726, 881, 21), R2=(783, 873, 58), T=(839, 866, 144), S=(846, 866, 168),
               P=(845, 866, 174), Q=(813, 876, 179), RE=(772, 880, 172))
A['K7'] = dict(R0=(639, 947, 5), R1=(696, 942, 24), R2=(776, 930, 81), T=(824, 920, 157), S=(830, 918, 173),
               P=(828, 918, 179), Q=(812, 918, 177), RE=(784, 918, 172))
bnd_nodes = {('K0', r) for r in rows} | {('K7', r) for r in rows} | {(c, 'R0') for c in cols} | {(c, 'RE') for c in cols}
hole_nodes = {('KA', 'R2'), ('KA', 'T'), ('KB', 'R2'), ('KB', 'T')}
corner = {('K0', 'R0'), ('K0', 'RE'), ('K0', 'P'), ('K7', 'R0'), ('K7', 'RE'), ('K7', 'P'), ('KA', 'T')}   # + the sharp top-front corner of the intake
for c in cols:
    for r in rows:
        uv = uvx(A[c][r])[0]
        snap = 'bnd' if (c, r) in bnd_nodes else (('loop', 1) if (c, r) in hole_nodes else None)
        p.node(f'{c}_{r}', uv=uv, snap=snap, corner=(c, r) in corner)

# ---------------------------------------------------------------- row edges, following the measured feature chains
CH = {'R1': [19, 22, 61, 16], 'R2': [18, 20, 52], 'T': [8, 40, 14], 'S': [9, 38, 37, 50, 13], 'P': [6, 7, 11, 43, 46, 4],
      'Q': [5, 45, 12]}
def via(r, ca, cb):
    """chain vertices of row r strictly between the two column nodes (by y), as map points"""
    if r not in CH: return []
    ya, yb = A[ca][r][1], A[cb][r][1]
    pts = np.vstack([p.V[p.chains[i]] for i in CH[r]])
    pts = pts[(pts[:, 1] > min(ya, yb) + 12) & (pts[:, 1] < max(ya, yb) - 12)]
    pts = pts[np.argsort(pts[:, 1] * np.sign(yb - ya))]
    return [q for q in uvx(pts)] if len(pts) else []
# creases: (tag, sharpness) per row and span; None = smooth line
def crease_of(r, ca, cb):
    i = cols.index(ca)
    if r == 'R1':                                           # knee lower bend -> foot bottom -> step bottom -> (rear: soft)
        return ('knee_lo', 3.0) if i <= 4 else None
    if r == 'R2':                                           # foot top (concave) from K2 to the intake
        return ('foot_top', {0: 2.0, 1: 2.0, 2: 5.0, 3: 10.0}[i]) if i <= 3 else None
    if r == 'T':                                            # ledge inner (concave) from K2 to the intake front-top corner
        return ('ledge_in', 3.0) if 2 <= i <= 3 else None
    if r == 'S':                                            # ledge outer (convex) from K2 to the bulge
        return ('ledge_out', 3.0) if 2 <= i <= 4 else None
    if r == 'P': return ('fold', 3.0)                       # main fold, full length
    if r == 'Q': return ('lip_start', 3.0 if i <= 4 else 2.0)
    return None
NSEG = {'R0': 1, 'R1': 1, 'R2': 3, 'T': 1, 'S': 1, 'P': 1, 'Q': 1}  # segments of the column edge from this row up to the next
hole_rows = ('R2',)                                         # the opening: between KA and KB, from R2 up to T
for r in rows:
    for ca, cb in zip(cols[:-1], cols[1:]):
        a, b = f'{ca}_{r}', f'{cb}_{r}'
        if r in ('R0', 'RE'): p.edge(a, b, 2 if ca == 'KA' else 1, path='bnd', loop=0); continue
        if (ca, cb) == ('KA', 'KB') and r in ('R2', 'T'): p.edge(a, b, 2, path='bnd', loop=1); continue
        cr = crease_of(r, ca, cb)
        p.edge(a, b, 2 if ca == 'KA' else 1, path='line', via=via(r, ca, cb), crease=cr[0] if cr else None, sharp=cr[1] if cr else 10)
# column edges
for c in cols:
    for ra, rb in zip(rows[:-1], rows[1:]):
        a, b = f'{c}_{ra}', f'{c}_{rb}'; n = NSEG[ra]
        if c in ('K0', 'K7'): p.edge(a, b, n, path='bnd', loop=0); continue
        if c in ('KA', 'KB') and ra == 'R2': p.edge(a, b, n, path='bnd', loop=1); continue
        cr = ('bulge_lead', 3.0) if (c == 'KB' and ra in ('R1', 'T')) else ('foot_end', 3.0) if (c == 'KA' and ra == 'R1') else \
             ('knuckle', 3.0) if (c == 'K6' and ra in ('R0', 'R1', 'R2')) else None
        p.edge(a, b, n, path='line', crease=cr[0] if cr else None, sharp=cr[1] if cr else 10)
# patches (opening between KA and KB, rows R2..T, left out)
for j in range(len(cols) - 1):
    for i in range(len(rows) - 1):
        if cols[j] == 'KA' and rows[i] == 'R2': continue
        p.patch(f'{cols[j]}_{rows[i]}', f'{cols[j+1]}_{rows[i]}', f'{cols[j+1]}_{rows[i+1]}', f'{cols[j]}_{rows[i+1]}')
p.build()
c = p.write('/home/claude/v9/out/sill_left_cage0.json', '/home/claude/v9/out/sill_left_lines.json', mirror=False, name='Miura P400 sill cover left')
print('cage', len(c['P']), 'points', len(c['F']), 'quads', len(c['crease']), 'crease edges', 'corners', len(c['corners']))
if '--plot' in sys.argv: p.plot('/home/claude/v9/out/sill_left_layout.png', dpi=50)
