# Close-up renders of a SubD cage's limit surface, drawn like a CAD Form view: shaded surface, patch edges (black),
# creased edges (magenta), and optionally the control cage (blue). Several views side by side.
# usage: render_corners.py cage.json out.png [label]   (VIEWS env: 'corners' (default) or 'flip')
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'fit'))
import sys, os, json, numpy as np, cv2, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '.')
from zr_render import render
import cc, ccpoly
c = json.load(open(sys.argv[1])); out = sys.argv[2]; label = sys.argv[3] if len(sys.argv) > 3 else ''
P = np.array(c['P']); F = c['F']; nv = len(P)
cc.FORCE_CORNERS = set(c['corners'])
class _All:
    def __contains__(self, x): return True
cc.FORCE_SMOOTH_BND = _All()
K = 4
csh = c.get('crease_s'); csh = None if csh is None else [np.inf if x >= 10 else x for x in csh]
S0, Q1, C1, r1 = ccpoly.step(nv, F, c['crease'], vcorner=c['corners'], csharp=csh)
M, Qk, Ck, root, grid = cc.build(S0.shape[0], Q1, C1, K - 1, csharp=ccpoly.OUT[0], corig=ccpoly.OUT[1])
T = (cc.limit_matrix(M.shape[0], Qk, Ck) @ M @ S0).tocsr()
X = T @ P
face0 = np.array(r1)[root]
Tri = np.vstack([Qk[:, [0, 1, 2]], Qk[:, [0, 2, 3]]])
N = trimesh.Trimesh(X, Tri, process=False).vertex_normals
st = trimesh.Trimesh(X, Tri, process=False)
# patch edges: fine edges between two different cage faces, or on the boundary
from collections import defaultdict
ef = defaultdict(list)
for fi, q in enumerate(Qk):
    for t in range(4): ef[tuple(sorted((q[t], q[(t + 1) % 4])))].append(face0[fi])
crk = set(tuple(sorted(e)) for e in np.asarray(Ck).tolist())
pe = [e for e, fs in ef.items() if len(fs) == 1 or fs[0] != fs[1]]
VIEWS = {'corners': [('front-outer vent corner', (-470, 640, 2230), (-356, 455, 2050), 24),
                     ('front-inner vent corner', (-20, 640, 2230), (-115, 455, 2085), 24),
                     ('rear corners / scoop', (-240, 760, 1720), (-240, 480, 2010), 34),
                     ('outer wall tip', (-620, 700, 1650), (-450, 560, 1790), 26)],
         'flip': [('step: rear rib -> flat -> inner wall', (40, 760, 1420), (-130, 640, 1700), 30),
                  ('inner wall from outside', (-330, 680, 1700), (-120, 560, 1900), 26)]}[os.environ.get('VIEWS', 'corners')]
W, H = 560, 420
def project(p, eye, tg, fov):
    eye, tg = np.array(eye, float), np.array(tg, float)
    fw = (tg - eye) / np.linalg.norm(tg - eye); rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt); uu = np.cross(rt, fw)
    foc = (H / 2) / np.tan(np.radians(fov) / 2); q = p - eye; z = q @ fw
    return np.c_[W / 2 + foc * (q @ rt) / z, H / 2 - foc * (q @ uu) / z], z
def visible(pts, eye):
    eye = np.array(eye, float); d = pts - eye; L = np.linalg.norm(d, axis=1); d /= L[:, None]
    loc, ri, _ = st.ray.intersects_location(np.repeat(eye[None], len(pts), 0), d, multiple_hits=False)
    vis = np.ones(len(pts), bool)
    for p, r in zip(loc, ri):
        if np.linalg.norm(p - eye) < L[r] - 1.0: vis[r] = False
    return vis
panels = []
for nm, eye, tg, fov in VIEWS:
    row = []
    for show_cage in (False, True):
        img = render(X, Tri, N, '/tmp/rc.png', W, H, eye, tg, fov=fov, mode=0).copy()
        for es, col, th in ((pe, (30, 30, 30), 1), ([e for e in pe if e in crk], (200, 0, 200), 2)):
            if not es: continue
            A = X[[e[0] for e in es]]; B = X[[e[1] for e in es]]; mid = (A + B) / 2
            n_ = N[[e[0] for e in es]]; vis = visible(mid + n_ * 0.3, eye)
            a2, za = project(A, eye, tg, fov); b2, zb = project(B, eye, tg, fov)
            for i in np.where(vis & (za > 1) & (zb > 1))[0]:
                cv2.line(img, tuple(np.int32(a2[i])), tuple(np.int32(b2[i])), col, th, cv2.LINE_AA)
        if show_cage:
            ce = set(tuple(sorted((q[t], q[(t + 1) % 4]))) for q in F for t in range(4)); cr0 = set(tuple(sorted(e)) for e in c['crease'])
            p2, z = project(P, eye, tg, fov)
            for a, b in ce:
                if z[a] > 1 and z[b] > 1:
                    cv2.line(img, tuple(np.int32(p2[a])), tuple(np.int32(p2[b])), (0, 140, 255) if (a, b) in cr0 else (220, 120, 0), 2 if (a, b) in cr0 else 1, cv2.LINE_AA)
            for i in range(nv):
                if z[i] > 1: cv2.circle(img, tuple(np.int32(p2[i])), 3, (220, 120, 0), -1)
        cv2.putText(img, f'{label} {nm}' + (' + cage' if show_cage else ''), (8, 20), 0, 0.5, (0, 0, 180), 1, cv2.LINE_AA)
        row.append(img)
    panels.append(np.hstack(row))
cv2.imwrite(out, np.vstack(panels))
print('wrote', out)
