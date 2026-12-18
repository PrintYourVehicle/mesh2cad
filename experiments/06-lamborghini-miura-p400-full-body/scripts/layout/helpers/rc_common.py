# helpers for the rear clam layout (+x half): feature polylines, points on them, rays onto the mesh
import sys, numpy as np, trimesh
sys.path.insert(0, '/home/claude/v9')
from layout import Panel

def load():
    p = Panel('rear_clam', '/home/claude/v9/targets/rear_clam.obj', sharp_deg=8); p.exact_xyz = True
    return p

def chainpoly(p, ids, rev=()):
    """3D polyline from chains joined end to end (each chain flipped so it continues the previous one)."""
    out = None
    for c in ids:
        q = p.V[p.chains[c]]
        if out is None:
            out = q
            continue
        if np.linalg.norm(q[0] - out[-1]) > np.linalg.norm(q[-1] - out[-1]): q = q[::-1]
        if np.linalg.norm(out[0] - q[0]) < np.linalg.norm(out[-1] - q[0]) and len(out) == len(p.chains[ids[0]]):
            out = out[::-1]                      # first chain was the wrong way round
            if np.linalg.norm(q[0] - out[-1]) > np.linalg.norm(q[-1] - out[-1]): q = q[::-1]
        out = np.vstack([out, q[1:] if np.linalg.norm(q[0] - out[-1]) < 1e-6 else q])
    return out

def loopseg(p, li, i0, i1):
    l = p.loops[li]; n = len(l)
    idx = [(i0 + k) % n for k in range((i1 - i0) % n + 1)]
    return p.V[l[idx]]

def at(poly, axis, val, near=None):
    """Point(s) where a 3D polyline crosses coordinate axis = val; the one nearest to `near` (or the first)."""
    k = 'xyz'.index(axis); P = np.asarray(poly, float); hits = []
    for a, b in zip(P[:-1], P[1:]):
        if (a[k] - val) * (b[k] - val) <= 0 and a[k] != b[k]:
            t = (val - a[k]) / (b[k] - a[k]); hits.append(a + t * (b - a))
    if not hits: raise ValueError(f'no crossing {axis}={val}')
    hits = np.array(hits)
    if near is None: return hits[0]
    return hits[np.argmin(np.linalg.norm(hits - np.asarray(near, float), axis=1))]

def nearest_on(poly, xyz):
    P = np.asarray(poly, float); best = (1e18, None)
    for a, b in zip(P[:-1], P[1:]):
        d = b - a; t = np.clip((xyz - a) @ d / max(d @ d, 1e-12), 0, 1); q = a + t * d; dd = np.linalg.norm(q - xyz)
        if dd < best[0]: best = (dd, q)
    return best[1]

def ray(p, origin, direction, near=None):
    loc, _, _ = p.full.ray.intersects_location([origin], [direction], multiple_hits=True)
    if len(loc) == 0: raise ValueError(f'ray miss {origin} {direction}')
    if near is None: return loc[np.argmin(np.linalg.norm(loc - np.asarray(origin), axis=1))]
    return loc[np.argmin(np.linalg.norm(loc - np.asarray(near), axis=1))]
def top(p, x, y, near=None): return ray(p, [x, y, 2000.], [0, 0, -1.], near)
def side(p, y, z, near=None): return ray(p, [2000., y, z], [-1., 0, 0], near)
def rear(p, x, z, near=None): return ray(p, [x, 3000., z], [0, -1., 0], near)
def below(p, x, y, near=None): return ray(p, [x, y, -500.], [0, 0, 1.], near)
