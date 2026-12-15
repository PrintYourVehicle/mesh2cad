# A designer-style SubD cage for the GT3 hood: a structured grid whose lines are the hood's own design lines.
# Lines are drawn in top view (x,z); every grid vertex is the crossing of one "long" line (front-back) and one
# "cross" line (side-side). The vents are holes cut out of the grid, each closed by a ring of quads for the lip.
import json, numpy as np, trimesh, sys
C = 0.206359
cv = json.load(open('/home/claude/curves/hood_curves.json'))
O = np.load('outline.npy'); VL = np.load('vent_L.npy')
mesh = trimesh.load('target_quads_nobadge.obj', process=False)
def xz(a): return np.asarray(a)[:, [0, 2]]
def resample_z(poly, zs):
    poly = poly[np.argsort(poly[:, 1])]; return np.column_stack([np.interp(zs, poly[:, 1], poly[:, 0]), zs])
def seg_intersect(A, B):
    """first crossing of polylines A and B (each Nx2) -> point"""
    for i in range(len(A) - 1):
        p, r = A[i], A[i + 1] - A[i]
        for j in range(len(B) - 1):
            q, s = B[j], B[j + 1] - B[j]
            den = r[0] * s[1] - r[1] * s[0]
            if abs(den) < 1e-12: continue
            t = ((q - p)[0] * s[1] - (q - p)[1] * s[0]) / den; u = ((q - p)[0] * r[1] - (q - p)[1] * r[0]) / den
            if 0 <= t <= 1 and 0 <= u <= 1: return p + t * r
    return None
# ---- outline split into rear arc, left side, front edge (left half x <= C)
o = xz(O)
n = len(o)
def near(p): return int(np.argmin(np.linalg.norm(o - p, axis=1)))
cRL, cFL, cFR, cRR = near([-702, 711]), near([-381, 2100]), near([381, 2100]), near([702, 711])
def arc(i, j):
    # the outline between corners i and j that does not pass the other corners
    f = [(i + k) % n for k in range((j - i) % n + 1)]; r = [(i - k) % n for k in range((i - j) % n + 1)]
    others = {cRL, cFL, cFR, cRR} - {i, j}
    return o[f] if not (set(f[1:-1]) & others) else o[r]
rear = arc(cRL, cRR); rear = rear[np.argsort(rear[:, 0])]
side = arc(cRL, cFL); side = side[np.argsort(side[:, 1])]
front = arc(cFL, cFR); front = front[np.argsort(front[:, 0])]
print('corners', o[[cRL, cFL, cFR, cRR]].round(1).tolist(), 'rear', len(rear), 'side', len(side), 'front', len(front))
def ext(poly, d=300):
    """extend a polyline at both ends along its end tangents"""
    a = poly[0] + (poly[0] - poly[1]) / np.linalg.norm(poly[0] - poly[1]) * d
    b = poly[-1] + (poly[-1] - poly[-2]) / np.linalg.norm(poly[-1] - poly[-2]) * d
    return np.vstack([a, poly, b])
# ---- long lines (left half), each as a polyline in (x,z) from rear to front, extended past the outline
zs = np.linspace(600, 2250, 166)
cur = {i: xz(np.array(cv[i]['pts'])) for i in range(len(cv))}
# rib = a ridge (peak line, curves 5 + 7) with a steep face toward the centre (foot line, curve 10, then 2.5 mm
# inside the peak); further forward the same two lines become the scoop's inner wall (top 15/21, bottom 17)
ribtop = np.vstack([cur[10][np.argsort(cur[10][:, 1])], cur[7][np.argsort(cur[7][:, 1])] + [2.5, 0], [[-121, 1832]], cur[15][np.argsort(cur[15][:, 1])][1:], cur[21][np.argsort(cur[21][:, 1])][1:]])
ribtop = ribtop[np.argsort(ribtop[:, 1])]
_, keep = np.unique(ribtop[:, 1].round(1), return_index=True); ribtop = ribtop[np.sort(keep)]
ribbot = np.vstack([cur[5][np.argsort(cur[5][:, 1])], cur[7][np.argsort(cur[7][:, 1])][1:], cur[17][np.argsort(cur[17][:, 1])]])
ribbot = ribbot[np.argsort(ribbot[:, 1])]
scoop = np.vstack([cur[19][np.argsort(cur[19][:, 1])], cur[13][np.argsort(cur[13][:, 1])]])
scoop = scoop[np.argsort(scoop[:, 1])]
def long_line(poly): return ext(resample_z(poly, np.linspace(poly[:, 1].min(), poly[:, 1].max(), 80)), 400)
V = {}
V['V0'] = np.column_stack([np.full_like(zs, C), zs])
V['V1'] = np.column_stack([np.full_like(zs, -60.0), zs])
V['V2'] = long_line(ribtop)
V['V3'] = long_line(ribbot)
V['V5'] = long_line(scoop)
# beyond the vent's outer edge, bend toward the front edge so the line stays clear of the hood's front corner
v5 = np.asarray(V['V5']); v5 = v5[v5[:, 1] < 2000]
V['V5'] = np.vstack([v5, [[-368, 2040], [-366, 2085], [-352, 2112], [-340, 2300]]])
# scoop outer wall bottom (the wall under the V5 crease): extracted soft line, faded into V5 at the scoop front
wb = cur[25][np.argsort(cur[25][:, 1])]
v5r = resample_z(np.asarray(V['V5']), np.linspace(600, 2300, 300))
def v5x(z): return np.interp(z, v5r[:, 1], v5r[:, 0])
zz = np.linspace(600, 2300, 300)
off = np.interp(zz, [600, 1748, wb[0, 1], wb[-1, 1], 2003, 2300], [4, 4, wb[0, 0] - v5x(wb[0, 1]), wb[-1, 0] - v5x(wb[-1, 1]), 12, 12])
V['V5b'] = np.column_stack([v5x(zz) + off, zz])
z2 = np.linspace(600, 2250, 166)
r3, r5 = resample_z(V['V3'], z2), resample_z(np.asarray(V['V5b']), z2)
V['V4'] = r3 + (r5 - r3) * (1 / 3); V['V4b'] = r3 + (r5 - r3) * (2 / 3)
# ---- cross lines (left half), from the side (x<<0) to the centre
def cross_at(z_side, z_centre, through=None):
    x = np.linspace(-900, C, 200); z = z_side + (z_centre - z_side) * ((x + 900) / (900 + C)) ** 1.0
    return np.column_stack([x, z])
vent = xz(VL)
U = {}
rr = ext(rear[rear[:, 0] <= C + 1], 300)
scoopfront = cur[23][np.argsort(cur[23][:, 0])]
def blend(A, Bp, t):
    xs = np.linspace(-900, C, 300)
    a = np.interp(xs, A[:, 0], A[:, 1]); b = np.interp(xs, Bp[:, 0], Bp[:, 1]); return np.column_stack([xs, a + (b - a) * t])
U3 = np.vstack([[-900, 1748 + (1748 - 1832) / (338) * (900 - 459)], scoopfront, [[C, 1845]]])
rearpoly = rr
U['U0'] = None  # rear outline
U['U1'] = blend(rearpoly, U3, 0.3); U['U2'] = blend(rearpoly, U3, 0.6)
U['U2b'] = blend(rearpoly, U3, 0.83)
U['U3'] = U3
vr = vent[(vent[:, 1] < 2030)]; vr = vr[np.argsort(vr[:, 0])]
U['U4'] = np.vstack([[-900, 2010 - 25], vr[[0, -1]] + [[0, -4], [0, -4]], [[C, 1996]]])
vf = vent[(vent[:, 1] > 2080)]; vf = vf[np.argsort(vf[:, 0])]
U['U5'] = np.vstack([[-900, 2068], [-385, 2088], vf[[0, -1]] + [[0, 5], [0, 5]], [[C, 2110]]])
json.dump(dict(V={k: v.tolist() for k, v in V.items()}, U={k: (v.tolist() if v is not None else None) for k, v in U.items()},
               rear=rear.tolist(), side=side.tolist(), front=front.tolist()), open('lines.json', 'w'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, a = plt.subplots(figsize=(12, 13))
a.plot(o[:, 0], o[:, 1], 'k', lw=1); a.plot(vent[:, 0], vent[:, 1], 'k', lw=1)
for k, v in V.items(): a.plot(v[:, 0], v[:, 1], 'b', lw=1); a.text(v[60, 0], v[60, 1], k, color='b')
for k, v in U.items():
    if v is not None: a.plot(v[:, 0], v[:, 1], 'r', lw=1); a.text(v[1, 0], v[1, 1], k, color="r")
a.plot(rear[:, 0], rear[:, 1], 'g', lw=2); a.plot(side[:, 0], side[:, 1], 'm', lw=2); a.plot(front[:, 0], front[:, 1], 'c', lw=2)
a.set_xlim(-760, 60); a.set_ylim(650, 2200); a.set_aspect('equal'); plt.savefig('/tmp/lines.png', dpi=55)

# ---------------- grid vertices = crossings of long and cross lines ----------------
cols = ['side', 'V5', 'V5b', 'V4b', 'V4', 'V3', 'V2', 'V1', 'V0']
rows = ['U0', 'U1', 'U2', 'U2b', 'U3', 'U4', 'U5', 'U6']
LONG = dict(V); LONG['side'] = ext(side, 400)
CROSS = dict(U); CROSS['U0'] = ext(rear, 400); CROSS['U6'] = ext(front, 400)
G = np.zeros((len(rows), len(cols), 2))
for i, r in enumerate(rows):
    for j, c in enumerate(cols):
        if r == 'U0' and c == 'side': G[i, j] = o[cRL]; continue
        if r == 'U6' and c == 'side': G[i, j] = o[cFL]; continue
        p = seg_intersect(np.asarray(LONG[c]), np.asarray(CROSS[r]))
        if p is None: raise SystemExit(f'no crossing {r} x {c}')
        G[i, j] = p
np.save('grid_xz.npy', G)
fig, a = plt.subplots(figsize=(12, 13))
a.plot(o[:, 0], o[:, 1], 'k', lw=1); a.plot(vent[:, 0], vent[:, 1], 'k', lw=1)
for i in range(len(rows)): a.plot(G[i, :, 0], G[i, :, 1], 'r.-')
for j in range(len(cols)): a.plot(G[:, j, 0], G[:, j, 1], 'b.-')
a.set_xlim(-760, 60); a.set_ylim(650, 2200); a.set_aspect('equal'); plt.savefig('/tmp/grid.png', dpi=55)
print('grid ok', G.shape)
