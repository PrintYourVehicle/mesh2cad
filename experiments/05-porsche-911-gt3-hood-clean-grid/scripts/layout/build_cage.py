# Experiment 05: plain-grid SubD cage for the GT3 hood, laid out from the design lines.
#  - every line runs edge to edge (no poles anywhere); the vent is a set of removed grid cells
#  - walls and the rib are doubled lines (one line at the top edge, one at the bottom edge)
#  - the rib (rear) and the inner scoop wall (front) are the SAME line pair: the step flips direction along the hood
#  - each crease is tied to the curve that really is that edge (top vs bottom checked by height)
# Output: cage5_0.json (points, quads, grid ids, creases with tags, pins), layout5.png (top view)
import json, numpy as np, trimesh
from shapely.geometry import LineString, Point
C = 0.206359
cv = json.load(open('hood_curves.json'))
mesh = trimesh.load('target_quads_nobadge.obj', process=False, force='mesh')
O = np.load('outline.npy')
def raw(i): return np.array(cv[i]['raw'], float)
def xz(a): a = np.asarray(a); return a[..., [0, 2]]

# ---------- the left-half outline, split into rear edge / side edge / front edge
n = len(O)
iRC = int(np.argmin(np.where(O[:, 0] < -600, O[:, 2], 1e9)))                # rear-outer corner (-703, 708)
iFC = int(np.argmin(np.linalg.norm(xz(O) - [-372, 2103], axis=1)))          # front-outer (rounded) corner
iR0 = int(np.argmin(np.where(O[:, 2] < 1100, np.abs(O[:, 0] - C), 1e9)))     # rear centre
iF0 = int(np.argmin(np.where(O[:, 2] > 2100, np.abs(O[:, 0] - C), 1e9)))     # front centre
def arc(i, j):                         # outline indices i..j going the short way
    f = [(i + k) % n for k in range((j - i) % n + 1)]; b = [(i - k) % n for k in range((i - j) % n + 1)]
    return f if len(f) <= len(b) else b
REAR = O[arc(iRC, iR0)]; SIDE = O[arc(iRC, iFC)]; FRONT = O[arc(iFC, iF0)]
for nm, A in (('rear', REAR), ('side', SIDE), ('front', FRONT)): print(nm, xz(A[[0, -1]]).round(0).tolist())
L_rear, L_side, L_front = LineString(xz(REAR)), LineString(xz(SIDE)), LineString(xz(FRONT))

def poly(pts): return LineString(np.asarray(pts, float))
def dedup(p):
    p = np.asarray(p, float); keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 0.5]; return p[keep]
def extend(pts, length=400):
    p = dedup(pts); a = p[0] + (p[0] - p[1]) / np.linalg.norm(p[0] - p[1]) * length
    b = p[-1] + (p[-1] - p[-2]) / np.linalg.norm(p[-1] - p[-2]) * length
    return np.vstack([a, p, b])
def hit(line, edge):                    # first crossing of an (extended) column polyline with an outline edge
    g = line.intersection(edge)
    if g.is_empty: raise RuntimeError('no hit')
    pts = [g] if g.geom_type == 'Point' else list(g.geoms)
    return min(pts, key=lambda q: line.project(q))
def clip_between(pts, a, b):           # part of the polyline between points a and b (by projection)
    L = poly(pts); s0, s1 = L.project(Point(a)), L.project(Point(b))
    ss = np.linspace(s0, s1, 200); return np.array([L.interpolate(s).coords[0] for s in ss])
def at_frac(pts, t):
    L = poly(pts); return np.array(L.interpolate(t * L.length).coords[0])
def sortz(a): return a[np.argsort(a[:, 2])]

# ---------- feature curves, top view, left half
lip = raw(3)                                                  # wall-top U: inner leg (x~-105) -> front leg -> outer leg
k_in = np.argmin(np.linalg.norm(xz(lip) - [-109, 2100], axis=1)); k_out = np.argmin(np.linalg.norm(xz(lip) - [-360, 2063], axis=1))
lip_in, lip_front, lip_out = lip[:k_in + 1], lip[k_in:k_out + 1], lip[k_out:]
vent = raw(2)                                                  # vent opening loop
rib_peak = sortz(np.vstack([raw(5), raw(7)]))                  # higher (outer) edge of the rear step
rib_foot = sortz(np.vstack([raw(10), raw(7) + [2.5, 0, 0]]))   # lower (inner) edge
iw_bot = sortz(np.vstack([raw(15), raw(21)]))                  # inner wall bottom (17 is a fillet line 2 mm above it)
ow_bot = sortz(raw(13))                                        # outer wall bottom
fender = sortz(raw(19))                                        # soft fender crown line
scoop_rear = raw(23)                                           # where the scoop floor leaves the top surface (both walls start here)
print('lip legs', xz(lip_in[[0, -1]]).round(0).tolist(), xz(lip_out[[0, -1]]).round(0).tolist())

def vpt(x, z): return xz(vent)[np.argmin(np.linalg.norm(xz(vent) - [x, z], axis=1))]
def lpt(x, z): return xz(lip)[np.argmin(np.linalg.norm(xz(lip) - [x, z], axis=1))]
# ---------- anchor points (top view) at the feature columns
P = {}
# R4: scoop rear line; both walls have zero height here
P['R4', 'c2'] = np.array([-121.0, 1832]); P['R4', 'c3'] = np.array([-126.0, 1831])
P['R4', 'B'] = np.array([-454.0, 1750]); P['R4', 'A'] = np.array([-462.0, 1748])
# R6: vent rear edge
P['R6', 'c3'] = vpt(-115, 2030); P['R6', 'c2'] = lpt(-107, 2024); P['R6', 'B'] = vpt(-366, 2001); P['R6', 'A'] = lpt(-388, 1995)
# R7: vent sides, middle
P['R7', 'c3'] = vpt(-111, 2058); P['R7', 'c2'] = lpt(-105, 2052); P['R7', 'B'] = vpt(-367, 2027); P['R7', 'A'] = lpt(-379, 2020)
# R8: vent front edge; its ends are the vent's front corners (R7 is re-placed below, from these corners)
P['R8', 'c3'] = vpt(-116, 2095); P['R8', 'c2'] = lpt(-104, 2085); P['R8', 'B'] = vpt(-356, 2058); P['R8', 'A'] = lpt(-371, 2045)
# R9: lip top, front leg; its ends are the lip's front corners
P['R9', 'c2'] = lpt(-109, 2100); P['R9', 'c3'] = lpt(-123, 2106); P['R9', 'B'] = lpt(-343, 2072); P['R9', 'A'] = lpt(-360, 2063)

# corner cells of the lip: the lip front edge is only 6-8 mm ahead of the opening, so the points next to each lip corner
# must sit about as close to the corner as the vent corner does, or the corner cell becomes a sliver (exp 04: 21 deg)
def lip_from(K, d, toward):            # point on the lip curve, arc length d from point K, on the side of 'toward'
    L = poly(xz(lip)); s0 = L.project(Point(K)); s1 = L.project(Point(toward))
    return np.array(L.interpolate(s0 + np.sign(s1 - s0) * d).coords[0])
# A boundary B-spline rounds a corner by about 0.24 x the leg length; the vent's front corners have radii of about 12 mm
# (inner) and 25 mm (outer), so the next boundary points must sit about 1.7 x r from the corner (20 / 42 mm). With the
# even spacing of the first try the fitter pushed the corner points 10-17 mm outward, into the lip.
H_IN, H_OUT = float(__import__('os').environ.get('H_IN', '20')), float(__import__('os').environ.get('H_OUT', '42'))
def vent_from(V, d, toward):
    L = poly(np.vstack([xz(vent), xz(vent)[:1]])); s0 = L.project(Point(V)); s1 = L.project(Point(toward))
    s = (s0 + np.sign(s1 - s0) * d) % L.length; return np.array(L.interpolate(s).coords[0])
P['R7', 'c3'] = vent_from(P['R8', 'c3'], H_IN, P['R6', 'c3']); P['R7', 'B'] = vent_from(P['R8', 'B'], H_OUT, P['R6', 'B'])
# The row and the column through each vent front corner run STRAIGHT ON past the corner until they meet the lip, so the
# four lines cross as a proper '#' around the corner (exp 04 had a pole there; a fixed spacing gave a skewed diamond).
def ray_to_lip(V, d):
    d = np.asarray(d, float) / np.linalg.norm(d); g = LineString([V + d * 0.5, V + d * 60]).intersection(poly(xz(lip)))
    pts = [g] if g.geom_type == 'Point' else list(g.geoms); return np.array(min(pts, key=lambda q: Point(V).distance(q)).coords[0])
fe = xz(vent)                                                    # vent front edge directions next to the corners
d_front_out = P['R8', 'B'] - fe[np.argmin(np.linalg.norm(fe - [-326, 2071], axis=1))]
d_front_in = P['R8', 'c3'] - fe[np.argmin(np.linalg.norm(fe - [-181, 2094], axis=1))]
P['R8', 'A'] = ray_to_lip(P['R8', 'B'], d_front_out); P['R9', 'B'] = ray_to_lip(P['R8', 'B'], P['R8', 'B'] - P['R7', 'B'])
P['R8', 'c2'] = ray_to_lip(P['R8', 'c3'], d_front_in); P['R9', 'c3'] = ray_to_lip(P['R8', 'c3'], P['R8', 'c3'] - P['R7', 'c3'])
P['R7', 'c2'] = ray_to_lip(P['R7', 'c3'], [1, 0.0]); P['R7', 'A'] = ray_to_lip(P['R7', 'B'], [-1, -0.25])
for k in (('R7', 'c3'), ('R7', 'B'), ('R7', 'c2'), ('R7', 'A'), ('R8', 'A'), ('R9', 'B'), ('R8', 'c2'), ('R9', 'c3'), ('R9', 'A'), ('R9', 'c2'), ('R8', 'B'), ('R8', 'c3')): print(k, P[k].round(1))
# ---------- column polylines (top view), rear edge -> front edge
def col_from(pts_mid):                  # extend a polyline to the rear and front outline edges
    e = poly(extend(pts_mid, 600)); r = hit(e, L_rear) if e.intersects(L_rear) else hit(e, L_side)
    f = hit(e, L_front) if e.intersects(L_front) else hit(e, L_side)
    s0, s1 = e.project(r), e.project(f)
    return np.array([e.interpolate(s).coords[0] for s in np.linspace(s0, s1, 400)])
cols = {}
# c2: rib foot -> (flat zone) -> inner wall top / lip inner leg -> lip front-inner corner -> straight on to the front edge
c2_mid = np.vstack([xz(rib_foot), P['R4', 'c2'], xz(sortz(lip_in)), P['R9', 'c2'], P['R9', 'c2'] + [0, 40]])
cols['c2'] = col_from(c2_mid)
# c3: rib peak -> (flat zone) -> inner wall bottom -> vent inner side -> vent front-inner corner -> lip front leg -> front edge
c3_mid = np.vstack([xz(rib_peak), P['R4', 'c3'], xz(iw_bot[iw_bot[:, 2] < 2030]), P['R6', 'c3'], P['R7', 'c3'], P['R8', 'c3'], P['R9', 'c3'], P['R9', 'c3'] + [-5, 40]])
cols['c3'] = col_from(c3_mid)
# B: outer wall bottom -> vent outer side -> vent front-outer corner -> lip front leg -> front edge; rear: a straight line
B_rear = np.array([-548.0, 860.0])
B_mid = np.vstack([B_rear, P['R4', 'B'], xz(ow_bot[ow_bot[:, 2] < 2000]), P['R6', 'B'], P['R7', 'B'], P['R8', 'B'], P['R9', 'B'], P['R9', 'B'] + [8, 40]])
cols['B'] = col_from(B_mid)
# A: fender line -> outer wall top / lip outer leg -> lip front-outer corner -> front edge
A_mid = np.vstack([xz(fender), P['R4', 'A'], xz(sortz(lip_out)), P['R9', 'A'], P['R9', 'A'] + [10, 40]])
cols['A'] = col_from(A_mid)
for k, v in cols.items(): print('col', k, v[0].round(0), '->', v[-1].round(0))

# ---------- rows: anchor rows R0 (rear edge), R4, R6, R7, R8, R9, R10 (front edge); R1-R3 and R5 by fraction along the columns
ROWS = ['R0', 'R1', 'R2', 'R3'] + (['R3b'] if __import__('os').environ.get('FLIPROW') else []) + ['R4', 'R5', 'R6', 'R7', 'R8', 'R9', 'R10']   # R3b (optional): support row in the flip zone
for k in ('c2', 'c3', 'B', 'A'): P['R0', k] = cols[k][0]; P['R10', k] = cols[k][-1]
def along(k, a, b, t): return at_frac(clip_between(cols[k], P[a, k], P[b, k]), t)
# R3 = where the rib step dies (curve 7 ends at z 1659 on c3); same arc-length fraction on the other columns
t3 = poly(clip_between(cols['c3'], P['R0', 'c3'], [-131, 1659])).length / poly(clip_between(cols['c3'], P['R0', 'c3'], P['R4', 'c3'])).length
for k in ('c2', 'c3', 'B', 'A'):
    for r, t in (('R1', t3 / 3), ('R2', 2 * t3 / 3), ('R3', t3)): P[r, k] = along(k, 'R0', 'R4', t)
    P['R5', k] = along(k, 'R4', 'R6', 0.5)
    if 'R3b' in ROWS: P['R3b', k] = along(k, 'R3', 'R4', 0.5)
# In the flip zone the step has no height, so the two step lines need not stay 3-5 mm apart (a narrow strip in a smooth
# area makes a false ridge). On the support row they spread apart to a normal cell width, symmetric about the step line.
if 'R3b' in ROWS:
    FLIPW = float(__import__('os').environ.get('FLIPW', '24'))
    m_ = (P['R3b', 'c2'] + P['R3b', 'c3']) / 2; dlr = P['R3b', 'c2'] - P['R3b', 'c3']; dlr /= np.linalg.norm(dlr)
    P['R3b', 'c2'] = m_ + dlr * FLIPW / 2; P['R3b', 'c3'] = m_ - dlr * FLIPW / 2
print('t3', round(t3, 3))
# floor columns f1, f2 at 1/3 and 2/3 between c3 and B, along the row (on the real edge curve where there is one)
for r in ROWS:
    a, b = P[r, 'c3'], P[r, 'B']
    if r in ('R6', 'R8'):
        V2 = xz(vent); ia, ib = np.argmin(np.linalg.norm(V2 - a, axis=1)), np.argmin(np.linalg.norm(V2 - b, axis=1))
        legs = [V2[min(ia, ib):max(ia, ib) + 1], np.vstack([V2[max(ia, ib):], V2[:min(ia, ib) + 1]])]
        want = 2010 if r == 'R6' else 2080                            # rear leg / front leg of the vent loop
        seg = min(legs, key=lambda L: abs(L[:, 1].mean() - want))
        if np.linalg.norm(seg[0] - a) > np.linalg.norm(seg[-1] - a): seg = seg[::-1]
    elif r == 'R9': seg = clip_between(xz(lip_front), a, b)
    elif r == 'R4': seg = clip_between(xz(scoop_rear), a, b)
    elif r == 'R10': seg = clip_between(xz(FRONT), a, b)
    elif r == 'R0': seg = clip_between(xz(REAR), a, b)
    else: seg = np.array([a, b])
    P[r, 'f1'] = at_frac(seg, 1 / 3); P[r, 'f2'] = at_frac(seg, 2 / 3)
    if r in ('R8', 'R9'):
        Ls = poly(seg); P[r, 'f1'] = np.array(Ls.interpolate(H_IN).coords[0]); P[r, 'f2'] = np.array(Ls.interpolate(Ls.length - H_OUT).coords[0])
    if r == 'R7': P[r, 'f1'] = P[r, 'f2'] = None                     # inside the vent opening: no vertex
# side edge S: closest outline point to A (rows meet the side edge square); rear/front corners at R0/R10
for r in ROWS:
    if r == 'R0': P[r, 'S'] = xz(O[iRC]); continue
    if r == 'R10': P[r, 'S'] = xz(O[iFC]); continue
    q = Point(P[r, 'A']); P[r, 'S'] = np.array(L_side.interpolate(L_side.project(q)).coords[0])
# centre columns: c0 on the mirror plane, c1 between; rows arrive square to the centre line
for r in ROWS:
    zc = P[r, 'c2'][1]
    if r == 'R0': z0 = xz(O[iR0])[1]
    elif r == 'R10': z0 = xz(O[iF0])[1]
    elif r in ('R6', 'R7', 'R8', 'R9'): z0 = zc + {'R6': 4, 'R7': 3, 'R8': 12, 'R9': 6}[r]
    else: z0 = zc + 6
    P[r, 'c0'] = np.array([C, z0]); P[r, 'c1'] = np.array([(P[r, 'c2'][0] + C) / 2 - 4, 0.45 * zc + 0.55 * z0])
    if r == 'R0': P[r, 'c1'] = np.array(L_rear.interpolate(L_rear.project(Point(P[r, 'c1']))).coords[0])
    if r == 'R10': P[r, 'c1'] = np.array(L_front.interpolate(L_front.project(Point(P[r, 'c1']))).coords[0])

COLS = ['c0', 'c1', 'c2', 'c3', 'f1', 'f2', 'B', 'A', 'S']
G = np.full((len(ROWS), len(COLS), 2), np.nan)
for i, r in enumerate(ROWS):
    for j, k in enumerate(COLS):
        if P[r, k] is not None: G[i, j] = P[r, k]
np.save('grid5_xz.npy', G)

# ---------- 3D: feature points from their curves (they are 3D), boundary points from the outline, the rest by a ray down
def on3(curve3, p2): return curve3[np.argmin(np.linalg.norm(xz(curve3) - p2, axis=1))]
def dense3(c, step=1.0):
    out = [c[:1]]
    for a, b in zip(c[:-1], c[1:]): k = max(1, int(np.linalg.norm(b - a) / step)); out.append(np.linspace(a, b, k + 1)[1:])
    return np.vstack(out)
LIP3, VENT3, RP3, RF3, IWB3, OWB3, O3 = [dense3(c) for c in (lip, np.vstack([vent, vent[:1]]), rib_peak, rib_foot, iw_bot, ow_bot, np.vstack([O, O[:1]]))]
def lift(p2):
    loc, ri, _ = mesh.ray.intersects_location([[p2[0], 3000, p2[1]]], [[0, -1, 0]], multiple_hits=True)
    if len(loc) == 0: raise RuntimeError(f'no hit at {p2}')
    return loc[np.argmax(loc[:, 1])]
def point3(i, j):
    r, k = ROWS[i], COLS[j]; p2 = G[i, j]
    if k == 'S' or r in ('R0', 'R10'): return on3(O3, p2)
    if (r in ('R6', 'R8') and k in ('c3', 'f1', 'f2', 'B')) or (r == 'R7' and k in ('c3', 'B')): return on3(VENT3, p2)
    if (k in ('c2', 'A') and r in ('R5', 'R6', 'R7', 'R8', 'R9')) or (r == 'R9' and k in ('c3', 'f1', 'f2', 'B')): return on3(LIP3, p2)
    if k == 'c3' and r in ('R1', 'R2', 'R3'): return on3(RP3, p2)
    if k == 'c2' and r in ('R1', 'R2', 'R3'): return on3(RF3, p2)
    if k == 'c3' and r == 'R5': return on3(IWB3, p2)
    if k == 'B' and r == 'R5': return on3(OWB3, p2)
    return lift(p2)
R_, C_ = G.shape[:2]
vidL = -np.ones((R_, C_), int); pts = []
for i in range(R_):
    for j in range(C_):
        if np.isnan(G[i, j, 0]): continue
        vidL[i, j] = len(pts); pts.append(point3(i, j))
nL = len(pts)
# mirror: column c0 is shared
vidR = vidL.copy()
for i in range(R_):
    for j in range(1, C_):
        if vidL[i, j] < 0: continue
        q = np.array(pts[vidL[i, j]]); q[0] = 2 * C - q[0]; vidR[i, j] = len(pts); pts.append(q)
Pt = np.array(pts)
HOLE = {(i, j) for i in (ROWS.index('R6'), ROWS.index('R7')) for j in (COLS.index('c3'), COLS.index('f1'), COLS.index('f2'))}
F = []
for vid, flip in ((vidL, False), (vidR, True)):
    for i in range(R_ - 1):
        for j in range(C_ - 1):
            if (i, j) in HOLE: continue
            q = [vid[i, j], vid[i, j + 1], vid[i + 1, j + 1], vid[i + 1, j]]
            assert min(q) >= 0, (i, j)
            F.append(q[::-1] if flip else q)
def fn(q): Q = Pt[q]; return np.cross(Q[2] - Q[0], Q[3] - Q[1])
if np.mean([fn(q)[1] for q in F]) < 0: F = [q[::-1] for q in F]
# ---------- creases, each tagged with the curve that really is that edge
cr, tags = [], []
def ce(vid, r0, k0, r1, k1, t):
    a, b = vid[ROWS.index(r0), COLS.index(k0)], vid[ROWS.index(r1), COLS.index(k1)]; cr.append([int(a), int(b)]); tags.append(t)
for vid in (vidL, vidR):
    for a, b in zip(ROWS[0:3], ROWS[1:4]):
        ce(vid, a, 'c3', b, 'c3', 'rib_peak'); ce(vid, a, 'c2', b, 'c2', 'rib_foot')
    i4 = ROWS.index('R4')
    for a, b in zip(ROWS[i4:i4 + 5], ROWS[i4 + 1:i4 + 6]):
        ce(vid, a, 'c2', b, 'c2', 'lip'); ce(vid, a, 'A', b, 'A', 'lip')
    for a, b in zip(ROWS[i4:i4 + 2], ROWS[i4 + 1:i4 + 3]):
        ce(vid, a, 'c3', b, 'c3', 'iw_bot'); ce(vid, a, 'B', b, 'B', 'ow_bot')
    for k0, k1 in zip(COLS[2:7], COLS[3:8]): ce(vid, 'R9', k0, 'R9', k1, 'lip')
# crease sharpness (Blender/SolidCraft: sharpness = crease_value^2 * 10; 10 = fully sharp). The rib runs out toward the
# flip zone, so its last segment is semi-sharp: sharp for RIB_S subdivision levels, then smooth (a fade, not a dead stop).
RIB_S = float(__import__('os').environ.get('RIB_S', '2'))
csh = []
for (a, b), t in zip(cr, tags):
    r3 = {int(vidL[ROWS.index('R3'), COLS.index(k)]) for k in ('c2', 'c3')} | {int(vidR[ROWS.index('R3'), COLS.index(k)]) for k in ('c2', 'c3')}
    csh.append(RIB_S if (t.startswith('rib') and (a in r3 or b in r3)) else 10.0)
pins = [int(vidL[0, C_ - 1]), int(vidR[0, C_ - 1])]
c = dict(P=Pt.tolist(), F=[list(map(int, q)) for q in F], crease=cr, crease_tag=tags, crease_s=csh, corners=pins, pins=pins, pin_xyz=Pt[pins].tolist(),
         rows=ROWS, cols=COLS, vidL=vidL.tolist(), vidR=vidR.tolist())
json.dump(c, open('cage5_0.json', 'w'))
print('cage', len(Pt), 'points', len(F), 'quads', len(cr), 'creases')
