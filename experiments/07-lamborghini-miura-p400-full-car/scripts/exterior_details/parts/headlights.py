"""Headlights, left side built and mirrored: upper and lower eyelash grilles, pivot rod, pod, and the raked oval lamp unit.
Everything that touches the body hangs off ONE curve: the headlight opening's lower flange edge, faired from the source as c(t) in the opening's own plane.
Change OPENING (or the numbers in MATE) and the pod, both carriers and the rod reflow."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import *
import bpy, build123d as b      # bpy first: it provides mathutils

MATE = dict(carrier_gap=0.6,      # grille carriers to flange wall
            pod_gap=1.6,          # pod lip below the flange edge
            pod_lip=8.0,          # pod lip width tucked under the panel, outside the opening
            pod_reveal=1.0,       # pod wall inside the opening edge
            bucket_gap=0.5)       # pod collar to lamp bucket
OPENING = dict(harmonics_xy=2, harmonics_z=3)      # 1 = a pure ellipse
SLAT = 1.8; POD = dict(floor=-36., draft=.8, t=2.5)
LAMP = dict(rim_centre=(593.46, -1810.47, 461.86), normal=(.0031, -.4160, .9094), oval=1.0986, shear=.07,      # all measured (rim moved 1 mm inboard: the source rim touches the opening flange)
            refl_apex=(592.17, -1726.7, 436.75), refl_axis=(.018, -.7465, .6817), refl_f=40.9, bulb_at=(593.71, -1731.9, 433.8), bulb_axis=(0, -.8286, .5598), flutes=True)

# ---------------- opening curve ----------------
hc = src('hood_a carpaint')
LOOP = [l for l in boundary_loops(*hc) if len(l) == 52 and l[0, 0] > 0][0]
O = LOOP.mean(0); N = np.linalg.svd(LOOP-O)[2][2]; N = N*np.sign(N[2])
EX = np.array([1., 0, 0])-N*N[0]; EX /= np.linalg.norm(EX); EY = np.cross(N, EX)
loc = lambda P: np.c_[(P-O)@EX, (P-O)@EY, (P-O)@N]; glob = lambda p: O+np.asarray(p)@np.array([EX, EY, N])
PL = b.Plane(origin=tuple(O), x_dir=tuple(EX), z_dir=tuple(N))
q = loc(LOOP); C0 = (10.1, -11.8); AB = (130.3, 220.4)                       # least-squares ellipse of the loop
def basis(t, K, d=0):
    t = np.atleast_1d(np.asarray(t, float)); cols = [np.ones_like(t) if d == 0 else 0*t]
    for k in range(1, K+1): cols += [k**d*np.cos(k*t+d*np.pi/2), k**d*np.sin(k*t+d*np.pi/2)]
    return np.array(cols).T
tq = np.arctan2((q[:, 1]-C0[1])/AB[1], (q[:, 0]-C0[0])/AB[0])
KX, KZ = OPENING['harmonics_xy'], OPENING['harmonics_z']
CX = np.linalg.lstsq(basis(tq, KX), q[:, :2], rcond=None)[0]; CZ = np.linalg.lstsq(basis(tq, KZ), q[:, 2], rcond=None)[0]
def c(t, d=0): return np.c_[basis(t, KX, d)@CX, basis(t, KZ, d)@CZ]
def nrm(t): d = c(t, 1); n = np.c_[d[:, 1], -d[:, 0]]; return np.c_[n/np.linalg.norm(n, axis=1)[:, None], 0*n[:, 0]]     # outward, in plane
def fit_info():
    e = np.abs(c(tq)-q); d1, d2 = c(np.linspace(0, 2*np.pi, 720), 1), c(np.linspace(0, 2*np.pi, 720), 2)
    k = (d1[:, 0]*d2[:, 1]-d1[:, 1]*d2[:, 0])/np.linalg.norm(d1[:, :2], axis=1)**3
    print('opening fit to source loop, max |x y z|', e.max(0).round(2), 'curvature radius', (1/k.max()).round(1), (1/k.min()).round(1), 'convex', bool((k > 0).all()))
    tt = np.linspace(0, 2*np.pi, 181)[:-1]
    json.dump({'description': 'Left (+x) headlight opening, lower flange edge, faired from the 52-point source loop: low harmonics in the opening plane (2 in plane, 3 in depth), '
        'so a smooth convex oval with no facets; mm, car axes; 180 points, closed; mirror x for the right side.', 'max_deviation_from_source_xyz_local_mm': e.max(0).round(2).tolist(),
        'plane_origin': O.tolist(), 'plane_normal': N.tolist(), 'points': glob(c(tt)).round(4).tolist(), 'points_local': c(tt).round(4).tolist()},
        open(f'{CACHE}/headlight_opening_left.json', 'w'), indent=0)

# ---------------- skin: polygon sections along a path -> closed solid of ruled B-spline faces ----------------
def skin(S, closed=False):
    """S[n, m, 3]: n sections of the same m-gon"""
    n, m, _ = S.shape
    E = [b.Edge.make_spline([b.Vector(*p) for p in S[:, j]], periodic=closed) for j in range(m)]
    F = [b.Face.make_surface_from_curves(E[j], E[(j+1) % m]) for j in range(m)]
    if not closed: F += [b.Face(b.Wire.make_polygon([b.Vector(*p) for p in S[i]], close=True)) for i in (0, -1)]
    s = b.Solid(b.Shell(F)); s = s if s.is_valid else b.Solid(b.Shell(b.Face.sew_faces(F)[0])); return s if s.volume > 0 else b.Solid(b.Shell([-f for f in s.faces()]))
def fillet_try(s, edges, r):
    for k in (1, .7, .4):
        try:
            g = s.fillet(r*k, list(edges))
            if g.is_valid: return g
        except Exception: pass
    print('  fillet skipped', r); return s

# ---------------- slats ----------------
from shapely.geometry import Polygon; from shapely.ops import unary_union
I = islands(*select(src('hoodVent_a metalpainted_001'), lambda p: p[0] > 430))
def outline(vf):
    e = loc(vf[0]); P = [Polygon(e[list(g), 1:]) for g in vf[1]]; return e[:, 0].mean(), np.array(unary_union([p.buffer(.01) for p in P if p.area > .01]).exterior.coords)
SL = sorted((outline(t) for t in I if len(t[1]) in (150, 155)), key=lambda t: t[0]); UP = [t for t in SL if t[1][:, 0].mean() > 0]; LO = [t for t in SL if t[1][:, 0].mean() < 0]
def poly(xs, P, deg=4): x = np.array(xs)/100; f = np.polyfit(x, np.array(P), deg); r = np.abs(np.vander(x, deg+1)@f-P).max(); return (lambda x: np.vander(np.atleast_1d(x)/100, deg+1)@f), r
xu, xl = [np.array([t[0] for t in G]) for G in (UP, LO)]
Au, r1 = poly(xu, [p[p[:, 0].argmin()] for _, p in UP]); Tu, r2 = poly(xu, [p[p[:, 0].argmax()] for _, p in UP])
def lowback(p): s = p[p[:, 0] > p[:, 0].max()-1.5]; return s[s[:, 1].argmin()]
Fl, r3 = poly(xl, [p[p[:, 0].argmin()] for _, p in LO]); Cl, r4 = poly(xl, [p[p[:, 1].argmax()] for _, p in LO]); Rl, r5 = poly(xl, [lowback(p) for _, p in LO])
even = lambda x: np.linspace(*np.polyval(np.polyfit(np.arange(len(x)), x, 1), [0, len(x)-1]), len(x))        # equal pitch
xu_, xl_ = even(xu), even(xl)
def slat(x, wire):
    f = b.Face(wire); s = b.Solid.extrude(f, b.Vector(SLAT, 0, 0)); s = b.Pos(x-SLAT/2, 0, 0)*s
    long = [e for e in s.edges() if abs(e.tangent_at(.5).X) < .1]
    return fillet_try(s, long, .55)
V = lambda y, z: b.Vector(0, float(y), float(z))
def corner(P, rad):
    """polygon with rounded corners: P [(y,z)], rad per corner"""
    n = len(P); P = np.array(P, float); E = []; ends = []
    for i in range(n):
        a, o, d = P[i-1]-P[i], P[i], P[(i+1) % n]-P[i]; a, d = a/np.linalg.norm(a), d/np.linalg.norm(d); h = np.arccos(np.clip(a@d, -1, 1))/2
        if rad[i] == 0: ends.append((o, o)); continue
        L = rad[i]/np.tan(h); m = (a+d)/np.linalg.norm(a+d); mid = o+m*(rad[i]/np.sin(h)-rad[i]); p, r = o+a*L, o+d*L
        E.append(b.Edge.make_three_point_arc(V(*p), V(*mid), V(*r))); ends.append((p, r))
    for i in range(n):
        p, r = ends[i][1], ends[(i+1) % n][0]
        if np.linalg.norm(p-r) > 1e-6: E.append(b.Edge.make_line(V(*p), V(*r)))
    return b.Wire.combine(E)[0]
def upper_slat(x):
    A, T = Au(x)[0], Tu(x)[0]; H = A+[37.3, -3.4]
    # foot (H down 1.4 and 18 mm long) is ours: in the game mesh the middle slats hover just above the tray
    return slat(x, corner([A, A+[.8, 11.2], A+[31.2, 8.6], A+[40.6, 14.4], T, H+[18, 2.6], H+[0, -1.4]], [0, 4, 10, 4, .6, 0, 0]))
def lower_slat(x):
    F, C, R = Fl(x)[0], Cl(x)[0], Rl(x)[0]
    # hook: crest C, short flat behind it, then a round throat down to the tail R
    return slat(x, corner([F, F+[1.8, 10.3], C+[-9.5, -4.3], C, C+[11.3, -1.2], C+[7.6, -9.6], C+[12.8, -18.2], R+[-.2, 4.7], R], [0, 4, 6, 1.5, .7, 5.5, 8, .5, 0]))

# ---------------- grilles ----------------
def fuse(parts): r = parts[0].fuse(*parts[1:]); r = b.Compound(r.solids()) if len(r.solids()) > 1 else r.solids()[0]; return r
def screw(p, r=1.9): return b.Pos(*map(float, p))*(b.Pos(0, 0, .95)*b.Cylinder(r, 3.6)+b.Pos(0, 0, 2.75)*b.scale(b.Sphere(r), (1, 1, .45)))
g = MATE['carrier_gap']
def upper():
    t = np.radians(np.linspace(147.6, 30.6, 41)); P, n = c(t), nrm(t); s = np.linspace(-1, 1, 41); w = 3+14.7*(1-np.abs(s)**5); up = np.array([0, 0, 1.])
    lift = 2.2*np.abs(s)**2; o = P-n*g; sec = []
    for off, z in ((0*w, 0*w), (0*w+5.6, 0*w+7.1), (0*w+3.4, 0*w+7.4), (0*w-1.6, 0*w+2.0), (-w, lift+2.0), (-w, lift)): sec.append(o+n*off[:, None]+up*z[:, None])
    car = skin(np.array(sec).transpose(1, 0, 2)); print('  carrier up', car.is_valid, round(car.volume))
    pins = [screw(c(np.radians(a))[0]-nrm(np.radians(a))[0]*(g+5)+[0, 0, 2.6]) for a in (143.8, 34.4)]
    return fuse([car]+[upper_slat(x) for x in xu_]+pins)
def lower():
    t = np.radians(np.linspace(215., 326.5, 41)); P, n = c(t), nrm(t); up = np.array([0, 0, 1.]); o = P-n*(g+.4)
    sec = [o+n*a+up*z for a, z in ((0, 0), (2.4, 10.7), (.2, 11.0), (-2.0, .6))]; car = skin(np.array(sec).transpose(1, 0, 2)); print('  carrier lo', car.is_valid, round(car.volume))
    v = loc(BAR[0]); fy, e1 = poly(v[:, 0], v[:, 1:2], 4); fz, e2 = poly(v[:, 0], v[:, 2:], 4); x = np.linspace(xl_[0]-1.6, xl_[-1]+1.6, 25); m = np.c_[x, fy(x), fz(x)]
    bar = skin(np.array([m+[0, a, z] for a, z in ((-1.1, -3.6), (1.1, -3.6), (1.1, 3.6), (-1.1, 3.6))]).transpose(1, 0, 2)); print('  bar', bar.is_valid, round(bar.volume), 'src fit', e1.round(2), e2.round(2))
    return fuse([car, bar]+[lower_slat(x) for x in xl_])
BAR = [t for t in I if len(t[1]) == 116][0]; ROD = [t for t in I if len(t[0]) == 16 and len(t[1]) == 16][0]
def rod(pod_):
    r = loc(ROD[0]); a = r[r[:, 0] < 0].mean(0); d = r[r[:, 0] > 0].mean(0); u = (d-a)/np.linalg.norm(d-a); R = np.linalg.norm(np.cross(r-a, u), axis=1).mean()
    a, d = a-u*12, d+u*12
    s = b.Solid.make_cylinder(R, float(np.linalg.norm(d-a)), b.Plane(origin=tuple(map(float, a)), z_dir=tuple(map(float, u)))); print('  rod dia', round(2*R, 2))
    return max(s.cut(pod_).solids(), key=lambda k: k.volume)          # ends butt against the pod wall

# ---------------- lamp unit, measured from headlightL_a / headlightLBulbs_a / glassLHL_a ----------------
# Every layer of the source lamp is the same ellipse, 1.0986 : 1, long axis up the slope. So the unit is one surface of revolution
# (profiles below: r on the short axis, z along the lamp normal) stretched by LAMP['oval']; the bucket is also sheared a little rearwards.
# The reflector is a true paraboloid whose axis looks further forward than the rim plane, which is what makes the raked rim oval.
L = LAMP; LN = np.array(L['normal']); LN /= np.linalg.norm(LN); _e1 = np.array([1., 0, 0])-LN*LN[0]; _e1 /= np.linalg.norm(_e1); _e2 = np.cross(LN, _e1)
LY = np.cos(np.radians(97))*_e1+np.sin(np.radians(97))*_e2; LX = np.cross(LY, LN); LO_ = np.array(L['rim_centre'])+LN*5.2      # z = -5.2 is the joint of ring and bucket
LPL = b.Plane(origin=tuple(LO_), x_dir=tuple(LX), z_dir=tuple(LN))
BUCKET = np.array([(127.2, -17.), (119.6, -62.3), (99.1, -115.1), (65.2, -140.9), (0., -155.9)])      # outer profile below the cylindrical rim
def affine(s, shear=0.):
    """oval stretch, shear, then from lamp axes to the car"""
    k = L['oval']; g = s.transform_geometry(b.Matrix([[1, 0, 0, 0], [0, k, -shear, -5.2*shear], [0, 0, 1, 0]])); g = g.solids()[0] if len(g.solids()) == 1 else g
    return LPL.location*g
V2 = lambda r, z: b.Vector(float(r), 0, float(z))
def revolve(edges): return b.Solid.revolve(b.Face(b.Wire.combine(edges)[0]), 360, b.Axis.Z)
def rev(P): return revolve(b.Wire.make_polygon([V2(*p) for p in P], close=True).edges())
def circ_edges(s, r, z): return [e for e in s.edges() if e.geom_type == b.GeomType.CIRCLE and abs(e.center().Z-z) < .02 and abs(e.radius-r) < .02]
def bucket_spline(d):
    """bucket profile, offset d inwards"""
    from scipy.interpolate import CubicSpline
    P = BUCKET; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; f = CubicSpline(u, P, bc_type=((1, [0, -1.]), (1, [-1., 0]))); w = np.linspace(0, u[-1], 15)
    p, t = f(w), f(w, 1); t /= np.linalg.norm(t, axis=1)[:, None]; q = p+d*np.c_[t[:, 1], -t[:, 0]]; q[-1, 0] = 0
    return b.Edge.make_spline([V2(*k) for k in q], tangents=[b.Vector(0, 0, -1), b.Vector(-1, 0, 0)]), q
def bucket_r(z): _, q = bucket_spline(0); return np.interp(-np.asarray(z), np.r_[0, 5.2, -q[:, 1]], np.r_[127.2, 127.2, q[:, 0]])
def lamp():
    # chrome bezel: skirt, sloping cone, rolled inner lip over the lens edge
    ring = rev([(111.5, .8), (111.5, 2.2), (114.6, 6.4), (125.5, .3), (127.2, -4.6), (127.2, -5.2), (125.5, -5.2), (123.6, -.6), (117.6, .8)])
    ring = fillet_try(ring, circ_edges(ring, 125.5, .3), 3.5); ring = fillet_try(ring, circ_edges(ring, 114.6, 6.4), 1.6)
    # lens: one sphere, 4 mm glass, turned down to a flange under the bezel lip
    top, re = 27.5, 107.6; sag = top-8.6; Rs = (re**2+sag**2)/(2*sag); zc = top-Rs; T = 4.; ri = 104.4; at = lambda R, r: zc+np.sqrt(R*R-r*r)
    lens = revolve([b.Edge.make_three_point_arc(V2(0, top), V2(55, at(Rs, 55)), V2(re, at(Rs, re)))]+[b.Edge.make_line(V2(*p), V2(*q)) for p, q in
        [((re, at(Rs, re)), (111.0, 1.5)), ((111.0, 1.5), (111.0, .5)), ((111.0, .5), (117., .5)), ((117., .5), (117., -3.2)), ((117., -3.2), (107.6, -3.2)), ((107.6, -3.2), (ri, at(Rs-T, ri)))]]
        +[b.Edge.make_three_point_arc(V2(ri, at(Rs-T, ri)), V2(55, at(Rs-T, 55)), V2(0, top-T)), b.Edge.make_line(V2(0, top-T), V2(0, top))])
    lens = fillet_try(lens, circ_edges(lens, re, at(Rs, re)), 6); lens = fillet_try(lens, circ_edges(lens, ri, at(Rs-T, ri)), 3)
    if L['flutes']:      # shallow vertical flutes inside the glass (the source only paints them); rings that follow the inner sphere, stopped short of the rim
        w, dp = 11., .9; ro = ((w/2)**2+dp**2)/(2*dp); lim = b.Pos(0, 0, 10)*b.Cylinder(97, 60); cut = lens
        for i in range(-8, 9):
            k = (b.Pos(i*w, 0, zc)*b.Rot(0, 90, 0)*b.Torus(np.sqrt((Rs-T)**2-(i*w)**2)-ro+dp, ro)) & lim; cut = cut-k
        if cut.is_valid and len(cut.solids()) == 1: lens = cut.solids()[0]
        else: print('  flutes failed')
    # bucket: 11.8 mm cylindrical rim, then the measured bowl, 1.6 mm sheet
    t = 1.6; so, _ = bucket_spline(0); si, q = bucket_spline(t); ln = lambda p, r: b.Edge.make_line(V2(*p), V2(*r))
    hous = revolve([ln((127.2-t, -5.4), (127.2, -5.4)), ln((127.2, -5.4), (127.2, -17)), so, ln((0, -155.9), q[-1]), si, ln(q[0], (127.2-t, -5.4))])
    hous = affine(hous, L['shear']); ring, lens = affine(ring), affine(lens)
    # reflector: paraboloid shell 1.2 mm, cut by the rim plane, with a flat flange under the lens
    ax = np.array(L['refl_axis']); ax /= np.linalg.norm(ax); f = L['refl_f']; PP = b.Plane(origin=tuple(L['refl_apex']), x_dir=(1, 0, 0), z_dir=tuple(ax)); r = np.linspace(0, 215, 12)
    def dish(d):
        n = np.c_[r/(2*f), -np.ones(12)]; n /= np.linalg.norm(n, axis=1)[:, None]; p = np.c_[r, r*r/(4*f)]+d*n; e = b.Edge.make_spline([V2(*k) for k in p]); z = float(p[-1, 1])
        return PP.location*revolve([e, b.Edge.make_line(e@1, V2(0, z)), b.Edge.make_line(V2(0, z), e@0)])
    below = LPL.location*(b.Pos(0, 0, -203.5)*b.Box(600, 600, 400)); fl = affine(rev([(0, -4.7), (0, -3.5), (124.2, -3.5), (124.2, -4.7)]))
    refl = ((dish(1.2) & below)+fl)-dish(0)
    # bulb on its own axis (measured), glass pear; the socket behind the reflector is ours
    BP = b.Plane(origin=tuple(L['bulb_at']), x_dir=(1, 0, 0), z_dir=tuple(L['bulb_axis'])).location
    pf = b.Edge.make_spline([V2(*k) for k in ((8.6, -13.9), (10., -4.1), (13., .5), (14.1, 12), (13.4, 22.5), (9.9, 30.7), (5.2, 33.9), (0, 34.9))], tangents=[b.Vector(0, 0, 1), b.Vector(-1, 0, 0)])
    bulb = BP*revolve([pf, ln((0, 34.9), (0, -13.9)), ln((0, -13.9), (8.6, -13.9))])
    refl = (refl-BP*(b.Pos(0, 0, 0)*b.Cylinder(15, 60))).solids(); refl = max(refl, key=lambda s: s.volume)
    sock = (BP*rev([(0, -22), (18.5, -22), (18.5, 12), (15.0, 12), (15.0, -14), (0, -14)]))-dish(1.2); sock = max(sock.solids(), key=lambda s: s.volume)
    return ring, lens, refl, hous, bulb, sock

# ---------------- pod: a tray that closes the opening round the bucket ----------------
def pod():
    t = np.linspace(0, 2*np.pi, 73)[:-1]; P, n = c(t), nrm(t); T = POD['t']; zf = POD['floor']; rv, gap, lip = MATE['pod_reveal'], MATE['pod_gap'], MATE['pod_lip']; dr = POD['draft']
    def ring(off, z): r = P+n*off; r[:, 2] = P[:, 2]+z; return r
    def fl(off, z): r = P+n*off; r[:, 2] = z; return r
    def hole(g, z):
        """bucket outline at height z of the opening frame, g mm clear"""
        Q = np.c_[10.+130*np.cos(t), -8.+145*np.sin(t), 0*t+z]; o = np.array([10., -8., z])
        for _ in range(12):
            d = glob(Q)-LO_; zz = d@LN; x, y = d@LX, d@LY+L['shear']*(zz+5.2); rho = np.hypot(x, y/L['oval']); Q[:, :2] = o[:2]+(Q[:, :2]-o[:2])*(bucket_r(zz)/rho)[:, None]
        u = np.c_[Q[:, 0]-o[0], Q[:, 1]-o[1]]; Q[:, :2] += g*u/np.linalg.norm(u, axis=1)[:, None]; return Q
    top = -gap; g = MATE['bucket_gap']; h1, h2 = hole(g, zf), hole(g, zf-9)
    h2[:, :2] = h1[:, :2]; o1 = h1.copy(); u = o1[:, :2]-o1[:, :2].mean(0); o1[:, :2] += T*u/np.linalg.norm(u, axis=1)[:, None]; o2 = o1.copy(); o2[:, 2] = zf-9; o1[:, 2] = zf-T
    w = np.linalg.norm(h1[:, :2]-fl(-rv-dr, zf)[:, :2], axis=1); print('  pod floor width min/max', w.min().round(1), w.max().round(1))
    sec = [ring(-rv, top), fl(-rv-dr, zf), h1, h2, o2, o1, fl(-rv-dr+T, zf-T), ring(-rv+T, top-T), ring(lip, top-T), ring(lip, top)]
    s = skin(np.array(sec).transpose(1, 0, 2), True); print('  pod', s.is_valid, round(s.volume))
    return s

def build():
    fit_info(); print('slat anchor fits, max mm', *(round(float(r), 2) for r in (r1, r2, r3, r4, r5)), 'pitch', round(xu_[1]-xu_[0], 2), round(xl_[1]-xl_[0], 2))
    is_slat = lambda t: len(t[1]) in (150, 155); my = lambda t: loc(t[0])[:, 1].mean()
    su = join(*[t for t in I if my(t) > 0]); sl = join(*[t for t in I if my(t) < 0 and t is not ROD and len(t[0]) != 12])
    pd = PL.location*pod(); ri, le, rf, ho, bu, so = lamp(); rd = PL.location*rod(PL.location.inverse()*pd)
    # the source rod runs through the bucket, clear of the reflector: the bucket swings on it, so give the bucket two pivot holes
    r = ROD[0]; p0, p1 = r[r[:, 0] < O[0]].mean(0), r[r[:, 0] > O[0]].mean(0); u = (p1-p0)/np.linalg.norm(p1-p0); p0 = p0-u*20
    R = np.linalg.norm(np.cross(r-p0, u), axis=1).mean(); ho = ho-b.Solid.make_cylinder(R+.3, float(np.linalg.norm(p1-p0))+20, b.Plane(origin=tuple(map(float, p0)), z_dir=tuple(map(float, u)))); ho = max(ho.solids(), key=lambda k: k.volume)
    isl = lambda n: islands(*src(n))[0]; oval = 'measured: ellipse 1.0986:1'
    P = [Part('headlight_lash_upper_left', PL.location*upper(), 'black', su, '14 slats 1.8 mm, equal pitch, measured'), Part('headlight_lash_lower_left', PL.location*lower(), 'black', sl, '13 slats 1.8 mm, equal pitch, measured'),
         Part('headlight_pivot_rod_left', rd, 'satin', ROD, 'measured; ends butt against the pod wall, passes through the bucket behind the bezel'),
         Part('headlight_pod_left', pd, 'black', None, 'rim follows the measured opening, hole follows the measured bucket; floor depth chosen', True),
         Part('headlight_ring_left', ri, 'chrome', isl('headlightL_a chrome'), oval+', 254.4 x 279.5 mm outside'), Part('headlight_lens_left', le, 'glass', isl('glassLHL_a gls_sealedbeam_014'), 'dome measured; 4 mm glass and flutes are ours (painted in the source)'),
         Part('headlight_reflector_left', rf, 'reflector', isl('headlightL_a LBK_custom_002'), 'paraboloid of revolution fitted to the source, f = 40.9 mm, 1 mm rms'),
         Part('headlight_housing_left', ho, 'black', isl('headlightL_a frame'), 'bucket profile measured; two pivot holes for the rod are ours'),
         Part('headlight_bulb_left', bu, 'white', isl('headlightLBulbs_a incandescent_1'), 'measured'), Part('headlight_bulb_socket_left', so, 'black', None, 'guessed: something has to hold the bulb', True)]
    return P+[mirror(p) for p in P]
SRC = ['hoodVent_a metalpainted_001', 'hood_a frame', 'headlightL_a chrome', 'headlightL_a LBK_custom_002', 'headlightL_a frame', 'headlightLBulbs_a incandescent_1']
CAMS = {'three': ((.35, -1, .9), (594, -1800, 450), 520), 'top': (tuple(LN), (594, -1810, 460), 420), 'low': ((-.3, -1, .55), (594, -1925, 410), 260), 'side': ((1, -.35, .5), (600, -1810, 460), 420)}
if __name__ == '__main__':
    a = sys.argv[1:]
    if 'pic' not in a: run_group('headlights', build(), bop='fast' not in a)
    if 'nopic' not in a: compare('hl2', 'headlights', {k: v for k, v in CAMS.items() if not [x for x in a if x in CAMS] or k in a}, SRC, samples=10, res=(1000, 750), show_panels=False)
