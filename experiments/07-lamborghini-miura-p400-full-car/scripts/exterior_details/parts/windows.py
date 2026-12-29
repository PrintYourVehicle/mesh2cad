"""windows: windscreen trim, seal and glass; side window channels and glass; door louvres, handle and lock; wipers.
Run: python3 parts/windows.py [fast]      -> out/windows.step, out/windows.json   (fast = no self-intersection test)

Every trim strip is a cross-section carried along two measured edge curves (outer edge O on the paint, inner edge I on the opening),
so a changed body opening only changes the curves; the gaps and depths are in MATE."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy                         # first: provides mathutils for the checks
from common import *
import build123d as b, common
common.tess.__defaults__ = (.05, .1)          # thin trim: finer tessellation for checks and pictures
from scipy.interpolate import splprep, splev, UnivariateSpline
from scipy.optimize import minimize

MATE = dict(paint_gap=.2,        # windscreen rubber to paint edge
            panel=3.2,           # depth below the paint where the rubber may pass under a 3 mm panel
            tuck=dict(base=8., pillar=2.5, header=2.5),   # how far the windscreen rubber reaches under the paint (the pillar is only 25 mm wide)
            glass=4.,            # all glass (guess: the source glass is a single skin)
            ws_lip=2.5,          # windscreen glass outer face below the source skin = rubber lip over it
            ws_glass_in=6.,      # windscreen glass edge inside the rubber lip
            side_lip=2.,         # side glass outer face below the source skin = outer rubber lip
            edge_top=1.,         # side glass edge beyond the drip trim's free edge (the body flange is only 4 mm away)
            edge_rear=8.,        # side glass edge behind the door trim's free edge
            clear=.3,            # sliding clearance on each face
            flange=.5,           # channel to body flange
            belt_drop=60.)       # side glass continues this far below the waist
unit = lambda v: v/np.linalg.norm(v, axis=-1, keepdims=True)
V3 = lambda P: [b.Vector(*map(float, p)) for p in P]

# ------------------------------------------------------------------ strips
def curve(P, n, s=.15, ext=0.):
    """fair spline through P at n even stations, with straight tangent extensions of ext mm (4 stations each) at both ends"""
    Q = smooth_resample(P, n, s)
    if ext:
        a, z = unit(Q[0]-Q[1]), unit(Q[-1]-Q[-2]); k = np.array([1, .66, .33])[:, None]*ext
        Q = np.vstack([Q[0]+a*k, Q, Q[-1]+z*k[::-1]])
    return Q
def tangents(P): return unit(np.gradient(P, axis=0))
def cross_pts(O, T, I):
    """for each station: the point of polyline I in the plane through O[i] normal to T[i] (nearest one)"""
    out = []
    for o, t in zip(O, T):
        d = (I-o)@t; k = np.where(d[:-1]*d[1:] <= 0)[0]
        if len(k) == 0: out.append(I[np.argmin(abs(d))]); continue
        c = I[k]+(I[k+1]-I[k])*(d[k]/(d[k]-d[k+1]+1e-12))[:, None]; out.append(c[np.argmin(np.linalg.norm(c-o, axis=1))])
    return np.array(out)
def fair(X, s, k=3):
    """smooth a station-wise vector field"""
    u = np.arange(len(X)); return np.stack([UnivariateSpline(u, X[:, i], s=len(X)*s*s, k=k)(u) for i in range(X.shape[1])], 1)
class Frame:
    """stations along O; axis w from O toward I, axis n = outward (away from the cabin)"""
    def __init__(f, O, I, inside, smooth=.01):
        T = tangents(O); W = cross_pts(O, T, I)-O; f.width = np.linalg.norm(W, axis=1); W = fair(unit(W), smooth); W -= T*(W*T).sum(1)[:, None]
        f.O, f.T, f.W = O, T, unit(W); f.N = np.cross(f.T, f.W)
        if np.mean(((O-inside)*f.N).sum(1)) < 0: f.N = -f.N
    def at(f, w, n): return f.O+f.W*np.broadcast_to(w, len(f.O))[:, None]+f.N*np.broadcast_to(n, len(f.O))[:, None]
def loft(f, prof, idx=None):
    """solid through the sections. prof: list of edges; each edge a list of (w, n) points (2 = line, more = spline); w, n may be arrays"""
    idx = range(len(f.O)) if idx is None else idx; ws = []
    G = [[f.at(w, n) for w, n in e] for e in prof]
    for i in idx:
        ws.append(b.Wire([b.Line(*V3([g[i] for g in e])) if len(e) == 2 else b.Spline(*V3([g[i] for g in e])) for e in G]))
    s = b.Solid.loft(ws); return s if s.volume > 0 else b.Solid(s.wrapped.Reversed())
def poly(P): return [[P[i], P[(i+1) % len(P)]] for i in range(len(P))]
def mitre(solid, a, c, n, keep_pt):
    """cut by the plane through a and c that contains n; keep the side of keep_pt"""
    z = unit(np.cross(c-a, n)); z = z if (keep_pt-a)@z > 0 else -z
    # a local block, not a half space: the base strip wraps so far round that an endless plane would cut it twice
    r = solid.cut(b.Box(140, 140, 80).moved(b.Location(b.Plane(origin=tuple(a), z_dir=tuple(-z)))*b.Location((0, 0, 40)))); return max(r.solids(), key=lambda q: q.volume)
def fuse(*S): r = S[0].fuse(*S[1:]); return r.solids()[0] if len(r.solids()) == 1 else r
def soften(s, pick, radii):
    """fillet the picked edges (pick: solid -> edges) with the largest radius that works; else a small chamfer"""
    for r in radii:
        try:
            q = s.fillet(r, pick(s)); q = q.solids()[0] if len(q.solids()) == 1 else None
            if q is not None and q.is_valid: return q
        except Exception: pass
    for r in radii:
        try:
            q = s.chamfer(r*.7, None, pick(s))
            if q.is_valid: return q.solids()[0]
        except Exception: pass
    print('  edges left sharp'); return s
def isl(n, nv): return [i for i in islands(*src(n)) if len(i[0]) == nv and i[0][:, 0].max() > 1][0]

# ------------------------------------------------------------------ windscreen
def fit_skin(S, V, drop, lam=2.5e3, hold=.05):
    """move the sheet S (nu, nv, 3) along its normals onto the measured skin vertices V, drop mm below them; the offset field is the stiffest plate
    (small Laplacian) that does it, so the few flat polygons of the source leave no trace. The rim is only loosely held to the seal."""
    from scipy.sparse import coo_matrix, identity, kron, diags, vstack; from scipy.sparse.linalg import spsolve; from scipy.spatial import cKDTree
    nu, nv = S.shape[:2]; hu = np.linalg.norm(np.diff(S, axis=0), axis=2).mean(); hv = np.linalg.norm(np.diff(S, axis=1), axis=2).mean()
    N = unit(np.cross(np.gradient(S, axis=0), np.gradient(S, axis=1))); N = N if N[nu//2, nv//2, 2] > 0 else -N
    P, Q = S.reshape(-1, 3), N.reshape(-1, 3); d, k = cKDTree(P).query(V, k=4); w = 1/(d+1e-3); w /= w.sum(1)[:, None]; k = k.astype(int); h = (V-(P[k]*w[..., None]).sum(1)); n = unit((Q[k]*w[..., None]).sum(1)); off = (h*n).sum(1)-drop
    A = coo_matrix((w.ravel(), (np.repeat(np.arange(len(V)), 4), k.ravel())), shape=(len(V), nu*nv)); D = lambda n, h: diags([1, -2, 1], [0, 1, 2], shape=(n-2, n))/h**2
    I = np.arange(nu*nv).reshape(nu, nv); rim = np.unique(np.r_[I[0], I[-1], I[:, 0], I[:, -1]]); c = np.sqrt(len(V)/(nu*nv))
    M = vstack([A, c*lam*kron(D(nu, hu), identity(nv)), c*lam*kron(identity(nu), D(nv, hv)), hold*identity(nu*nv, format='csr')[rim]]).tocsc(); y = np.r_[off, np.zeros(M.shape[0]-len(off))]
    x = spsolve((M.T@M).tocsc(), M.T@y).reshape(nu, nv); x = (x+x[::-1])/2; r = A@x.ravel()-off
    print('windscreen: skin fit residual rms/max', r.std().round(2), abs(r).max().round(2), 'offset from seal-born sheet', x.min().round(1), x.max().round(1)); return S+x[..., None]*N
def windscreen():
    cab = np.array([0, 100, 500.])
    out = boundary_loops(*src('body_a carpaint'))[1]                          # NAMED CURVE: paint edge of the windscreen opening
    inn = boundary_loops(*isl('body_a rubber_smooth', 229)); inn = min(inn[:2], key=lambda l: l[:, 0].max())      # rubber lip on the glass
    def split(L, tops, bots):
        """half loop -> base (centre to corner), pillar (bottom to top), header (corner to centre); corner points"""
        H = L[L[:, 0] > .5]; H = H[np.argsort(np.arctan2(H[:, 1]+250, H[:, 0]))]; kb = np.argmin(np.linalg.norm(H-bots, axis=1)); kt = np.argmin(np.linalg.norm(H-tops, axis=1))
        c = L[abs(L[:, 0]) < .5]; lo, hi = c[c[:, 1] < 0].mean(0), c[c[:, 1] > 0].mean(0); lo[0] = hi[0] = 0
        return np.vstack([lo, H[:kb+1]]), H[kb:kt+1], np.vstack([H[kt:], hi]), H[kb], H[kt]
    Ob, Op, Oh, Kb, Kt = split(out, np.array([555.8, 148.1, 918.9]), np.array([754.9, -228.1, 617.1]))
    Ib, Ip, Ih, kb, kt = split(inn, np.array([547., 117.7, 910.]), np.array([734.6, -240., 635.4]))
    # the two paint vertices beside the top corner belong to its 6 mm mesh bevel
    Oh = np.vstack([Oh[0], Oh[2:]]) if np.linalg.norm(Oh[1]-Oh[0]) < 8 else Oh; Op = Op[[0]+[i for i in range(1, len(Op)) if np.linalg.norm(Op[i]-Op[0]) > 10]]
    M = np.array([-1, 1, 1]); full = lambda P, c0: np.vstack([P[::-1]*M, P[1:]]) if c0 else np.vstack([P, (P*M)[::-1][1:]])
    seg = {'base': (full(Ob, 1), full(Ib, 1), 61), 'pillar': (Op, Ip, 25), 'header': (full(Oh, 0), full(Ih, 0), 41)}; F = {}
    for k, (O, I, n) in seg.items():
        O = curve(O, n, .25, 40); I = curve(I, 4*n, .25, 60)
        if k != 'pillar': O = (O+O[::-1]*M)/2; I = (I+I[::-1]*M)/2
        F[k] = Frame(O, I, cab)
    g, p, t = MATE['paint_gap'], MATE['panel'], MATE['tuck']; W = np.mean([f.width[5:-5].mean() for f in F.values()]); print('windscreen strip width', {k: (f.width[5:-5].min().round(1), f.width[5:-5].max().round(1)) for k, f in F.items()})
    c0, c1 = 4.6, W-4.8                                                       # chrome strip between the two rubber lips (measured widths)
    gt = -MATE['ws_lip']                                                       # glass outer face below the lip line; nose = cabin side of the seal, measured on the source's inner rubber
    m = (c0+c1)/2; h = (c1-c0)/2
    chrome = [[(c0+.05, -.35), (c0+.05, .45)], [(c0+.05+(1+x)*(h-.05), .45+1.*(1-x**4)) for x in (-1, -.8, -.4, 0, .4, .8, 1)], [(c1-.05, .45), (c1-.05, -.35)], [(c1-.05, -.35), (c0+.05, -.35)]]
    nb, nt = [unit(x+y) for x, y in ((F['base'].N[-5], F['pillar'].N[4]), (F['pillar'].N[-5], F['header'].N[4]))]
    cut = {}
    def cutseg(k, s):
        mid = F[k].O[len(F[k].O)//2]
        if k == 'pillar': return mitre(mitre(s, Kb, kb, nb, mid), Kt, kt, nt, mid)
        a, c, n = (Kb, kb, nb) if k == 'base' else (Kt, kt, nt); return mitre(mitre(s, a, c, n, mid), a*M, c*M, n*M, mid)
    C = {k: cutseg(k, loft(f, chrome)) for k, f in F.items()}
    # glass: its four edges are the strip's own points at (W - ws_glass_in, gt); the sheet between them is a Coons surface
    E = {k: f.at(W-MATE['ws_glass_in'], gt) for k, f in F.items()}
    def cutc(P, a, c, n):
        z = unit(np.cross(c-a, n)); d = (P-a)@z; k = np.where(d[:-1]*d[1:] <= 0)[0]; k = k[0] if k[0] > len(P)//2 or len(k) == 1 else k[-1]; return k, P[k]+(P[k+1]-P[k])*d[k]/(d[k]-d[k+1])
    k1, bR = cutc(E['base'], Kb, kb, nb); k2, pB = cutc(E['pillar'], Kb, kb, nb); k3, pT = cutc(E['pillar'][::-1], Kt, kt, nt); k4, hR = cutc(E['header'], Kt, kt, nt)
    print('windscreen glass corners meet within', np.linalg.norm(bR-pB).round(2), np.linalg.norm(pT-hR).round(2)); cb, ct = (bR+pB)/2, (pT+hR)/2
    def snap(P, a, c, n=161, u=80.):
        P = smooth_resample(P, n); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return P+(a-P[0])*np.exp(-d/u)[:, None]+(c-P[-1])*np.exp(-(d[-1]-d)/u)[:, None]
    eb = E['base']; eb = snap(np.vstack([(bR*M), eb[len(eb)-1-k1:k1+1], bR]), cb*M, cb); eh = E['header'][k4+1:]; eh = eh[:len(eh)-k4-1]; eh = snap(np.vstack([hR, eh, hR*M])[::-1], ct*M, ct)
    pl = E['pillar'][k2+1:len(E['pillar'])-1-k3]; ep = snap(np.vstack([pB, pl, pT]), cb, ct)
    nu, nv = 81, 41; ui = np.linspace(0, 160, nu).round().astype(int); u = ui/160; vi = np.linspace(0, 160, nv).round().astype(int); v = vi/160
    B0, B1, L1 = eb[ui], eh[ui], ep[vi]; L0 = L1*M; U, Vv = np.meshgrid(u, v, indexing='ij'); U = U[..., None]; Vv = Vv[..., None]
    S = (1-Vv)*B0[:, None]+Vv*B1[:, None]+(1-U)*L0[None]+U*L1[None]-((1-U)*(1-Vv)*B0[0]+U*(1-Vv)*B0[-1]+(1-U)*Vv*B1[0]+U*Vv*B1[-1])
    S = fit_skin(S, src('glassF_a gls_window')[0], MATE['ws_lip'])
    face = b.Face.make_surface_from_array_of_points([V3(r) for r in S], tol=.02, min_deg=3, max_deg=5)
    glass = b.Solid.thicken(face, -MATE['glass'])
    if np.array(tuple(glass.center()))[2] > S[..., 2].mean()+3: glass = b.Solid.thicken(face, MATE['glass'])
    glass = glass if glass.volume > 0 else b.Solid(glass.wrapped.Reversed())
    # rubber: outer lips, glass groove following the fitted glass, measured cabin-side nose
    from scipy.ndimage import zoom; from scipy.spatial import cKDTree
    D = np.stack([zoom(S[..., i], 5, order=3, grid_mode=False) for i in range(3)], -1); ND = unit(np.cross(np.gradient(D, axis=0), np.gradient(D, axis=1))); ND = ND if ND[200, 100, 2] > 0 else -ND; D, ND = D.reshape(-1, 3), ND.reshape(-1, 3); tree = cKDTree(D)
    def level(f, w):
        n = np.full(len(f.O), gt)
        for _ in range(4): X = f.at(w, n); j = tree.query(X)[1]; n = n-((X-D[j])*ND[j]).sum(1)/(f.N*ND[j]).sum(1)
        i = np.arange(len(n)); i = np.clip(i, 6, len(n)-7); return fair(n[i][:, None], .05)[:, 0]          # hold the values beyond the mitres
    nose = dict(base=[(2.2, None), (1.6, -8.), (.5, -12.), (-5., -15.)], pillar=[(3.2, None), (5.5, -9.), (6.6, -12.2), (1.2, -17.)], header=[(2., None), (1., -9.), (-.7, -13.5), (-4.5, -16.)])
    def rub(k):
        f = F[k]; a_ = level(f, W); e_ = W-MATE['ws_glass_in']-.8; b_ = level(f, e_); c_ = level(f, W+nose[k][0][0])-MATE['glass']-.12; print('  seal', k, 'glass below lip line', a_[5:-5].min().round(1), a_[5:-5].max().round(1))
        q = [(W+a, np.minimum(n, c_-1.5) if n else c_) for a, n in nose[k]]; q[2] = (q[2][0], np.minimum(nose[k][2][1], q[1][1]-2.)); q[3] = (q[3][0], np.minimum(nose[k][3][1], q[2][1]-2.)); T = t[k]; back = -13. if k == 'pillar' else -11.; hi = np.maximum(-.55, a_+.7)
        return poly([(-T, -p), (g, -p), (g, 0.), (1., .35), (c0, .45), (c0, -.4), (c1, -.4), (c1, .45), (W-1.2, np.maximum(.2, hi+.4)), (W, hi), (W, a_+.12), (e_, b_+.12), (e_, b_-MATE['glass']-.12), q[0]])[:-1]+[[q[0], q[1], q[2]], [q[2], q[3]], [q[3], (0, back)], [(0, back), (-T, -p-3)], [(-T, -p-3), (-T, -p)]]
    R = {k: cutseg(k, loft(f, rub(k))) for k, f in F.items()}
    for k in R: print('  seal', k, R[k].is_valid, len(R[k].solids()), 'overlap with glass mm3', sum(x.volume for x in (R[k] & glass).solids()) if (R[k] & glass) else 0)
    rubber = fuse(R['base'], R['pillar'], R['pillar'].mirror(b.Plane.YZ), R['header']); ov = rubber.intersect(glass); print('seal solids', len(rubber.solids()), 'overlap with glass mm3', sum(x.volume for x in ov.solids()) if ov else 0)
    chs = isl('body_a chrome', 386); rs = join(isl('body_a rubber_smooth', 321), isl('body_a rubber_smooth', 229), isl('pillarTrim_a rubbertrim|pillartrim_a', 438))
    P = [Part('windscreen_trim_base', C['base'], 'chrome', None), Part('windscreen_trim_header', C['header'], 'chrome'), Part('windscreen_trim_pillar_left', C['pillar'], 'chrome')]
    zb = kb[2]+4
    P[0].src = select(chs, lambda c: c[2] < 634 and c[1] < -232); P[1].src = select(chs, lambda c: abs(c[0]) < 545 and c[1] > 0); P[2].src = select(chs, lambda c: c[0] > 0 and 645 < c[2] < 900)
    for q in P: q.note = 'Width, path and mitred corners measured from the source strip; solid section, crown height 1 mm from source sections.'
    P.append(mirror(P[2])); P.append(Part('windscreen_seal', rubber, 'rubber', rs, 'Outer lips and cabin-side outline measured; the grooves for glass and body flange are designed (not in source).'))
    P.append(Part('windscreen_glass', glass, 'glass', src('glassF_a gls_window'), 'Smooth surface fitted to the source glass, set 2.5 mm lower so the rubber lip laps over it; edge follows the measured seal; 4 mm is a guess.')); return P, S

# ------------------------------------------------------------------ side window
D_UP = unit(np.array([735-552., 0, 622-885.]))*-1; D_OUT = unit(np.array([D_UP[2], 0, -D_UP[0]])); C0 = np.array([645., 250, 750])      # glass axes: in-plane up, outward
class SideGlass:
    """smooth polynomial h(p, q) over the mean glass plane (p along y, q up), fitted to the outer skin of the source side glass"""
    EX = [(i, j) for i in range(6) for j in range(5) if i+j <= 5]
    def basis(g, p, q, dp=0, dq=0):
        f = lambda x, i, d: (x**i if d == 0 else (i*x**(i-1) if i else 0*x))
        return np.stack([f(p/430, i, dp)*f(q/170, j, dq) for i, j in g.EX], -1)
    def loc(g, X): X = np.asarray(X)-C0; return X[..., 1], X@D_UP, X@D_OUT
    def __init__(g, V):
        p, q, h = g.loc(V); A = g.basis(p, q); k = np.ones(len(V), bool)
        for it in range(8):
            g.c = np.linalg.lstsq(np.vstack([A[k], .03*np.diag([i+j > 2 for i, j in g.EX])]), np.r_[h[k], np.zeros(len(g.EX))], rcond=None)[0]; r = h-A@g.c; k = r > (np.median(r)-1. if it < 2 else -1.6)
        print('side glass fit:', k.sum(), 'outer vertices, rms/max', r[k].std().round(2), abs(r[k]).max().round(2), '| rest is the folded rim', r[~k].min().round(1), r[~k].max().round(1))
    def pt(g, p, q): p = np.asarray(p, float); q = np.asarray(q, float); return C0+p[..., None]*np.array([0, 1, 0])+q[..., None]*D_UP+(g.basis(p, q)@g.c)[..., None]*D_OUT
    def nrm(g, p, q): return unit(D_OUT-(g.basis(p, q, 1, 0)@g.c/430)[..., None]*np.array([0, 1, 0])-(g.basis(p, q, 0, 1)@g.c/170)[..., None]*D_UP)
    def level(g, f, w, off=0.):
        """n of the glass face (off mm along its normal) at offset w in every section of frame f"""
        n = np.zeros(len(f.O))
        for _ in range(6): p, q, h = g.loc(f.at(w, n)); n = n-(h-(g.basis(p, q)@g.c))/(f.N@D_OUT)
        return n+off/(f.N*g.nrm(p, q)).sum(1)
def pressed(f, P, th, r=.9):
    """pressed metal strip: P = visible corner points (w, n) per station from free edge to free edge, th = metal thickness on the hidden side, corners rounded r"""
    P = [np.stack([np.broadcast_to(x, len(f.O)) for x in p], 1).astype(float) for p in P]; E = [unit(P[i+1]-P[i]) for i in range(len(P)-1)]; M = [np.stack([e[:, 1], -e[:, 0]], 1) for e in E]      # hidden side = right of travel
    Q = [P[0]+th*M[0]]+[P[i]+th*(M[i-1]+M[i])/(1+(M[i-1]*M[i]).sum(1))[:, None] for i in range(1, len(P)-1)]+[P[-1]+th*M[-1]]; c = lambda a: (a[:, 0], a[:, 1]); prof = []; at = P[0]
    for i in range(1, len(P)-1): a, z = P[i]-r*E[i-1], P[i]+r*E[i]; prof += [[c(at), c(a)], [c(a), c((a+z)/4+P[i]/2), c(z)]]; at = z
    prof += [[c(at), c(P[-1])], [c(P[-1]), c(Q[-1])]]; at = Q[-1]
    for i in range(len(P)-2, 0, -1): prof.append([c(at), c(Q[i])]); at = Q[i]
    return loft(f, prof+[[c(at), c(Q[0])], [c(Q[0]), c(P[0])]])
def edge_in(f, C, s=.4):
    """a measured edge curve as smooth (w, n) per station of frame f"""
    d = cross_pts(f.O, f.T, C)-f.O; return fair((d*f.W).sum(1)[:, None], s)[:, 0], fair((d*f.N).sum(1)[:, None], s)[:, 0]

TRIM = 1.2       # metal thickness of the pressed strips
# Sections of the source rubber, read in planes square to the trim's free edge: (w, n), w = out of the opening, n = outward; 0,0 = the trim's free edge = outer skin of the source glass.
# Body side (door seal, pillar then roof), keyed by y along the car: nose top, nose, groove start, groove, groove end, two bottom points; then the end of the body flange it lies on.
BODY_Y = [-154, -91, -17, 91, 128, 160, 236, 379, 461, 548, 631]
BODY = np.array([[(-9.3,-9),(-10.7,-12.8),(-7.5,-20),(-5.4,-20.7),(-6.5,-23),(-3.2,-32.5),(1,-33.5),(8,-19.5)], [(-9.7,-9),(-11,-13),(-8,-19.5),(-5.8,-20),(-7,-22.5),(-2.5,-32),(1,-33),(8,-19.5)],
    [(-7.8,-10.7),(-9.3,-14.8),(-6.2,-20.8),(-4,-21.4),(-5,-23.5),(-1.4,-32),(2.6,-33),(9.3,-21)], [(-9.3,-9),(-10.5,-12.5),(-8,-17),(-6,-17.5),(-7,-20),(-4,-26),(0,-27),(8,-19.5)], [(-10.5,-9.8),(-12,-13.5),(-10,-18),(-7.5,-18.5),(-8.5,-20.5),(-6,-26),(-2,-27),(8.3,-19.5)],
    [(-10.6,-10.4),(-12,-14.5),(-10.2,-18.5),(-7.8,-19.2),(-8.8,-21.2),(-6.5,-26.2),(-3,-27),(9.5,-18.5)], [(-10.7,-11),(-12,-15.5),(-10.5,-19),(-8,-20),(-9,-22),(-7,-26.5),(-3.5,-27),(11,-17.5)], [(-9.7,-12.5),(-11,-17),(-9.8,-21),(-7.3,-21.5),(-8.5,-23.7),(-6.7,-28),(-3.5,-29),(11,-17.5)],
    [(-10,-13),(-11.2,-17.5),(-9.6,-21.3),(-7.2,-22),(-8.3,-24),(-6.4,-28.3),(-3.3,-29.3),(11,-17.7)], [(-10.5,-14.3),(-10.8,-18.8),(-9.5,-22.2),(-7,-22.9),(-8,-25),(-6.3,-28.9),(-3,-29.8),(11,-17.7)], [(-10.5,-14.3),(-10.8,-18.8),(-9.5,-22.2),(-7,-22.9),(-8,-25),(-6.3,-28.9),(-3,-29.8),(11,-17.7)]])
# Door side (cabin-side waist seal, belt then rear edge): crest, shoulder, two side points, foot
DOOR_Y = [-72, 171, 356, 444, 488, 527, 565, 606, 648]
DOOR = np.array([[(-8.3,1.3),(-10.7,-.4),(-12.4,-9.6),(-12.2,-10.6),(-10,-11.2)], [(-8.2,1.4),(-10.6,-.1),(-12.5,-8.8),(-12.4,-9.8),(-10.2,-10.4)], [(-8.2,1.3),(-10.2,-.3),(-10.8,-7.8),(-10.7,-8.7),(-8.3,-9.1)], [(-8.5,1.8),(-10.5,.2),(-10.8,-6.6),(-10.7,-7.8),(-7.6,-8.7)],
    [(-8,-.2),(-9.5,-2),(-7.6,-9),(-7,-10.8),(-3.3,-10.8)], [(-8.1,-1.2),(-9.5,-3.3),(-6.6,-11),(-5.7,-12),(-2,-11.5)], [(-8.5,-2),(-9.7,-4.2),(-6,-11.6),(-5.2,-12.4),(-1.7,-11.7)], [(-8.7,-2.2),(-9.9,-4.5),(-6.6,-12.6),(-5.7,-13.5),(-2.3,-13)], [(-7.8,-1.5),(-9.1,-3.7),(-6,-12),(-5.2,-12.8),(-1.8,-12.3)]])
# Pressed strips: visible corners between the free edge (0, 0) and the paint edge
DRIP = np.array([[(-2,5.9),(0,7.1)], [(-1.9,5.4),(.1,6.7)], [(-1.6,4.9),(.7,6.1)], [(-1.8,4.9),(.9,6.2)], [(-2.1,5.1),(.6,6.4)], [(-2.6,5.9),(0,7.3)], [(-3.2,6.8),(-.9,8.4)], [(-3.4,6.9),(-.9,8.5)], [(-3.3,6.8),(-.8,8.4)], [(-3.2,6.6),(-1,8.3)], [(-3.2,6.6),(-1,8.3)]])
SILL = np.array([[(3.8,6.1),(11.3,3.8)], [(4,6),(11.4,3.6)], [(4.1,5.9),(11.5,3.5)], [(3.9,6),(10.5,4.2)], [(3.5,6.2),(9.8,4.8)], [(3,6.5),(9.5,5.2)], [(2.6,6.6),(9,5.6)], [(2.4,6.5),(8.5,6.4)], [(2.1,6.4),(8,6.4)]])
OUTW = unit(np.array([.82, .02, .57]))
def rows(Y, tab, y, s):
    """table -> smooth per-station (w, n) arrays"""
    q = tab.reshape(len(Y), -1); v = np.stack([np.interp(y, Y, q[:, i]) for i in range(q.shape[1])], 1); k = np.hanning(2*s+3)[1:-1]; k /= k.sum(); v = np.stack([np.convolve(np.pad(c, s, 'edge'), k[:len(k)], 'same')[s:-s] for c in v.T], 1)
    return [(v[:, 2*i], v[:, 2*i+1]) for i in range(tab.shape[1])]
def edge_frame(P, n, s, ext):
    f = Frame.__new__(Frame); O = curve(P, n, s, ext); T = tangents(O); N = unit(OUTW-T*(T@OUTW)[:, None]); W = np.cross(N, T); W = W if ((O-[660, 250, 760])*W).sum(1).mean() > 0 else -W; f.O, f.T, f.W, f.N = O, T, W, N; return f
def big(s): return max(s.solids(), key=lambda q: q.volume)
def half(s, o, z): return big(s.split(b.Plane(origin=tuple(o), z_dir=tuple(z)), keep=b.Keep.TOP))          # the part on the +z side
def cross2(A, B_):
    """first crossing of two 2D polylines: (index in A, index in B, point)"""
    for i in range(len(A)-1):
        d, e = A[i+1]-A[i], B_[1:]-B_[:-1]; m = d[0]*e[:, 1]-d[1]*e[:, 0]; r = B_[:-1]-A[i]; m = np.where(abs(m) < 1e-12, 1e-12, m); t = (r[:, 0]*e[:, 1]-r[:, 1]*e[:, 0])/m; u = (r[:, 0]*d[1]-r[:, 1]*d[0])/m; k = np.where((t >= 0) & (t < 1) & (u >= 0) & (u < 1))[0]
        if len(k): return i, k[0], A[i]+d*t[k[0]]
    raise ValueError('edges do not cross')
def side():
    door = isl('doorLF_a chrome_satin', 96); L = boundary_loops(*door)[0]; k = np.argmin(np.linalg.norm(L-[756.1, -195, 617.4], axis=1)); L = np.roll(L, -k, axis=0)
    paint = L[:21]; j = np.argmin(np.linalg.norm(L-[581.2, 683.5, 878.5], axis=1)); lip = L[j:j+22][::-1]                         # NAMED CURVES: door paint edge, and the door trim's free edge (front to rear)
    dk = door[0]; corner = np.array([v for v in dk if np.linalg.norm(L-v, axis=1).min() > .3]); cx = corner[np.argsort(corner[:, 1]+.5*corner[:, 2])]
    drip = isl('body_a chrome', 107); DL = boundary_loops(*drip)[0]; i0 = np.argmin(np.linalg.norm(DL-[586, 750.3, 876.6], axis=1)); DL = np.roll(DL, -i0, axis=0); i1 = np.argmin(np.linalg.norm(DL-[751.8, -184.9, 627.2], axis=1)); T = DL[:i1+1]; U = DL[i1+1:]; U = U[U[:, 1] > -184]      # NAMED CURVE: U, the drip trim's free edge
    cx2 = np.array([v for v in drip[0] if np.linalg.norm(DL-v, axis=1).min() > .3]); cut = 160.5
    def seg(P, a): P = P[P[:, 1] > cut-3] if a else P[P[:, 1] < cut+3]; return P[np.argsort(P[:, 1])]
    g = SideGlass(islands(*src('glassLF_a gls_window'))[0][0]); M = MATE; t, d, cl = M['glass'], M['side_lip'], M['clear']
    # ---- section frames on the two trims' free edges
    fp, fr_, fd = edge_frame(seg(U, 0), 41, .3, 60), edge_frame(seg(U, 1), 41, .3, 60), edge_frame(lip, 81, .3, 40)
    # ---- glass outline in its own plane: a fixed distance past those edges
    def outline(x):
        q = [np.stack(g.loc(f.at(e+x, g.level(f, e+x)))[:2], 1) for f, e in ((fp, M['edge_top']), (fr_, M['edge_top']), (fd, M['edge_rear']))]; q[0] = q[0][4:]; q[1] = q[1][:]
        i, j, c1 = cross2(q[0], q[1]); a, r = q[0][:i+1], q[1][j+1:]; k, m, c2 = cross2(r, q[2]); r = r[:k+1]; e = q[2][:m+1][::-1]; return a, c1, r, c2, e
    qb = g.loc(np.array([735, 0, 623.]))[1]-M['belt_drop']
    def sheet(n0, n1, x, radius):
        a, c1, r, c2, e = outline(x); e = e[e[:, 1] > g.loc(np.array([722., 415, 624]))[1]-M['edge_rear']+3]                                 # rear edge down to the waist, then straight down
        dn = unit(a[0]-a[6]); foot = a[0]+dn*(a[0][1]-qb)/-dn[1]; a = np.vstack([a[0]+(foot-a[0])*np.array([[.66], [.33]]), a]); z2 = np.array([e[-1][0]-2, qb]); G = lambda q: b.Vector(*map(float, q))
        W2 = b.Wire([b.Spline(G(foot), *[G(q) for q in a], G(c1)), b.Spline(G(c1), *[G(q) for q in r], G(c2)), b.Spline(G(c2), *[G(q) for q in e]), b.Line(G(e[-1]), G(z2)), b.Line(G(z2), G(foot))])
        fc = b.Face(W2); vs = sorted(fc.vertices(), key=lambda v: min(np.hypot(v.X-c[0], v.Y-c[1]) for c in (c1, c2)))[:2]
        if radius: fc = fc.fillet_2d(radius, vs)
        pl_ = b.Plane(origin=tuple(C0-D_OUT*200), x_dir=(0, 1, 0), z_dir=tuple(D_OUT)); prism = b.extrude(pl_.from_local_coords(fc), 400, dir=tuple(D_OUT))
        P, Q = np.meshgrid(np.linspace(-520, 540, 33), np.linspace(-300, 260, 19), indexing='ij'); base = g.pt(P, Q); nn = g.nrm(P, Q); mk = lambda n: b.Face.make_surface_from_array_of_points([V3(x_) for x_ in base+nn*n], tol=.005, min_deg=3, max_deg=5)
        sl = b.Solid.thicken(mk(n1), n0-n1); c = np.array(tuple(sl.center())); p_, q_, _ = g.loc(c)
        if (c-g.pt(p_, q_))@D_OUT > n1+.5: sl = b.Solid.thicken(mk(n1), n1-n0)
        r_ = big(prism & sl); return r_ if r_.volume > 0 else b.Solid(r_.wrapped.Reversed())
    glass = sheet(-d-t, -d, 0., 6.); void = sheet(-d-t-cl, -d+cl, .4, 5.)
    # ---- channel on the body: measured door-seal section, with a slot for the glass and a lip over it that starts under the drip trim's edge
    def body_prof(f):
        A, B_, C, D, E_, F_, G, H = rows(BODY_Y, BODY, f.O[:, 1], 3); gn = lambda w: g.level(f, w, -d); fl = lambda n: H[0]-(n-H[1])*(H[0]-2.3)/(7.-H[1])-M['flange']; z = np.zeros(len(f.O))
        tip = (z-8.6, gn(-8.6)-t+.6); h2 = (H[0]-M['flange'], H[1]); h1 = (H[0]+1., H[1]-5.5)
        return [[(z-.05, z-.12), (z-1.2, gn(-1.2)+2.3), (z-3.5, gn(-3.5)+2.1), (z-7., gn(-7.)+.7)], [(z-7., gn(-7.)+.7), (z-7., gn(-7.)-.6)], [(z-7., gn(-7.)-.6), tip], [tip, A], [A, (.5*A[0]+.5*B_[0]-.5, .5*A[1]+.5*B_[1]), B_, (.5*B_[0]+.5*C[0]-.4, .5*B_[1]+.5*C[1]-.3), C], [C, D], [D, E_], [E_, (.5*E_[0]+.5*F_[0]-.5, .5*E_[1]+.5*F_[1]-.1), F_, G], [G, h1], [h1, h2], [h2, (fl(-.3), z-.12)], [(fl(-.3), z-.12), (z-.05, z-.12)]]
    kc = U[np.argmin(abs(U[:, 1]-cut))]; kt = T[np.argmin(abs(T[:, 1]-cut))]; tp, tr = fp.T[-6], fr_.T[5]; tp = tp*np.sign(tp[1]); tr = tr*np.sign(tr[1]); zm = unit(tp+tr)
    ch_p = half(loft(fp, body_prof(fp)), kc, -zm); ch_r = half(loft(fr_, body_prof(fr_)), kc, zm)
    ch_p = half(ch_p, (0, 0, 612.), (0, 0, 1)); ch_r = half(ch_r, (585, 700, 876), (0, -1, 0)); channel = [big(x.cut(void)) for x in (ch_p, ch_r)]
    # ---- on the door: cabin-side seal (measured) and outer lip, along the waist and up the rear edge; at the rear a web behind the glass edge joins them to a U
    A, B_, C, D, E_ = rows(DOOR_Y, DOOR, fd.O[:, 1], 3); z = np.zeros(len(fd.O)); gn = lambda w: g.level(fd, w, -d); e = M['edge_rear']
    side_ = [[(z-7.6, gn(-7.6)-t+.7), (A[0]-.7, np.minimum(A[1], gn(-8.7)-t+.3)), B_, ((B_[0]+C[0])/2-.3, (B_[1]+C[1])/2), C, D, E_]]; first = side_[0][0]; ic = int(np.argmin(abs(fd.O[:, 1]-487)))       # the glass edge is behind the trim from here on
    inner = loft(fd, side_+[[E_, (z+4., E_[1])], [(z+4., E_[1]), (z+4., gn(4.)-t+.7)], [(z+4., gn(4.)-t+.7), first]], range(ic+1))
    rear = loft(fd, side_+[[E_, (z+e+4, E_[1])], [(z+e+4, E_[1]), (z+e+4, gn(e+4)-.3)], [(z+e+4, gn(e+4)-.3), (z+e+.2, gn(e)-.3)], [(z+e+.2, gn(e)-.3), (z+e+.2, gn(e)-t+.6)], [(z+e+.2, gn(e)-t+.6), first]], range(ic, len(fd.O)))
    lipo = [(z-.1, z-.14), (z-1.2, gn(-1.2)+1.9), (z-3., gn(-3.)+1.5), (z-5.5, gn(-5.5)+.6)]
    outer = loft(fd, [lipo, [lipo[-1], (z-5.5, gn(-5.5)-.6)], [(z-5.5, gn(-5.5)-.6), (z+e, gn(e)-.6)], [(z+e, gn(e)-.6), (z+e, z+2.4)], [(z+e, z+2.4), (z+4.9, z+3.2)], [(z+4.9, z+3.2), (z+1.2, z-.8)], [(z+1.2, z-.8), (z-.1, z-.14)]])
    k0 = np.argmin(abs(fp.O[:, 2]-628)); keep = lambda x: half(half(x, (585, 684, 872), -unit(np.array([0, 1., .25]))), fp.O[k0]+3*fp.W[k0], -fp.W[k0])          # both ends stop inside the body channel
    ds = []
    for x in (outer, inner, rear):
        x = keep(big(x.cut(void)))
        for o in (ch_p, ch_r): x = big(x.cut(o))
        ds.append(x)
    seal = isl('doorSill_a rubber_smooth', 394) if any(len(i[0]) == 394 for i in islands(*src('doorSill_a rubber_smooth')) if i[0][:, 0].max() > 1) else isl('doorSill_a rubber_smooth', 393)
    # ---- chrome
    b1, b2 = rows(DOOR_Y, SILL, fd.O[:, 1], 3); pe = edge_in(fd, curve(paint, 200, .3, 45)); trim = pressed(fd, [(z, z), b1, b2, (np.maximum(pe[0], b2[0]+.15), np.minimum(pe[1], b2[1]-.8))], TRIM)
    full = loft(fd, poly([(z, z), b1, b2, (np.maximum(pe[0], b2[0]+.15), np.minimum(pe[1], b2[1]-.8))]))
    for i, mid in ((0, 1), (-1, -1)):          # both ends run from the paint corner to the lip corner and are closed by a cap
        o, q = paint[i], lip[i]; zc = unit(np.cross(q-o, OUTW)); zc = zc if (lip[10]-o)@zc > 0 else -zc; cap = half(half(full, o, zc), o+zc*TRIM, -zc); trim = fuse(half(trim, o, zc), cap); ds[0] = half(ds[0], o+zc*(TRIM+.1), zc)
    def drip_strip(f, a): b1, b2 = rows(BODY_Y, DRIP, f.O[:, 1], 3); pe = edge_in(f, curve(seg(T, a), 200, .3, 80)); return pressed(f, [(0*pe[0], 0*pe[0]), b1, b2, (np.maximum(pe[0], b2[0]+1.2), pe[1])], TRIM)
    d1 = half(half(drip_strip(fp, 0), kt, -zm), (748, -181, 628), unit(np.array([0, .3, 1.]))); d2 = half(half(drip_strip(fr_, 1), kt, zm), (585, 748, 876), (0, -1, 0))
    N1 = 'Cabin-side outline, nose and centre groove measured from the source door seal; the glass slot (0.3 mm clearance each face) and the lip over the glass are designed.'
    return [Part('door_window_trim_left', trim, 'satin', door, 'Rows measured: paint edge, outer corner, free lip. 1.2 mm metal is a guess.'),
         Part('window_drip_trim_pillar_left', d1, 'chrome', select(drip, lambda c: c[1] < 155), 'Rows measured; 1.2 mm metal is a guess.'), Part('window_drip_trim_roof_left', d2, 'chrome', select(drip, lambda c: c[1] > 165), 'Rows measured; 1.2 mm metal is a guess.'),
         Part('window_channel_pillar_left', channel[0], 'rubber', select(seal, lambda c: c[2] > 612 and c[1] < 150), N1), Part('window_channel_roof_left', channel[1], 'rubber', select(seal, lambda c: c[2] > 855 and 170 < c[1] < 690), N1),
         Part('window_seal_outer_left', ds[0], 'rubber', None, 'Not in source: lip between door trim and glass along waist and rear edge.', True), Part('window_seal_waist_inner_left', ds[1], 'rubber', select(isl('doorCardLF_a rubbertrim', 120), lambda c: c[1] < 487), 'Cabin-side section and path measured; the face against the glass is designed.'),
         Part('window_channel_rear_left', ds[2], 'rubber', select(isl('doorCardLF_a rubbertrim', 120), lambda c: c[1] > 487), 'Cabin-side section and path measured; the web behind the glass edge, which makes it a U with the outer lip, is designed.'),
         Part('side_glass_left', glass, 'glass', src('glassLF_a gls_window'), 'Smooth surface fitted to the source glass, set 2 mm inward for the outer rubber lip; runs 1 mm past the drip trim edge, 8 mm behind the door trim, 60 mm below the waist; 4 mm is a guess.')]

# ------------------------------------------------------------------ door hardware
def hardware():
    P = []
    for i, (V, F) in enumerate(sorted([x for x in islands(*src('doorLF_a blkplastic_mgl')) if x[0][:, 0].max() > 1], key=lambda x: x[0][:, 2].mean())):
        # plan outline is star-shaped about the hidden rear inner corner: farthest vertex per direction
        c = V[np.argmax(V[:, 1]*1.5-V[:, 0]), :2]; q = V[:, :2]-c; z0, z1 = V[:, 2].min(), V[:, 2].max()
        a = np.degrees(np.arctan2(q[:, 0], -q[:, 1])); r = np.linalg.norm(q, axis=1); keep = []
        for ang in np.unique(a.round(0)):
            m = np.where(abs(a-ang) <= .8)[0]; k = m[np.argmax(r[m])]
            if k not in keep: keep.append(k)
        E = V[keep][:, :2]; E = E[np.argsort(a[keep])]; E = E[np.linalg.norm(E-c, axis=1) > 8]
        jr = np.argmax(E[:, 0]*.2+E[:, 1]*(E[:, 0] > E[:, 0].max()-6)); hid = E[jr]; front = E[np.argmin(E[:, 1])]                      # hidden rear outer corner; inboard front tip
        E = E[(E[:, 1] < hid[1]-3) & (E[:, 1] >= front[1])]; n1 = E[E[:, 1] <= front[1]+5.]; a0 = n1[np.argmax(n1[:, 0])]; sp = smooth_resample(np.vstack([a0[None], E[E[:, 1] > front[1]+5.6]]), 11, .25)
        X = lambda p: (float(p[0]), float(p[1]), 0); w = [b.Line(X(c), X(front)), b.Line(X(front), X(sp[0])), b.Spline(*[b.Vector(*X(x)) for x in sp]), b.Line(X(sp[-1]), X(hid)), b.Line(X(hid), X(c))]
        s = b.extrude(b.Face(b.Wire(w)), z1-z0, dir=(0, 0, 1)).moved(b.Location((0, 0, z0))); s = s.solids()[0]
        s = soften(s, lambda s: [e for e in s.edges() if abs((e @ 0).Z-(e @ 1).Z) < .01 and (e @ .5).Y < c[1]-3 and (e @ .5).X > c[0]+3], (.6, .5, .4, .3))
        P.append(Part(f'door_louvre_{i+1}_left', s, 'black', (V, F), 'Plan outline and 1.5 mm thickness measured.'))
    # handle lever: plan outline measured, flat plate lying in a slightly sloped plane
    V, F = isl('doorLF_a chrome_satin', 98); top = np.linalg.lstsq(np.c_[V[:, 1], np.ones(len(V))], V[:, 2], rcond=None)[0]; th = 2*np.abs(V[:, 2]-np.c_[V[:, 1], np.ones(len(V))]@top).mean()
    o = [(735, 513.), (739.6, 513.)]; outer = [(766.2, 527.6), (770.2, 532.0), (771.6, 536.5), (773.3, 547.7), (775.4, 560), (777.9, 572), (781.5, 583.8), (785.9, 594.0), (791.5, 601.2)]
    W = b.Wire([b.Line((739.6, 513, 0), (766.2, 527.6, 0)), b.Spline(*[b.Vector(*x, 0) for x in outer]), b.Spline(b.Vector(791.5, 601.2, 0), b.Vector(794.6, 604.6, 0), b.Vector(795.2, 608.5, 0)), b.Line((795.2, 608.5, 0), (793.8, 633.6, 0)), b.Line((793.8, 633.6, 0), (737.2, 633.6, 0)), b.Line((737.2, 633.6, 0), (737.3, 616.8, 0)),
                b.Spline(b.Vector(737.3, 616.8, 0), b.Vector(751.5, 613.9, 0), b.Vector(757.8, 609.6, 0), b.Vector(761, 603, 0)), b.Line((761, 603, 0), (759.1, 546.7, 0)), b.Spline(b.Vector(759.1, 546.7, 0), b.Vector(757.1, 543.2, 0), b.Vector(755, 542.2, 0)), b.Line((755, 542.2, 0), (738.3, 540.5, 0)), b.Line((738.3, 540.5, 0), (739.6, 513, 0))])
    lever = b.extrude(b.Face(W), th, dir=(0, 0, 1)).solids()[0]
    lever = soften(lever, lambda s: [e for e in s.edges() if abs((e @ 0).Z-(e @ 1).Z) < .01 and (e @ .5).X > 745], (.6, .5, .4, .3))
    lever = lever.moved(b.Location(b.Plane(origin=(0, 573, 573*top[0]+top[1]-th/2), x_dir=(1, 0, 0), z_dir=tuple(unit(np.array([0, -top[0], 1])))))*b.Location((0, -573, 0)))
    feet = []
    for y0, y1, z0, z1 in ((521.6, 537.4, 631.6, 640.6), (616.6, 632.4, 633.8, 642.8)): feet.append(soften(b.Box(8, y1-y0, z1-z0).solids()[0], lambda s: s.edges(), (1.2, .8)).moved(b.Location((742.6, (y0+y1)/2, (z0+z1)/2))))
    fs = [x for x in islands(*src('doorLF_a chrome_satin')) if len(x[0]) == 12 and x[0][:, 0].max() > 1]
    P.append(Part('door_handle_left', fuse(lever, *feet), 'satin', join((V, F), *fs), 'Lever outline, slope and thickness measured; end feet squared up from two 12-vertex blocks.'))
    # lock: plate and button on the measured keyhole axis
    V, F = isl('doorLF_a chrome_satin', 256); K = [k for k in islands(*src('doorLF_a keyhole_001')) if k[0][:, 0].max() > 1][0][0]; c = K.mean(0); n = np.linalg.svd(K-c)[2][2]; n = n*np.sign(n[0])
    q = (V-c); h = q@n; pb = q[h < -9.3]; pb = pb-np.outer(pb@n, n); best = min(np.linspace(0, np.pi, 361), key=lambda a: np.ptp(pb@(np.cos(a)*unit(np.cross([0, 1, 0], n))+np.sin(a)*np.array([0, 1., 0]))) if abs(n[1]) < .1 else 0)
    xd = np.cos(best)*unit(np.cross([0, 1, 0], n))+np.sin(best)*np.array([0, 1., 0]); xd = unit(xd-n*(xd@n)); yd = np.cross(n, xd); Q = np.c_[q@xd, q@yd, h]
    pl, bt = Q[h < -9.3], Q[h > -1.05]; fl = lambda A: (np.ptp(A[:, 0]), np.ptp(A[:, 1]), (A[:, 0].max()+A[:, 0].min())/2, (A[:, 1].max()+A[:, 1].min())/2); (w1, l1, x1, y1), (w2, l2, x2, y2) = fl(pl), fl(bt); print('lock plate', np.round(fl(pl), 1), 'button', np.round(fl(bt), 1), 'r keyhole', np.linalg.norm(K-c, axis=1).mean().round(2))
    plate = b.extrude(b.Pos(float(x1), float(y1), float(h.min())-1)*b.RectangleRounded(float(w1), float(l1), 5.), float(-9.1-h.min()+1)); plate = plate.fillet(.6, plate.faces().sort_by(b.Axis.Z)[-1].edges())
    btn = b.extrude(b.Pos(float(x2), float(y2), -9.6)*b.RectangleRounded(float(w2), float(l2), 4.), 9.6, taper=1.5); btn = btn.fillet(1., btn.faces().sort_by(b.Axis.Z)[-1].edges()); r = np.linalg.norm(K-c, axis=1).mean()
    recess = b.Pos(0, 0, 0)*b.Cylinder(float(r), 2.72); loc = b.Location(b.Plane(origin=tuple(c), x_dir=tuple(xd), z_dir=tuple(n)))
    body = (plate+btn-recess).solids()[0]; P.append(Part('door_lock_button_left', body.moved(loc), 'satin', (V, F), 'Plate and button size, tilt and keyhole diameter measured.'))
    barrel = b.Pos(0, 0, -.85)*b.Cylinder(float(r)-.05, 1.)-b.Pos(0, 0, -.3)*b.Box(1.5, 8., 2.)
    P.append(Part('door_lock_barrel_left', barrel.solids()[0].moved(loc), 'steel', None, 'Diameter measured; the key slot is a guess.', True)); return P

# ------------------------------------------------------------------ wipers
class Bar:
    """a long thin source piece measured by slicing it square to its axis: smooth width and height limits per station in its own (T, W, N) axes"""
    def __init__(k, VF, up, n=15, stiff=.35, end=.4, rng=None):
        import trimesh; V, F = VF; k.c = V.mean(0); k.T = np.linalg.svd(V-k.c)[2][0]; k.T = k.T*np.sign(k.T@[1, .4, 0]); up = unit(up-k.T*(up@k.T)); sd = np.cross(up, k.T); m = trimesh.Trimesh(V, tris(F), process=False); s = (V-k.c)@k.T; k.lo, k.hi = rng or (s.min(), s.max())
        cut = lambda x: trimesh.intersections.mesh_plane(m, k.T, k.c+k.T*x).reshape(-1, 3)-k.c; k.s = np.linspace(k.lo+end, k.hi-end, n); Q = [cut(x) for x in k.s]
        def size(a, q): c_, s_ = np.cos(a), np.sin(a); x, y = q@sd, q@up; return np.ptp(x*c_+y*s_)*np.ptp(y*c_-x*s_)
        A = np.radians(np.arange(-35, 36, 1.)); r = np.median([A[np.argmin([size(a, q) for a in A])] for q in Q if len(q) > 5]); k.roll = r; k.W = sd*np.cos(r)+up*np.sin(r); k.N = up*np.cos(r)-sd*np.sin(r)
        L = np.array([[(q@k.W).min(), (q@k.W).max(), (q@k.N).min(), (q@k.N).max()] for q in Q]); k.raw = L; k.L = fair(L, stiff, 3) if stiff else L
    def at(k, s): return np.stack([np.interp(s, k.s, k.L[:, i]) for i in range(4)], -1)
    def frame(k, s=None):
        s = np.r_[k.lo, k.s[1:-1], k.hi] if s is None else s; f = Frame.__new__(Frame); f.O = k.c+np.outer(s, k.T); f.T = np.tile(k.T, (len(s), 1)); f.W = np.tile(k.W, (len(s), 1)); f.N = np.tile(k.N, (len(s), 1)); return f, s
    def solid(k, r=.9, s=None, grow=(0, 0, 0, 0)):
        """box section with rounded top edges"""
        f, s = k.frame(s); a, z, l, h = (k.at(s)+np.array(grow)).T; h = np.maximum(h, l+.4); r = np.minimum(r, .4*np.minimum(h-l, z-a)); c = r*.3
        return loft(f, [[(a, l), (z, l)], [(z, l), (z, h-r)], [(z, h-r), (z-c, h-c), (z-r, h)], [(z-r, h), (a+r, h)], [(a+r, h), (a+c, h-c), (a, h-r)], [(a, h-r), (a, l)]])
    def plane(k, s, h, z=1): return b.Plane(origin=tuple(k.c+k.T*s+k.W*k.at(s)[:2].mean()+k.N*h), x_dir=tuple(k.T), z_dir=tuple(k.N*z))
def wipers(screen):
    """arm, blade and grommet of both wipers, each measured from its own source piece (the pair is not mirrored: both park toward the car's right)"""
    P = []; q = [tess(x, .05, .1) for x in screen]; n = np.cumsum([0]+[len(v) for v, _ in q]); gV = np.vstack([v for v, _ in q]); gT = np.vstack([t+i for (_, t), i in zip(q, n)]); from mathutils.bvhtree import BVHTree; bvh = BVHTree.FromPolygons([tuple(v) for v in gV], [tuple(map(int, t)) for t in gT])
    for S, side_ in (('L', 'left'), ('R', 'right')):
        arm = sorted(islands(*src(f'wiper{S}_a chrome_polishedsatin')), key=lambda i: -len(i[0])); gro = islands(*src(f'wiper{S}_a rubber_smooth'))[0]; bl = sorted(islands(*src(f'wiperBlade{S}_a chrome_polishedsatin')), key=lambda i: -len(i[0])); rub = islands(*src(f'wiperBlade{S}_a rubber_smooth'))[0]
        up = np.array([rub[0][:, 0].mean()/2200, -.42, .9]); up = unit(up)
        # ---- blade rubber: measured path and size; section with neck and wiping edge that reaches our glass
        def probe(R): f, s = R.frame(); a, z, l, h = R.at(s).T; O = f.at((a+z)/2, h); return f, s, a, z, l, h, np.array([bvh.ray_cast(tuple(o), tuple(-R.N))[3] or 99. for o in O])
        # the source blade hovers 3-11 mm over the source glass: lower it by a smooth parabola until it touches, and the arm with it (nothing at the hub, the full drop at the hook)
        R = Bar(rub, up, 17); f, s, a, z, l, h, reach = probe(R); gap = reach-(h-l); print('wiper', S, 'roll', np.degrees(R.roll).round(1), 'gap under source rubber', gap.round(1).tolist()); dp = np.polyfit(s, np.clip(gap-1.2, 0, 9.), 2); D0, N0, T0, s0 = R.c, R.N, R.T, (gro[0].mean(0)-R.c)@R.T
        drop = lambda VF: (VF[0]-np.maximum(np.polyval(dp, (VF[0]-D0)@T0), 0)[:, None]*N0, VF[1]); low_ = lambda VF: (VF[0]-(np.clip(1-((VF[0]-D0)@T0)/s0, 0, 1.05)*np.polyval(dp, 0))[:, None]*N0, VF[1]); so = [arm, bl, rub]
        rub = drop(rub); bl = [low_(q) if i == 1 else drop(q) for i, q in enumerate(bl)]; arm = [low_(q) if i in (0, 3) else q for i, q in enumerate(arm)]
        R = Bar(rub, up, 17); f, s, a, z, l, h, reach = probe(R); m = (a+z)/2; w = (z-a)/2; tall = h-l; print('   after lowering', (reach-tall).round(1).tolist()); reach = fair(np.where(reach-tall > 4.5, tall+1., np.maximum(reach, 6.4))[:, None], .3)[:, 0]          # a tip that lies over the seal keeps its height
        e = h-reach+.03; n1 = h-3.4; sh = h-4.6
        rb = loft(f, poly([(m-w+.6, h), (m-w, h-.6), (m-w, n1), (m-.8, n1), (m-.8, sh), (m-2., sh-.5), (m-2., sh-1.1), (m-.45, e), (m+.45, e), (m+2., sh-1.1), (m+2., sh-.5), (m+.8, sh), (m+.8, n1), (m+w, n1), (m+w, h-.6), (m+w-.6, h)]))
        # ---- blade frame: main bridge with its slots, two levers, two links
        M_ = Bar(bl[0], up, 25, .25); fr_ = M_.solid(1.)
        for q in boundary_loops(*bl[0]):
            d = q-M_.c; x = d@M_.T; y = d@M_.W
            if 10 < np.ptp(x) < 30: hh = M_.at(x.mean())[3]; mid = (M_.at(x.mean())[0]+M_.at(x.mean())[1])/2; fr_ = fr_.cut(b.Box(float(np.ptp(x))-.6, 3.6, 8).moved(b.Location(b.Plane(origin=tuple(M_.c+M_.T*x.mean()+M_.W*mid+M_.N*hh), x_dir=tuple(M_.T), z_dir=tuple(M_.N)))))
        print('   rubber', rb.is_valid, rb.volume); fr_ = big(fr_); lv = [Bar(q, up, 13, .2).solid(.7) for q in bl[2:6]]; print('   frame pieces', [(x.is_valid, round(x.volume)) for x in [fr_]+lv])
        for x in lv: fr_ = fuse(fr_, x); print('     ', type(fr_).__name__, fr_.is_valid, round(fr_.volume))
        fr_ = big(fr_.cut(R.solid(.5, np.r_[R.lo-3, s[1:-1], R.hi+3], (-.03, .03, 0, .03))))
        # ---- arm: pressed channel, flat rod, hook over the bridge
        C = Bar(arm[0], up, 21, .3, 9.); hub = 1 if (gro[0].mean(0)-C.c)@C.T > 0 else -1; end = C.hi if hub > 0 else C.lo; top = ((arm[0][0]-C.c)@C.N); se = (arm[0][0]-C.c)@C.T*hub; near = se > abs(end)-45; hi_ = (C.at(se*hub)[:, 3]-top < 1.8) & near; topend = se[hi_].max()
        ch = C.solid(1.4); far = np.linspace(abs(end)-42, abs(end)+4, 7); far = far*hub if hub > 0 else (far*hub)[::-1]
        ch = big(ch.cut(C.solid(.8, far, (1.1, -1.1, -4, -1.1)))); op = np.linspace(min(topend, abs(end)-4), abs(end)+4, 4)*hub; ch = big(ch.cut(C.solid(.3, np.sort(op), (1.1, -1.1, 3, 4))))
        # the rod's ends run on inside the channel and the hook
        rod = Bar(arm[3], up, 9, .1); hook = Bar(bl[1], up, 9, .15, 2.5); rs = np.r_[rod.lo-6, rod.s, rod.hi+6]; slim = np.zeros((len(rs), 4)); slim[0 if hub > 0 else -1] = (.7, -.7, .4, -.4); rod_ = rod.solid(.35, rs, slim); hk = hook.solid(1., None, (-.3, .3, 0, .3)); hk = big(hk.cut(M_.solid(1., None, (-.03, .03, 0, .03)))); print('   arm pieces', [(x.is_valid, round(x.volume)) for x in (ch, rod_, hk)]); am = fuse(ch, rod_, hk); print('     ', type(am).__name__, am.is_valid, round(am.volume), len(am.solids()))
        # ---- hub: spindle axis from the source's two rings
        L = boundary_loops(*arm[2]); c = sorted([q.mean(0) for q in L], key=lambda q: q[2]); ax = unit(c[1]-c[0]); r = .5*np.linalg.norm(L[0]-L[0].mean(0), axis=1).mean()+.5*np.linalg.norm(L[1]-L[1].mean(0), axis=1).mean(); at = lambda h_: b.Location(b.Plane(origin=tuple(c[0]+ax*h_), z_dir=tuple(ax)))
        H = Bar(arm[1], up, 15, .5); H.hubend = H.hi if hub > 0 else H.lo; i = np.argsort(abs(H.s-H.hubend)); full = H.L[i[3:9]].mean(0); H.L[i[:3], :2] = H.L[i[3], :2]; H.L[i[:2], 2:] = H.L[i[2], 2:]
        hs = np.sort(np.r_[H.s, H.hubend, H.lo if hub > 0 else H.hi]); hd = H.solid(1.2, hs); wd = H.L[i[3]]; rad = float(wd[1]-wd[0])/2; cen = H.c+H.T*(H.hubend-hub*rad)+H.W*float(wd[0]+wd[1])/2
        plan = b.extrude(b.Plane(origin=tuple(cen-H.N*60), x_dir=tuple(H.T*-hub), z_dir=tuple(H.N))*(b.Circle(rad)+b.Pos(50, 0)*b.Rectangle(100, rad*2+6)), 120); hd = big(hd & plan)
        hd = fuse(hd, b.Cylinder(r, 9.).solids()[0].moved(at(1.7))); hd = big(hd.cut(ch) if hd.intersect(ch) else hd)
        low = [q for q in boundary_loops(*gro) if len(q) > 12][0]; lc = low.mean(0); lr = np.linalg.norm((low-lc)[:, :2], axis=1).mean()
        ring = lambda o, z_, r_: b.Wire(b.Plane(origin=tuple(o), z_dir=tuple(z_), x_dir=tuple(unit(np.cross([0, 1, 0], z_))))*b.Edge.make_circle(float(r_)))
        cone = b.Solid.loft([ring(lc, [0, 0, 1.], lr), ring(c[0]-ax*2.6, ax, 8.3)], ruled=True); col = b.Cylinder(8.5, 5.6).solids()[0].moved(at(.2)); gr = fuse(cone, col).cut(b.Cylinder(r+.05, 60).moved(at(28.-2.8))); gr = half(big(gr), (0, 0, 613.), (0, 0, 1)); gr = soften(gr, lambda q: [x for x in q.edges() if x.geom_type == b.GeomType.CIRCLE and abs(x.radius-8.5) < .01 and (np.array(tuple(x.arc_center))-c[0])@ax > 1], (.8, .5)); hd = big(hd.cut(gr)) if hd.intersect(gr) else hd
        nt = 'Measured from the source part by slicing: '
        P += [Part(f'wiper_grommet_{side_}', gr, 'rubber', gro, nt+'cone, collar and tilt.'), Part(f'wiper_arm_head_{side_}', hd, 'satin', join(arm[1], arm[2]), nt+'head, spindle axis and diameter.'), Part(f'wiper_arm_{side_}', am, 'satin', join(so[0][0], so[0][3], so[1][1]), nt+'pressed channel, rod and hook; about 1 mm wall is a guess. Tilted down with the blade.'),
              Part(f'wiper_blade_frame_{side_}', fr_, 'satin', join(so[1][0], *so[1][2:6]), nt+'bridge with eight slots, two levers, two links. Lowered up to 9 mm so the blade touches the glass (the source blade hovers).'), Part(f'wiper_blade_rubber_{side_}', rb, 'rubber', so[2], nt+'path, width and height; the neck and wiping edge are designed, the edge touches our glass.')]
    return P
def jets():
    """washer jets: turned part, radii and heights measured"""
    V, F = isl('body_a chrome', 61); lo = V[np.argsort(V[:, 2])]; o = lo[:12].mean(0); ax = unit(lo[-1]-o); h = (V-o)@ax; r = np.linalg.norm((V-o)-np.outer(h, ax), axis=1); g = lambda a, z: (float(np.median(r[(h > a) & (h < z)])), float(np.median(h[(h > a) & (h < z)]))); r0 = g(-2, 1.4)[0]; r1, h1 = g(1.4, 6); r2, h2 = g(7, 11.5); r3, h3 = g(11.5, 14); ht = float(h.max()); X = lambda a, z: b.Vector(a, 0, z)
    w = b.Wire([b.Line(X(0, -2), X(r0, -2)), b.Line(X(r0, -2), X(r0, 0)), b.Spline(X(r0, 0), X((r0+r1)/2-.4, h1*.5), X(r1, h1)), b.Line(X(r1, h1), X(r2, h2)), b.Spline(X(r2, h2), X(r2*.707, h2+(ht-h2)*.707), X(0, ht), tangents=[b.Vector(0, 0, 1), b.Vector(-1, 0, 0)]), b.Line(X(0, ht), X(0, -2))]); print('washer jet radii', np.round([r0, r1, r2, r3], 1), 'heights', np.round([h1, h2, h3, ht], 1))
    s = b.revolve(b.Face(w), b.Axis.Z, 360).solids()[0].moved(b.Location(b.Plane(origin=tuple(o), z_dir=tuple(ax)))); p = Part('washer_jet_left', s if s.volume > 0 else b.Solid(s.wrapped.Reversed()), 'chrome', (V, F), 'Radii, heights and tilt measured (these were taken for wiper spindles before).'); return [p, mirror(p)]

def build():
    import time; t = time.time(); ws, S = windscreen(); print('ws', time.time()-t); a = side(); print('side', time.time()-t); L = a+hardware(); print('hw', time.time()-t); return ws+L+[mirror(p) for p in L]+wipers([p.shape for p in ws])+jets()
if __name__ == '__main__':
    P = build(); run_group('windows', P, bop='fast' not in sys.argv)
