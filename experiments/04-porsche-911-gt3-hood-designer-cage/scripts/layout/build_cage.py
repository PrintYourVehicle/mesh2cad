# grid crossings (top view) -> 3D SubD cage: mirror, cut the vent holes, add a lip ring, lift onto the hood
import json, numpy as np, trimesh
C = 0.206359
G = np.load('grid_xz.npy')                       # rows U0..U6 (rear->front), cols side,V5,V4b,V4,V3,V2,V1,V0
mesh = trimesh.load('target_quads_nobadge.obj', process=False)
O = np.load('outline.npy'); VL = np.load('vent_L.npy'); VR = np.load('vent_R.npy')
R, Cn = G.shape[:2]
# full grid columns: left side ... V0 ... right side
cols = list(range(Cn)) + list(range(Cn - 2, -1, -1))
XZ = np.zeros((R, len(cols), 2))
for k, j in enumerate(cols):
    XZ[:, k] = G[:, j]
    if k >= Cn: XZ[:, k, 0] = 2 * C - G[:, j, 0]
NC = len(cols)
vid = np.arange(R * NC).reshape(R, NC)
P = np.zeros((R * NC, 3))
# lift: top-most hit straight down; boundary points snap to the outline
loc, ri, _ = mesh.ray.intersects_location(np.column_stack([XZ[..., 0].ravel(), np.full(R * NC, 3000.0), XZ[..., 1].ravel()]),
                                          np.tile([0, -1.0, 0], (R * NC, 1)), multiple_hits=True)
top = np.full(R * NC, np.nan)
for p, r in zip(loc, ri): top[r] = p[1] if np.isnan(top[r]) else max(top[r], p[1])
P[:, 0] = XZ[..., 0].ravel(); P[:, 2] = XZ[..., 1].ravel(); P[:, 1] = top
onb = np.zeros((R, NC), bool); onb[0, :] = onb[-1, :] = True; onb[:, 0] = onb[:, -1] = True
for i in range(R):
    for k in range(NC):
        if onb[i, k]:
            d = np.linalg.norm(O[:, [0, 2]] - XZ[i, k], axis=1); P[vid[i, k]] = O[np.argmin(d)]
        elif np.isnan(P[vid[i, k], 1]):
            # over the vent opening: take the closest point of the hood (the lip) to this spot
            q = np.array([XZ[i, k, 0], np.nanmean(top), XZ[i, k, 1]])
            cand = mesh.vertices[np.linalg.norm(mesh.vertices[:, [0, 2]] - XZ[i, k], axis=1) < 40]
            q[1] = cand[:, 1].max() if len(cand) else q[1]
            P[vid[i, k]] = trimesh.proximity.closest_point(mesh, q[None])[0][0]
F = []
hole_rows = {5}; hole_cols_L = {1, 2, 3, 4, 5}; hole_cols_R = {NC - 2 - c for c in hole_cols_L}
for i in range(R - 1):
    for k in range(NC - 1):
        if i in hole_rows and (k in hole_cols_L or k in hole_cols_R): continue
        F.append([vid[i, k], vid[i, k + 1], vid[i + 1, k + 1], vid[i + 1, k]])
# fix winding so normals point up
def fn(q): Q = P[q]; return np.cross(Q[2] - Q[0], Q[3] - Q[1])
if np.mean([fn(q)[1] for q in F]) < 0: F = [q[::-1] for q in F]
# lip rings: outer loop = hole outline in the grid, inner loop = the real vent edge
crease = set()
def key(a, b): return (a, b) if a < b else (b, a)
rings = []
cvs = json.load(open('/home/claude/curves/hood_curves.json'))
lip = np.vstack([np.array(x['raw']) for x in cvs if x['kind'] == 'sharp' and np.ptp(np.array(x['raw'])[:, 2]) > 250 and np.ptp(np.array(x['raw'])[:, 0]) > 250])
lipR = lip[lip[:, 0] > C]; lipL = lip[lip[:, 0] < C]
def dense(loop):
    return np.vstack([np.linspace(loop[t], loop[(t + 1) % len(loop)], 10, endpoint=False) for t in range(len(loop))])
for (c0, c1), loop3d, lipc in (((1, 6), VL, lipL), ((NC - 7, NC - 2), VR, lipR)):
    outer = [vid[5, k] for k in range(c0, c1 + 1)] + [vid[6, k] for k in range(c1, c0 - 1, -1)]
    # lip top: the outer loop's side and front vertices sit on the extracted lip/wall-top line
    for t, v in enumerate(outer):
        if 1 <= t <= (c1 - c0) - 1: continue              # rear edge of the hole: keep the lifted floor point
        P[v] = lipc[np.argmin(np.linalg.norm(lipc[:, [0, 2]] - P[v, [0, 2]], axis=1))]
    # inner loop: the vent edge, in the same order around the hole as the outer loop
    D = dense(loop3d); n = len(D)
    idx = [int(np.argmin(np.linalg.norm(D[:, [0, 2]] - P[v, [0, 2]], axis=1))) for v in outer]
    step = 1 if ((idx[1] - idx[0]) % n) < n / 2 else -1
    pos = [idx[0]]
    for t in range(1, len(idx)):
        d = ((idx[t] - pos[-1]) * step) % n
        pos.append((pos[-1] + step * max(d, 1)) % n)
    inner = []
    for j in pos:
        inner.append(len(P)); P = np.vstack([P, D[j]])
    n = len(outer)
    for t in range(n):
        q = [outer[t], outer[(t + 1) % n], inner[(t + 1) % n], inner[t]]
        F.append(q)
    rings.append((outer, inner))
# winding of ring quads consistent with neighbours (orientation check by shared edges)
import collections
def orient(F):
    # propagate one consistent winding from face 0 (neighbours must traverse a shared edge in opposite directions)
    ed = collections.defaultdict(list)
    for i, q in enumerate(F):
        for t in range(4): ed[key(q[t], q[(t + 1) % 4])].append(i)
    done = {0}; stack = [0]
    while stack:
        i = stack.pop(); q = F[i]
        for t in range(4):
            a, b = q[t], q[(t + 1) % 4]
            for j in ed[key(a, b)]:
                if j in done: continue
                r = F[j]
                if any(r[u] == a and r[(u + 1) % 4] == b for u in range(4)): F[j] = r[::-1]
                done.add(j); stack.append(j)
    if np.mean([fn(q)[1] for q in F]) < 0: F = [q[::-1] for q in F]
    return F
F = orient(F)
corner_ids = [int(vid[0, 0]), int(vid[0, NC - 1])]
json.dump(dict(P=P.tolist(), F=[list(map(int, q)) for q in F], grid_rows=R, grid_cols=NC, pins=corner_ids, pin_xyz=P[corner_ids].tolist(),
               rings=[[list(map(int, o)), list(map(int, i))] for o, i in rings]), open('cage_grid0.json', 'w'))
print('cage', len(P), 'points', len(F), 'quads')
