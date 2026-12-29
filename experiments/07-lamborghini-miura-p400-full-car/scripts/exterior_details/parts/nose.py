"""Nose group: bonnet vent grilles, mouth frame, diamond meshes, mouth lamps, side markers, badge.   python3 parts/nose.py [quick]
Everything is measured from the source mesh here, then drawn as plain CAD. Change MATE and rerun to follow new panel openings."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import *
import build123d as b, trimesh, bpy   # bpy first: common.dist needs its mathutils
from scipy.interpolate import LSQUnivariateSpline, make_interp_spline
V3 = lambda p: b.Vector(*map(float, p))
MATE = dict(
 lip_overlap = 3.0,   # mouth frame: top flange runs on this far behind the bonnet's lower edge (hidden)
 lip_gap     = 0.0,   # ... and sits this far below that edge
 frame_wall  = 2.5,   # mouth frame sheet thickness
 foot_sink   = 0.4,   # uprights sink this far into the chin lip
 mesh_rim    = 3.0,   # solid border round the diamond meshes, hidden behind the frame / slot edges
 pocket_collar = 12.0, pocket_flange = 11.0,   # round lamp pocket: how far its wall runs on behind the lip, and how far the flange reaches out
 marker_sink = 4.0,   # side marker base runs this far under the wing skin
 badge_sink  = 1.0)   # badge body runs this far under the bonnet skin

def tm(VF): return trimesh.Trimesh(VF[0], tris(VF[1]), process=False)
def cut(m, o, n): return trimesh.intersections.mesh_plane(m, n, o)
def isect(p, d, q, e): t = np.linalg.solve(np.c_[d, -e], q-p); return p+t[0]*d
def rounded(pts, radii):
    """closed planar wire through pts (3D) with corner radii (0 = sharp)"""
    E, n, ends = [], len(pts), []
    for i in range(n):
        p, r = pts[i], radii[i]; a = pts[i-1]-p; c = pts[(i+1) % n]-p; a /= np.linalg.norm(a); c /= np.linalg.norm(c)
        if r == 0: ends.append((p, p, None)); continue
        h = np.arccos(np.clip(a@c, -1, 1))/2; k = r/np.tan(h); bis = (a+c)/np.linalg.norm(a+c); ctr = p+bis*r/np.sin(h); ends.append((p+a*k, p+c*k, ctr-bis*r))
    for i in range(n):
        p, q, m = ends[i]
        if m is not None: E.append(b.ThreePointArc(V3(p), V3(m), V3(q)))
        E.append(b.Line(V3(q), V3(ends[(i+1) % n][0])))
    return b.Wire(E)
def fair(s, v, knots, even=True):
    """smooth 1D fit of a measured section value along the part (even = mirror symmetric about s = 0)"""
    s, v = np.asarray(s, float), np.asarray(v, float)
    if even: s, v = np.r_[-s[::-1], s], np.r_[v[::-1], v]; knots = np.r_[-np.array(knots)[::-1], knots]
    return LSQUnivariateSpline(s, v, knots, k=3)

# ---------------------------------------------------------------- bonnet vent grille
def vent():
    I = [t for t in islands(*src('hoodVent_a metalpainted_001')) if 0 < t[0][:, 0].mean() < 430]
    S = sorted([t for t in I if np.ptp(t[0][:, 1]) > 150], key=lambda t: t[0][:, 0].mean())
    x = np.array([t[0][:, 0].mean() for t in S]); yf = np.array([t[0][:, 1].min() for t in S])
    pitch = np.polyfit(np.arange(27), x, 1); front = np.polyfit(x, yf, 2); X = np.polyval(pitch, np.arange(27)); w = 2.9
    print('vent: 27 slats, pitch %.2f, largest shift from the game position %.2f mm' % (pitch[0], abs(X-x).max()))
    def slat(x0, notch):
        f = np.polyval(front, x0)+1685.0     # the front end follows the opening's front edge; the rear end is common
        P = [(-1683.2+f, 517.7), (-1685+f, 527.3), (-1684.2+f, 530.2), (-1682.2+f, 531.6), (-1642+f, 541.7), (-1639.7+f, 539.4), (-1637.3+f, 537.9), (-1635+f, 537.7)]
        p = lambda i: (x0-w/2, *P[i])
        q = lambda y, z: (x0-w/2, y, z)
        E = [b.Line(p(0), p(1)), b.ThreePointArc(p(1), p(2), p(3)), b.Line(p(3), p(4)), b.ThreePointArc(p(4), p(6), p(7))]
        top = lambda y: np.interp(y, [P[7][0], -1473.5], [537.7, 567.6])
        if notch: E += [b.Line(p(7), q(-1536.4, top(-1536.4))), b.ThreePointArc(q(-1536.4, top(-1536.4)), q(-1534.2, 549.4), q(-1529, 547)), b.Line(q(-1529, 547), q(-1506, top(-1506))), b.Line(q(-1506, top(-1506)), q(-1473.5, 567.6))]
        else: E += [b.Line(p(7), q(-1473.5, 567.6))]
        E += [b.Line(q(-1473.5, 567.6), q(-1471.5, 555.2)), b.Line(q(-1471.5, 555.2), p(0))]
        s = b.extrude(b.Face(b.Wire(E)), amount=w, dir=(1, 0, 0)).solid()
        ed = [e for e in s.edges() if abs(e.tangent_at(.5).X) < .1 and (e @ .5).Z > np.interp((e @ .5).Y, [-1683+f, -1471.5], [521, 559])]
        for e in sorted(ed, key=lambda e: -e.length):     # round the visible top edges one by one; tiny ones that OCC refuses stay sharp
            if e.length < 8: break
            m = e @ .5; k = [q for q in s.edges() if (q @ .5-m).length < 1.0 and q.length > 5]
            try:
                r_ = s.fillet(.7, k[:1]); s = r_ if r_.is_valid else s
            except Exception: pass
        return s.solids()[0]
    out = [slat(a, 158 < a < 228) for a in X]
    rod = lambda p, q, r: b.Solid.make_cylinder(r, (V3(q)-V3(p)).length, b.Plane(V3(p), z_dir=V3(q)-V3(p)))
    out += [rod((26.1, -1664, 529.6), (372.6, -1650.6, 529.6), 2.4), rod((26.5, -1493.3, 558.1), (372, -1493.3, 558.1), 2.4)]
    yz = lambda pts, x0, x1: b.extrude(b.Face(b.Polyline([(x0, *p) for p in pts], close=True)), amount=x1-x0, dir=(1, 0, 0)).solid()
    # front locating tongue: straight tab curling up round the front rail
    a = [(-1696, 516), (-1694.3, 508), (-1663.9, 515.2)]
    E = [b.Line((191.5, *a[0]), (191.5, *a[1])), b.Line((191.5, *a[1]), (191.5, *a[2])), b.ThreePointArc((191.5, *a[2]), (191.5, -1655.6, 518.7), (191.5, -1652.9, 526)), b.Line((191.5, -1652.9, 526), (191.5, -1653.5, 531)), b.Line((191.5, -1653.5, 531), (191.5, -1661, 531)), b.ThreePointArc((191.5, -1661, 531), (191.5, -1662, 525.5), (191.5, -1665.7, 522.8)), b.Line((191.5, -1665.7, 522.8), (191.5, *a[0]))]
    out.append(b.extrude(b.Face(b.Wire(E)), amount=2.1, dir=(1, 0, 0)).solid())
    # rear catch: web under the rail, two bosses, base plate
    out += [yz([(-1501.9, 544.0), (-1483.7, 546.2), (-1483.6, 560.5), (-1502, 558.5)], 189.7, 191.8), yz([(-1501.9, 543.3), (-1464.7, 547.9), (-1464.7, 549.6), (-1501.9, 545.3)], 186, 196.9)]
    out += [rod((188.4, y, z), (192.5, y, z), 2.7) for y, z in ((-1499, 559), (-1487.4, 560.4))]
    s = out[0].fuse(*out[1:]); s = s.solids(); assert len(s) == 1, len(s)
    return Part('vent_grille_left', s[0], 'black', join(*I), 'slat profile, end line, rails and brackets measured; slats set to one equal pitch (game mesh is up to %.1f mm off)' % abs(X-x).max())

# ---------------------------------------------------------------- mouth frame
def frame_rails():
    """measured section of the lip at stations s along its front edge -> smooth rails (functions of s)"""
    VF = islands(*src('hood_a metalpainted_001'))[0]; m = tm(VF); V = VF[0]
    C = []
    for x in np.r_[np.linspace(.05, 600, 41), np.linspace(610, 694, 22)]:
        L = cut(m, [x, 0, 0], [1, 0, 0]).reshape(-1, 3); C.append(L[L[:, 1].argmin()])
    C = np.vstack([C, V[V[:, 0].argmax()]]); C = smooth_resample(np.vstack([C[1:][::-1]*[-1, 1, 1], C]), 1601, .3); mid = 800
    C = (C+C[::-1]*[-1, 1, 1])/2; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C[mid:, :2], axis=0), axis=1))]; C = C[mid:]
    def fr(si):
        i = int(np.clip(np.searchsorted(s, si), 1, len(s)-2)); t = (C[i+1]-C[i-1])*[1, 1, 0]
        if si < 1e-6: i = 0; t = np.array([1., 0, 0])
        t /= np.linalg.norm(t); return C[i]*[1, 1, 0], t, np.array([-t[1], t[0], 0])
    R = []
    for si in np.r_[np.linspace(4, 350, 26), np.linspace(412, 545, 12), np.linspace(606, s[-1]-3, 28)]:
        o, t, n = fr(si); L = cut(m, o, t); L = L[(np.linalg.norm((L-o)*[1, 1, 0], axis=2) < 70).all(1)&(L[:, :, 2] > 258).all(1)]
        Q = np.stack([(L-o)@n, L[:, :, 2]], -1); d = Q[:, 1]-Q[:, 0]; ln = np.linalg.norm(d, axis=1); u = Q.mean(1)
        f = [i for i in range(len(Q)) if u[i, 0] < 4 and abs(d[i, 1]) > 2.5*abs(d[i, 0]) and ln[i] > .5]; low = [i for i in range(len(Q)) if u[i, 0] > 8 and abs(d[i, 1]) < .6*abs(d[i, 0]) and Q[i].max() > 0]
        if not f or not low: continue
        k = max(f, key=lambda i: ln[i]); pts = Q.reshape(-1, 2); B_ = pts[pts[:, 0].argmax()]; bt = max([i for i in low if u[i, 1] < u[k, 1]] or low, key=lambda i: ln[i])
        hi = [i for i in range(len(Q)) if u[i, 1] > u[k, 1] and i != k and abs(d[i, 1]) < 2*abs(d[i, 0]) and Q[i, :, 0].max() > .8]
        if not hi: continue
        tp = max(hi, key=lambda i: ln[i]); ap = Q[hi].reshape(-1, 2); A = ap[ap[:, 0].argmax()]
        P1 = isect(Q[k, 0], d[k], A, d[tp]); P2 = isect(Q[k, 0], d[k], Q[bt, 0], d[bt]); R.append([si, *A, *P1, *P2, *B_])
    R = np.array(R); kn = [150, 300, 450, 560, 620, 660, 700]
    ok = (R[:, 0] < 530)|(R[:, 0] > 620); G = [fair(R[:, 0], R[:, i], kn) if i < 7 else fair(R[ok, 0], R[ok, i], [150, 300, 450, 640, 690]) for i in range(1, 9)]
    print('mouth frame rails, fit rms mm:', [round(float(np.sqrt(np.mean((g(R[ok, 0])-R[ok, i+1])**2))), 2) for i, g in enumerate(G)])
    return fr, G, s[-1]-9, m, VF
def mouth_frame():
    fr, G, send, m, VF = frame_rails(); t = MATE['frame_wall']; W = []
    S = np.r_[0, 70, 150, 230, 310, 390, 470, 540, 590, 625, 655, 680, 700, 718, send]; S = np.r_[-S[1:][::-1], S]
    for si in S:
        o, T, n = fr(abs(si)); q = [float(g(abs(si))) for g in G]; A, P1, P2, B_ = [np.array(q[i:i+2]) for i in (0, 2, 4, 6)]
        A = A-[0, MATE['lip_gap']]; P1 = P1-[0, MATE['lip_gap']]
        un = lambda v: v/np.linalg.norm(v); a, f, c = un(A-P1), un(P2-P1), un(B_-P2); A = A+a*MATE['lip_overlap']
        nr = lambda d: np.array([-d[1], d[0]])      # inward normals of the C section
        na, nf, nc = -nr(a) if (-nr(a))@f > 0 else nr(a), nr(f) if nr(f)@a > 0 else -nr(f), nr(c) if nr(c)@(P1-P2) > 0 else -nr(c)
        h = P2-P1; tt = min(t, .3*np.linalg.norm(h)); I1 = isect(P1+na*tt, a, P1+nf*tt, f); I2 = isect(P2+nc*tt, c, P2+nf*tt, f); r = min(2.4, .3*np.linalg.norm(h))
        pts = [A, P1, P2, B_, B_+nc*tt, I2, I1, A+na*tt]; P = [o+n*p[0]+np.array([0, 0, p[1]]) for p in pts]
        if si < 0: P = [p*[-1, 1, 1] for p in P]
        W.append(rounded(P, [0, r, r, 0, 0, 0, 0, 0]))
    lip = b.Solid.loft(W); print('lip valid', lip.is_valid, 'bop', bop_faults(lip), len(lip.faces()), round(lip.volume))
    ups = []
    for xm, lo in ((380., 191.5), (577., 203.)):
        sel = select(VF, lambda c: abs(c[0]-xm) < 16); mu = tm(sel)
        L = cut(mu, [xm, 0, 0], [1, 0, 0]).reshape(-1, 3)[:, 1:]; L = L[L[:, 1].argsort()]; fr_ = [(y, z) for y, z in L if z < 288]
        # front line of the upright: lowest y at each height
        fz = {};
        for y, z in fr_:
            k = round(z, 0); fz[k] = min(fz.get(k, 0), y)
        F_ = np.array([(xm, y, z) for z, y in sorted(fz.items()) if z < 275]); keep = [F_[0]]
        for p in F_[1:]:
            if p[1] < keep[-1][1]: keep.append(p)
        sp = smooth_resample(np.array(keep), 41, .35); dist_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]
        meas = []
        for i in range(4, 34, 3):
            tn = sp[i+1]-sp[i-1]; tn /= np.linalg.norm(tn); dn = np.array([0, tn[2], -tn[1]]); L = cut(mu, sp[i], tn); L = L[(np.linalg.norm(L-sp[i], axis=2) < 40).all(1)]
            Q = np.stack([L[:, :, 0]-xm, (L-sp[i])@dn], -1); d = Q[:, 1]-Q[:, 0]; ln = np.linalg.norm(d, axis=1); c = Q.mean(1); row = [dist_[i]]
            steep = abs(d[:, 1]) > 1.5*abs(d[:, 0])
            for sg in (-1, 1):
                k = max([j for j in range(len(Q)) if steep[j] and sg*c[j, 0] > 2], key=lambda j: ln[j]); g = d[k, 0]/d[k, 1]; row += [Q[k, 0, 0]-g*Q[k, 0, 1], g]
            row.append(Q[:, :, 1].max()); fl = [j for j in range(len(Q)) if abs(c[j, 0]) < 5]; g = [d[j, 1]/d[j, 0] for j in fl]; row += [float(np.average(c[fl, 1], weights=ln[fl])), float(np.average(g, weights=ln[fl]))]
            meas.append(row)
        M = np.array(meas); mm = np.median(M, axis=0); xl = np.polyfit(M[:, 0], M[:, 1], 1); xr = np.polyfit(M[:, 0], M[:, 3], 1); dep = float(np.median(M[:, 5])); print('upright', xm, 'left x', M[:, 1].round(1), 'right x', M[:, 3].round(1), 'draft', mm[[2, 4]].round(2), 'depth', M[:, 5].round(1), 'front skew', mm[6:].round(2))
        W = []; n = 13
        ss = np.linspace(0, send, 400); X_ = np.array([(fr(q)[0]+fr(q)[2]*4)[0] for q in ss]); qs = float(ss[abs(X_-xm).argmin()]); o_, _, n_ = fr(qs); g_ = [float(f(qs)) for f in G]
        shelf = lambda y: g_[5]+(g_[7]-g_[5])*((y-o_[1])/n_[1]-g_[4])/(g_[6]-g_[4])      # height of the lip's underside at depth y
        d0 = sp[1]-sp[0]; d1 = sp[-1]-sp[-4]; d1 /= np.linalg.norm(d1); ext = [sp[-1]]      # straight on at the same angle, so the front face runs out into the nose as on the source
        while ext[-1][2] < shelf(ext[-1][1])+1.4 and len(ext) < 60: ext.append(ext[-1]+d1)
        print('upright top ends at', ext[-1].round(1), 'nose front there y %.1f' % (o_[1]+n_[1]*g_[2]))
        path = np.vstack([sp[0]-d0/np.linalg.norm(d0)*8, sp[::4], ext[3::3], ext[-1]+2*d1]); path = smooth_resample(path, 17)
        # head: trimmed half way through the lip's 2.5 mm underside sheet
        t_ = fr(qs)[1]; sh = n_*(g_[6]-g_[4])+np.array([0, 0, g_[7]-g_[5]]); nu = np.cross(t_+np.array([0, 0, (G[5](qs+4)-G[5](qs-4))/8]), sh); nu *= np.sign(nu[2])/np.linalg.norm(nu)
        hp = o_+n_*g_[4]+np.array([0, 0, g_[5]])
        for i, p in enumerate(path):
            tn = path[min(i+1, len(path)-1)]-path[max(i-1, 0)]; tn /= np.linalg.norm(tn); dn = np.array([0, tn[2], -tn[1]]); s_ = np.linalg.norm(np.diff(path[:i+1], axis=0), axis=1).sum()-8
            l0, r0 = np.polyval(xl, s_), np.polyval(xr, s_); q = [(l0+mm[2]*dep, dep), (l0, l0*mm[7]), (r0, r0*mm[7]), (r0+mm[4]*dep, dep)]
            W.append(rounded([p+np.array([u, 0, 0])+dn*v for u, v in q], [0, 4.2, 4.2, 0]))
        u = b.Solid.loft(W)
        # foot: trimmed on the chin lip (the plane through the upright's own open bottom edge)
        lo_ = sel[0][sel[0][:, 2] < lo+7]; c = np.array([xm, F_[0, 1], F_[0, 2]]); H = tm(src('hood_a carpaint')); L = cut(H, [xm, 0, 0], [1, 0, 0]); L = L[(L[:, :, 2] > c[2]-4).all(1)&(L[:, :, 2] < c[2]+12).all(1)&(L[:, :, 1] > c[1]-6).all(1)&(L[:, :, 1] < c[1]+30).all(1)]
        k = np.linalg.norm(L[:, 1]-L[:, 0], axis=1).argmax(); g = L[k, 1]-L[k, 0]; g *= np.sign(g[1]); g /= np.linalg.norm(g); L2 = cut(H, [xm+8, 0, 0], [1, 0, 0]); nrm = np.cross([1, 0, 0], g); nrm *= np.sign(nrm[2]); o = L[k, 0]-nrm*MATE['foot_sink']
        u = u.split(b.Plane(V3(o), z_dir=V3(nrm)), keep=b.Keep.TOP); u = max(u.solids(), key=lambda q: q.volume)
        u = u.split(b.Plane(V3(hp+nu*1.2), z_dir=V3(nu)), keep=b.Keep.BOTTOM); u = max(u.solids(), key=lambda q: q.volume); ups += [u, u.mirror(b.Plane.YZ)]
        print('upright solid valid', u.is_valid, 'foot plane', nrm.round(2))
    s = lip.fuse(*ups).solids(); print('fused', len(s)); s = max(s, key=lambda q: q.volume)
    return Part('mouth_frame', s, 'black', VF, 'lip section and uprights measured every few cm and smoothed; 2.5 mm C-section lip and solid uprights are our choice (the mesh is a skin)')

# ---------------------------------------------------------------- diamond meshes
def lattice(name, P, x0, x1, z0, z1, px, pz, bar, thick, phase=(0, 0)):
    """flat-bar diamond grille on a sheet curved in plan. P: measured points. returns (solid, sheet function)"""
    A = np.c_[np.ones(len(P)), P[:, 0]**2, P[:, 0]**4/1e6, P[:, 2], P[:, 0]**2*P[:, 2]]; k, *_ = np.linalg.lstsq(A, P[:, 1], rcond=None); res = P[:, 1]-A@k
    print(name, 'sheet fit residual p95 %.2f mm, slope dy/dz %.3f' % (np.percentile(abs(res), 95), k[3]))
    y = lambda x, z: k[0]+k[1]*x*x+k[2]*x**4/1e6+k[3]*z+k[4]*x*x*z
    zc = (z0+z1)/2; sl = k[3]+k[4]*np.mean(P[:, 0]**2); g = np.array([0, sl, 1.]); nn = np.array([0, -1, sl])/np.hypot(1, sl); cy = 1/abs(nn[1])
    def sheet(x0, x1, z0, z1, t, back=0.):
        xs = np.linspace(x0, x1, 15); W = []     # ruled between the bottom and top edge: the source sheet twists slightly towards the ends
        for z in (z0, z1):
            f = [V3((x, y(x, z)+back*cy, z)) for x in xs]; r = [V3((x, y(x, z)+(back+t)*cy, z)) for x in xs]; W.append(b.Wire([b.Spline(f), b.Line(f[-1], r[-1]), b.Spline(r[::-1]), b.Line(r[0], f[0])]))
        return b.Solid.loft(W, ruled=True)
    s = sheet(x0, x1, z0, z1, thick); rim = MATE['mesh_rim']
    up = g/np.linalg.norm(g); sc = np.linalg.norm(g)
    hx, hv = px/2, pz*sc/2; q = bar/2*np.hypot(hx, hv)/(hx*hv); cells = []
    from shapely.geometry import Polygon, box
    win = box(x0+rim, (z0-zc)*sc+rim, x1-rim, (z1-zc)*sc-rim)
    for i in range(-60, 61):
        for j in range(-20, 21):
            if (i+j) % 2: continue
            cx, cv = phase[0]+i*hx, phase[1]*sc+j*hv; d = Polygon([(cx-hx*(1-q), cv), (cx, cv-hv*(1-q)), (cx+hx*(1-q), cv), (cx, cv+hv*(1-q))]).intersection(win)
            if d.geom_type != 'Polygon' or d.area < 12: continue
            cz = zc+cv/sc; yx = (y(cx+1, cz)-y(cx-1, cz))/2; o = np.array([cx, y(cx, cz), cz]); tx = np.array([1, yx, 0]); n_ = np.cross(tx, up); n_ *= -np.sign(n_[1])/np.linalg.norm(n_)
            cells.append((n_, [o+tx*(p-cx)+up*(v-cv)-n_*8 for p, v in list(d.exterior.coords)[:-1]]))
    T = [b.Solid.extrude(b.Face(b.Wire.make_polygon([V3(p) for p in c], close=True)), V3(n_*16)) for n_, c in cells]
    r = s.cut(*T); r = r.solids(); print(name, len(cells), 'openings, solids', len(r)); assert len(r) == 1
    return r[0], sheet
def meshes():
    D = src('hoodDiamond metalpainted_001'); top = select(D, lambda c: c[2] > 178); bot = select(D, lambda c: c[2] < 178 and c[0] > 0); out = []
    s, sh = lattice('mouth_mesh', top[0], -380, 380, 188.5, 284.5, 18.7, 13.35, 3.0, 2.5, (0.2, .5))
    out.append(Part('mouth_mesh', s, 'black', top, 'curve, tilt, 18.7 x 13.35 mm pitch and bar width measured; drawn as flat bars instead of the mesh\'s twisted strands'))
    out.append(Part('mouth_mesh_backing', sh(-381, 381, 186, 284, 1.5, 8.), 'rubber', None, 'plain dark sheet 8 mm behind the grille, as in the source; optional'))
    B0 = bot[0]; s, sh = lattice('chin_mesh', B0, B0[:, 0].min(), B0[:, 0].max(), B0[:, 2].min(), B0[:, 2].max(), 18.7, 12.0, 2.8, 2.5, (B0[:, 0].min()+18.7, 0))
    out.append(Part('chin_mesh_left', s, 'black', bot, 'as the mouth mesh')); out.append(mirror(out[-1])); x = B0[:, 0].min()+2, B0[:, 0].max()-2
    out.append(Part('chin_mesh_backing_left', sh(*x, B0[:, 2].min()+1, B0[:, 2].max()-1, 1.5, 8.), 'rubber', None, 'plain dark sheet, optional')); out.append(mirror(out[-1])); return out

# ---------------------------------------------------------------- round lamps
def rev(profile, origin, axis):
    """revolve a closed (radius, depth) profile: items are points, or ('s', [pts]) for a smooth curve; depth runs along axis"""
    ax = np.array(axis, float)/np.linalg.norm(axis); e = np.cross(ax, [0, 0, 1.]); e /= np.linalg.norm(e); W = lambda p: V3(np.array(origin)+e*p[0]+ax*p[1]); E = []; last = None
    first = profile[0] if not isinstance(profile[0][0], str) else profile[0][1][0]
    for it in profile+[first]:
        if isinstance(it[0], str):
            pts = it[1]
            if last is not None and np.hypot(*(np.array(last)-pts[0])) > 1e-6: E.append(b.Line(W(last), W(pts[0])))
            kw = {'tangents': [V3(e), V3(-ax*0+e*it[2][0]+ax*it[2][1])]} if len(it) > 2 else {}
            E.append(b.Spline([W(p) for p in pts], **kw)); last = pts[-1]
        else:
            if last is not None and np.hypot(*(np.array(last)-it)) > 1e-6: E.append(b.Line(W(last), W(it)))
            last = it
    return b.Solid.revolve(b.Face(b.Wire(E)), 360, b.Axis(V3(origin), V3(ax)))
def lamps():
    c = np.array([621.5, -1972., 246.75]); ax = (0, 1, 0); N = lambda n: select(src(n), lambda q: 560 < q[0] < 700); sc = [np.array([x, -1972., 246.75]) for x in (596.9, 646.1)]
    rub = rev([(31.0, 5.0), (32.0, 5.0), (33.4, 4.9), (34.1, 5.4), (35, 9.6), (35, 11.5), (31, 11.5)], c, ax)
    bez = rev([(27.7, 0), (28.6, -.25), (30.3, .7), (32, 5.0), (31, 5.0), (31, 11.0), (28.4, 11.0), (27.7, 9)], c, ax)
    # lens: domed sealed-beam glass, hollow, with a scallop at each screw
    dome = [(0, -12.2), (8, -11.4), (14.1, -8.95), (21.7, -5.4), (25.7, -1.75), (27.4, 0)]
    lens = rev([('s', dome), (20, 0), ('s', [(20, 0), (18.5, -4.0), (13.4, -6.9), (7.6, -9.0), (0, -9.8)])], c, ax)
    lens = lens.cut(*[b.Solid.make_cylinder(6.6, 20, b.Plane(V3([x, -1992., 246.75]), z_dir=(0, 1, 0))) for x in (593.6, 649.4)]).solids()[0]
    refl = rev([(27.5, .4), (20.5, .4), ('s', [(20.5, .4), (15, 4.0), (9, 7.2), (3.6, 9.0)]), (3.6, 10.2), ('s', [(3.6, 10.2), (9, 8.5), (15.4, 5.3), (20.9, 1.6)]), (27.5, 1.6)], c, ax)
    refl = refl.cut(*[b.Solid.make_cylinder(1.2, 6, b.Plane(V3(s-[0, 2, 0]), z_dir=(0, 1, 0))) for s in sc]).solids()[0]
    bulb = rev([('s', [(0, -2.0), (2.4, -1.4), (4.3, 1.4), (3.9, 5), (3.2, 7.4)]), (3.2, 11.5), (0, 11.5)], c, ax)
    def screw(s):
        k = rev([('s', [(0, -.95), (1.4, -.7), (2.35, 0)]), (1.2, 0), (1.2, 4), (0, 4)], s, ax)
        for z in ((1, 0, 0), (0, 0, 1)):
            k = k.cut(b.Solid.make_box(3.0 if z[0] else .55, .55, .55 if z[0] else 3.0).moved(b.Location(V3(s+[-1.5 if z[0] else -.275, -1.0, -.275 if z[0] else -1.5]))))
        return k.solids()[0]
    # pocket the lamp sits in: part of the game's body, but not of the outer panel
    H = select(src('hood_a carpaint'), lambda q: 585 < q[0] < 699 and -1966 < q[1] < -1961.5 and 205 < q[2] < 286); pts = np.unique(H[0].round(1), axis=0); pts = pts[abs(pts[:, 1]+1963.5) < 2.2]
    from scipy.spatial import ConvexHull
    h = pts[:, [0, 2]]; h = h[ConvexHull(h).vertices]; tip = h[h[:, 0].argmax()]; lo = h[(h[:, 1] < tip[1])]; hi = h[h[:, 1] > tip[1]]; lo = np.vstack([lo[lo[:, 0].argsort()], tip]); hi = np.vstack([hi[hi[:, 0].argsort()], tip])
    def outline(d, ye):
        L, U = smooth_resample(lo, 9, .6), smooth_resample(hi, 9, .6); L[-1] = U[-1] = tip
        if d:
            off = lambda c, sg: c+sg*d*np.c_[-np.gradient(c[:, 1]), np.gradient(c[:, 0])]/np.linalg.norm(np.gradient(c, axis=0), axis=1)[:, None]
            L, U = off(L, -1), off(U, 1); L[-1] = U[-1] = tip+[d*1.6, 0]
        W = lambda p: b.Vector(float(p[0]), ye, float(p[1])); return b.Face(b.Wire([b.Spline([W(p) for p in L]), b.Spline([W(p) for p in U[::-1]]), b.Line(W(U[0]), W(L[0]))]))
    hous = b.Solid.extrude(outline(2., -1960.), b.Vector(0, -60, 0)).cut(b.Solid.extrude(outline(0, -1963.), b.Vector(0, -60, 0)))
    pf = np.array([585., -2002, 246]); df = np.array([114., 24, 0]); nf = np.array([df[1], -df[0], 0]); hous = hous.split(b.Plane(V3(pf), z_dir=V3(nf)), keep=b.Keep.BOTTOM); hous = max(hous.solids(), key=lambda q: q.volume)
    # hidden collar: the pocket wall carries on past the panel's turned-in lip and ends in a flange behind it, so no light shows between the two
    yb, w = -1960.+MATE['pocket_collar'], MATE['pocket_flange']
    ring = lambda d, y0, y1: b.Solid.extrude(outline(d, y1), b.Vector(0, y0-y1, 0)).cut(b.Solid.extrude(outline(0, y1+1), b.Vector(0, y0-y1-2, 0)))
    hous = hous.fuse(ring(2., -1961., yb), ring(w, yb-2., yb)); hous = max(hous.solids(), key=lambda q: q.volume)
    hous = hous.cut(b.Solid.make_cylinder(31, 20, b.Plane(V3([621.5, -1970, 246.75]), z_dir=(0, 1, 0)))).solids(); hous = max(hous, key=lambda q: q.volume)
    P = [Part('nose_lamp_housing_left', hous, 'paint', H, 'back wall outline measured from the body mesh, 2 mm walls ours; needed because the outer panel stops at the lip'),
         Part('nose_lamp_seal_left', rub, 'rubber', N('hoodSideMarkerL_a rubbertrim'), 'measured'), Part('nose_lamp_bezel_left', bez, 'chrome', N('hoodSideMarkerL_a chrome'), 'measured; back side ours'),
         Part('nose_lamp_reflector_left', refl, 'reflector', N('hoodSideMarkerL_a LBK_smoothChrome_custom_FL'), 'rim and depth measured; the mesh is a flat cone, drawn as a bowl with a bulb hole'),
         Part('nose_lamp_bulb_left', bulb, 'white', N('hoodSideMarkerL_a gls_lightBulb_custom_FL'), 'measured'), Part('nose_lamp_lens_left', lens, 'lens_clear', N('glassHoodSideMarkerL_a gls_sealedbeam_014'), 'outside measured; hollow inside is ours'),
         Part('nose_lamp_screws_left', b.Compound([screw(s) for s in sc]), 'steel', N('hoodSideMarkerL_a screw'), 'size measured, cross slot ours; two screws')]
    return P+[mirror(p) for p in P]
def markers():
    f = lambda q: q[0] > 700; ch = select(src('hoodSideMarkerL_a chrome'), f); am = select(src('glassHoodSideMarkerL_a gls_amber'), f); c = ch[0].mean(0); ax = np.linalg.svd(ch[0]-c)[2][2]; ax *= -np.sign(ax[0])   # into the car
    k = MATE['marker_sink']
    base = rev([(13.9, -.4), (14.3, -1.4), (15.2, -1.5), (15.8, -1.1), (16.9, 2.6), (16.9, 2.7+k), (0, 2.7+k), (0, .6), (13.9, .6)], c, ax)
    lens = rev([('s', [(0, -6.2), (3.5, -6.0), (7, -5.2), (10.8, -3.65), (13.0, -2.1), (13.8, -1.0)]), (13.8, .4), (11.8, .4), ('s', [(11.8, .4), (9.5, -2.0), (5, -3.8), (0, -4.2)])], c, ax)
    print('marker centre', c.round(1), 'axis', ax.round(3)); P = [Part('side_marker_base_left', base, 'chrome', ch, 'measured; back plate ours'), Part('side_marker_lens_left', lens, 'lens_amber', am, 'outside measured; bulb and inner reflector left out (hidden)')]
    return P+[mirror(p) for p in P]

# ---------------------------------------------------------------- badge
def badge():
    ch, em = src('hoodBadge_a chrome'), src('hoodBadge_a LAM_badge_004'); o = np.array([0, -2058.35, 387.28]); t = np.array([0, .87986, .47524]); n = np.array([0, -.47524, .87986]); pl = b.Plane(V3(o), x_dir=(1, 0, 0), z_dir=V3(n))
    def shield(d, h):
        """shield outline shrunk by d mm at height h: arched top, two long sides to a point, small rounded shoulders"""
        side = [(27.2, 21.5), (27.75, 12), (26.0, 1.0), (21.2, -11.5), (13.3, -24.0), (0, -36.6)]; top = [(-24.6, 25.8), (0, 30.4), (24.6, 25.8)]
        from shapely.geometry import Polygon
        S = np.array(side); e = b.Edge.make_spline([b.Vector(*p) for p in side]); a = np.array([[(e @ u).X, (e @ u).Y] for u in np.linspace(0, 1, 80)])
        a = np.vstack([[(24.6, 25.8), (26.5, 24.4)], a]); x = np.linspace(0, 24.6, 30); arc = np.c_[x, 25.8+4.6*(1-(x/24.6)**2)]
        h_ = np.vstack([arc[:-1], a]); poly = np.vstack([h_, h_[::-1][1:]*[-1, 1]]); p = Polygon(poly).buffer(-d, join_style=2, mitre_limit=8) if d else Polygon(poly); q = np.array(p.exterior.coords)[:-1]
        R = q[q[:, 0] >= -1e-6]; tip = R[(R[:, 1]).argmin()]; hi = R[(abs(R[:, 0])).argsort()]; hi = hi[hi[:, 1] > 0][0]; ang = np.arctan2(R[:, 0], R[:, 1]+0.); R = R[ang.argsort()]
        R = np.vstack([[0, hi[1]], R[(R[:, 0] > .4)], [0, tip[1]]]); k = int(((R-[27, 26])**2).sum(1).argmin())
        T_ = R[R[:, 0] < 22-d*.6]; T_ = T_[T_[:, 1] > 15]; S_ = R[R[:, 1] < 20-d*.6]
        tp = np.vstack([T_[::-1]*[-1, 1], T_[1:]]); tp = smooth_resample(tp, 9, .02); sd = smooth_resample(S_, 9, .02); sd[-1, 0] = 0
        V_ = lambda p: b.Vector(p[0], p[1], h); E = [b.Spline([V_(p) for p in tp])]
        c1 = tp[-1]; c2 = sd[0]; t1 = tp[-1]-tp[-2]; t2 = sd[1]-sd[0]; sr = b.Spline([V_(p) for p in sd]); sl = b.Spline([V_(p*[-1, 1]) for p in sd[::-1]])
        shr = b.Spline([V_(c1), V_(c2)], tangents=[E[0] % 1, sr % 0]); shl = b.Spline([V_(c2*[-1, 1]), V_(c1*[-1, 1])], tangents=[sl % 1, E[0] % 0]); return b.Wire([E[0], shr, sr, sl, shl])
    k = MATE['badge_sink']; body = b.Solid.loft([shield(0, -3.0-k), shield(0, -3.0), shield(2.0, 1.2)], ruled=True)
    pocket = b.Solid.extrude(b.Face(shield(3.6, .2)), b.Vector(0, 0, 5)); body = body.cut(pocket).solids()[0]
    rim = [e for e in body.edges() if abs((e @ .5).Z-1.2) < .01]
    try: body = body.fillet(.4, rim)
    except Exception as ex: print('badge rim left sharp:', ex)
    f = b.Solid.extrude(b.Face(shield(3.75, .2)), b.Vector(0, 0, 6)); R = 170.; f = f.intersect(b.Solid.make_sphere(R, b.Plane((0, 2, 3.6-R)))); f = max(b.ShapeList(f if isinstance(f, (list, b.ShapeList)) else f.solids()), key=lambda q: q.volume)
    loc = pl.location
    return [Part('nose_badge_rim', body.moved(loc), 'chrome', ch, 'outline and heights measured, smoothed and made symmetric'), Part('nose_badge_shield', f.solids()[0].moved(loc), 'gold', em, 'plain domed shield; the bull artwork is not modelled')]

def build(which=None):
    out = []
    for k, f in dict(vent=lambda: [vent()], frame=lambda: [mouth_frame()], mesh=meshes, lamps=lamps, markers=markers, badge=badge).items():
        if which and k not in which: continue
        t = time.time(); r = f(); r = r+[mirror(r[0])] if k == 'vent' else r; print(k, 'built in %.1f s' % (time.time()-t), flush=True); out += r
    return out
if __name__ == '__main__':
    w = sys.argv[1:]; quick = 'quick' in w; w = [k for k in w if k != 'quick']
    run_group('nose' if not w else 'nose_'+'_'.join(w), build(w), bop=not quick)
