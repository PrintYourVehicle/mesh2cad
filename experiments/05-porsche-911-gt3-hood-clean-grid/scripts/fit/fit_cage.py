# Fit a coarse SubD cage to the target mesh (iterative closest point, point-to-plane both ways, boundary and
# character-line terms, a little fairness). The cage keeps its layout; only the control points move.
import json, sys, os, numpy as np, trimesh, scipy.sparse as sp
from scipy.sparse.linalg import lsqr, spsolve
from scipy.spatial import cKDTree
sys.path.insert(0, '.'); import cc, ccpoly
C = 0.206359
K = int(os.environ.get('K', '4')); LAM = float(os.environ.get('LAM', '0.02'))
target = trimesh.load('target_quads_nobadge.obj', process=False)
ms, mf = trimesh.sample.sample_surface_even(target, 40000, seed=1)
mn = target.face_normals[mf]
E = target.edges_sorted; u, cnt = np.unique(E, axis=0, return_counts=True); be = u[cnt == 1]
bpts = np.vstack([np.linspace(target.vertices[a], target.vertices[b], 8) for a, b in be]); tb = cKDTree(bpts)
cv = json.load(open('hood_curves.json'))
lines = np.vstack([np.array(x['raw']) for x in cv if x['kind'] in ('sharp', 'crease') and not (np.abs(np.array(x['raw'])[:, 0]).max() < 45 and np.array(x['raw'])[:, 2].min() > 2005)])
lines = np.vstack([np.linspace(a, b, 6) for a, b in zip(lines[:-1], lines[1:]) if np.linalg.norm(a - b) < 20])
tl = cKDTree(lines)
def _curve(ids, shift=None):
    out = []
    for i in ids:
        R = np.array(cv[i]['raw'], float)
        if shift and i in shift: R = R + [shift[i], 0, 0]
        M_ = R.copy(); M_[:, 0] = 2 * C - M_[:, 0]
        for Q in (R, M_):
            L = np.linalg.norm(np.diff(Q, axis=0), axis=1)
            out += [np.linspace(a, b, max(2, int(l / 1.0) + 1)) for a, b, l in zip(Q[:-1], Q[1:], L)]
    return cKDTree(np.vstack(out))
TAGLINES = {'ribtop': _curve([10, 7], {7: 2.5}), 'ribbot': _curve([5, 7]), 'walltop': _curve([15, 21]), 'wallbot': _curve([17]),
            'owtop': _curve([13]), 'owbot': _curve([25]), 'lip': _curve([3])}
def fit(c, ITERS=12, verbose=True):
  P = np.array(c['P'], float); F = c['F']; crease = c['crease']; corners = c['corners']; nv = len(P)
  # ---- subdivision operator to limit points
  cc.FORCE_SMOOTH_BND = set(range(10 ** 7)); cc.FORCE_CORNERS = set(corners)
  csh = c.get('crease_s'); csh = None if csh is None else [np.inf if x >= 10 else x for x in csh]
  S0, Q1, C1, r1 = ccpoly.step(nv, F, crease, vcorner=corners, csharp=csh)
  s1, o1 = ccpoly.OUT
  M, Qk, Ck, root, grid = cc.build(S0.shape[0], Q1, C1, K - 1, csharp=s1, corig=o1)
  orig_k = cc.OUT_O
  T = (cc.limit_matrix(M.shape[0], Qk, Ck) @ M @ S0).tocsr()
  Tri = np.vstack([Qk[:, [0, 1, 2]], Qk[:, [0, 2, 3]]])
  # limit points that lie on crease edges / the boundary (for line terms)
  from collections import Counter
  ek = Counter(tuple(sorted(e)) for q in Qk for e in zip(q, np.roll(q, -1)))
  lbnd = np.array(sorted(set(v for e, n in ek.items() if n == 1 for v in e)))
  crk = set(tuple(sorted(e)) for e in map(tuple, Ck)) if len(Ck) else set()
  lcr = np.array(sorted(set(v for e in crk for v in e)))
  TAGS = None
  if 'crease_tag' in c and len(c['crease_tag']) == len(crease):
      TAGS = {}
      for j, o in enumerate(orig_k):
          TAGS.setdefault(c['crease_tag'][o], set()).update(np.asarray(Ck[j]).ravel().tolist())
      TAGS = {k: np.array(sorted(v)) for k, v in TAGS.items()}
  # cage mirror map and umbrella Laplacian
  if 'mir' in c: mir = np.array(c['mir'])
  else:
      Mx = P.copy(); Mx[:, 0] = 2 * C - Mx[:, 0]; dmir, mir = cKDTree(P).query(Mx)
      assert dmir.max() < 1.0, dmir.max()
  ce = set(tuple(sorted((q[t], q[(t + 1) % 4]))) for q in F for t in range(4))
  rows, cols = [], []
  for a, b in ce: rows += [a, b]; cols += [b, a]
  W = sp.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(nv, nv)); deg = np.asarray(W.sum(1)).ravel()
  Lap = sp.eye(nv) - sp.diags(1 / deg) @ W
  def kron3(A): return sp.kron(A, sp.eye(3), format='csr')     # x,y,z interleaved unknowns
  T3 = kron3(T); L3 = kron3(Lap)
  def plane_rows(R, N, targets, w):
      # rows  w * n^T (R p) = w * n^T c   for each sample, R = sparse (m x nv)
      m = R.shape[0]; Rc = R.tocoo()
      rr = np.concatenate([Rc.row] * 3); cc_ = np.concatenate([Rc.col * 3 + k for k in range(3)])
      vv = np.concatenate([Rc.data * N[Rc.row, k] for k in range(3)])
      A = sp.csr_matrix((vv * w, (rr, cc_)), shape=(m, 3 * nv))
      return A, w * np.einsum('ij,ij->i', N, targets)
  def point_rows(R, targets, w):
      return kron3(R) * w, (targets * w).ravel()
  p = P.ravel().copy()
  P0 = P.copy(); pins = np.array(c.get('pins', corners), int)
  corner_xyz = np.array(c.get('pin_xyz', P0[pins].tolist())) if len(pins) else None
  # keep the layout: each control point may move freely along the surface normal, but only a little along the surface
  TANW = float(os.environ.get('TANW', '0')); TANI = float(os.environ.get('TANI', '0.3'))
  if TANW > 0:
      # points on a line (crease or boundary) may not slide ALONG the line; interior points are held lightly along the surface
      from collections import defaultdict
      ec = defaultdict(int)
      for q in F:
          for t in range(4): ec[tuple(sorted((q[t], q[(t + 1) % 4])))] += 1
      nb = defaultdict(list)
      for e in [tuple(sorted(e)) for e in crease] + [e for e, k in ec.items() if k == 1]:
          nb[e[0]].append(e[1]); nb[e[1]].append(e[0])
      _, _, tid0 = trimesh.proximity.closest_point(target, P0); nrm = target.face_normals[tid0]
      R_, Cc_, V_ = [], [], []; r = 0; wts = []
      fcount = np.bincount(np.array(F).ravel(), minlength=nv)
      for v in range(nv):
          ns = sorted(set(nb[v]))
          if ns and (len(ns) == 1 or (fcount[v] == 3 and len(ns) == 2)):
              # end of a crease line, or a concave corner of an opening: hold it along the surface in both directions
              t1 = np.cross(nrm[v], [0, 0, 1.0]); t1 /= np.linalg.norm(t1); dirs = [t1, np.cross(nrm[v], t1)]; w = 1.0
          elif ns:
              if len(ns) >= 2:
                  d = P0[ns[0]] - P0[ns[1]] if len(ns) == 2 else P0[ns[0]] - P0[ns[-1]]
              else: d = P0[ns[0]] - P0[v]
              dirs = [d / np.linalg.norm(d)]; w = 1.0
          else:
              t1 = np.cross(nrm[v], [0, 0, 1.0]); t1 /= np.linalg.norm(t1); dirs = [t1, np.cross(nrm[v], t1)]; w = TANI
          for d in dirs:
              R_ += [r] * 3; Cc_ += [3 * v, 3 * v + 1, 3 * v + 2]; V_ += list(d * w); r += 1
      At = sp.csr_matrix((V_, (R_, Cc_)), shape=(r, 3 * nv)); bt = At @ P0.ravel()
  for it in range(ITERS):
      X = (T3 @ p).reshape(-1, 3)
      st = trimesh.Trimesh(X, Tri, process=False)
      # surface -> mesh (point-to-plane)
      sel = np.arange(0, len(X), 2)
      cp, dd, tid = trimesh.proximity.closest_point(target, X[sel])
      A1, b1 = plane_rows(T[sel], target.face_normals[tid], cp, 1.0)
      A1t, b1t = point_rows(T[sel], cp, 0.1)
      # mesh -> surface (point-to-plane, rows interpolate the triangle's limit points)
      cps, dds, tri = trimesh.proximity.closest_point(st, ms)
      bc = trimesh.triangles.points_to_barycentric(st.triangles[tri], cps)
      rr = np.repeat(np.arange(len(ms)), 3); vv = bc.ravel()
      Rm = sp.csr_matrix((vv, (rr, np.arange(len(rr)))), shape=(len(ms), len(rr))) @ T[Tri[tri].ravel()]
      A2, b2 = plane_rows(Rm, mn, ms, 1.0)
      # boundary: limit boundary points onto the mesh outline (point-to-point)
      _, bj = tb.query(X[lbnd]); A3, b3 = point_rows(T[lbnd], bpts[bj], 2.0)
      # character lines: limit points on crease edges onto the extracted sharp lines
      blocks = [(A1, b1), (A1t, b1t), (A2, b2), (A3, b3)]
      if TAGS is not None:
          for tg, ids in TAGS.items():
              tree = TAGLINES[tg]; dl, lj = tree.query(X[ids]); ok = dl < 6.0
              if ok.any(): blocks.append(point_rows(T[ids[ok]], tree.data[lj[ok]], float(os.environ.get('LINEW', '1.5'))))
      elif len(lcr):
          dl, lj = tl.query(X[lcr]); ok = dl < 8.0
          if ok.any() and float(os.environ.get('LINEW', '1.5')) > 0: blocks.append(point_rows(T[lcr[ok]], lines[lj[ok]], float(os.environ.get('LINEW', '1.5'))))
      if len(pins):
          blocks.append(point_rows(T[pins], corner_xyz, 20.0))     # limit point at a corner = the hood's corner
      if TANW > 0: blocks.append((At * TANW, bt * TANW))
      lam = LAM * (0.5 ** (it / 4))
      blocks.append((L3 * np.sqrt(lam * len(sel) / nv), np.zeros(3 * nv)))
      A = sp.vstack([b[0] for b in blocks]).tocsr(); b = np.concatenate([b[1] for b in blocks])
      p = spsolve((A.T @ A).tocsc(), A.T @ b)
      Pn = p.reshape(-1, 3); Pm = Pn[mir].copy(); Pm[:, 0] = 2 * C - Pm[:, 0]; Pn = (Pn + Pm) / 2   # keep exact symmetry
      p = Pn.ravel()
      if verbose: print(f'iter {it}: surface->mesh p50 {np.median(dd):.3f} p99 {np.percentile(dd, 99):.2f} max {dd.max():.2f} | mesh->surface p99 {np.percentile(dds, 99):.2f} max {dds.max():.2f} mm', flush=True)
  P = p.reshape(-1, 3); X = T @ P
  c = dict(c); c['P'] = P.tolist(); c['mir'] = [int(x) for x in mir]
  # error per cage face: worst limit point inside it (limit points carry their level-1 face -> cage face)
  st = trimesh.Trimesh(X, Tri, process=False)
  d = trimesh.proximity.closest_point(target, X)[1]
  dms = trimesh.proximity.closest_point(st, ms)
  # cage face of each level-K face
  root1_of_k = root                               # level-K face -> level-1 face
  face0 = np.array(r1)[root1_of_k]                # level-1 face -> cage face
  ferr = np.zeros(len(F))
  vf = np.zeros(len(X), int); vf[Qk.ravel()] = np.repeat(face0, 4)
  np.maximum.at(ferr, vf, d)
  tri_face = np.r_[face0, face0]
  np.maximum.at(ferr, tri_face[dms[2]], dms[1])
  stats = dict(s2m_p50=float(np.median(d)), s2m_p99=float(np.percentile(d, 99)), s2m_max=float(d.max()),
               m2s_p99=float(np.percentile(dms[1], 99)), m2s_max=float(dms[1].max()))
  return c, X, Tri, ferr, stats
if __name__ == '__main__':
  IN, OUT = sys.argv[1], sys.argv[2]
  c, X, Tri, ferr, st = fit(json.load(open(IN)), int(os.environ.get('ITERS', '12')))
  print(json.dumps(st))
  json.dump(c, open(OUT, 'w')); np.savez(OUT.replace('.json', '.npz'), X=X, Tk=Tri, ferr=ferr)
