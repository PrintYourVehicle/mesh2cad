"""Rear exterior details of the Miura P400: engine louvres, grille, tail lamps, plate and its lamps, boot lock, exhaust.
Run:  python3 parts/rear.py [part-name-prefix ...] [--fast]      writes out/rear.step (all parts) and checks the read-back."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import *; import bpy, build123d as b      # bpy first: it provides mathutils for the distance checks
from build123d import Vector as Vec, Plane, Axis

MATE = dict(  # mm, everything that sets how a part meets a body panel
    grille_gap=-1.8,     # (0.6 in the source; negative tucks it behind the panel; -1.2, -1.5, -1.9 and -2.1 made a face SolidCraft 0.76 refuses) grille surround <-> edge of the body opening GRILLE_EDGE
    lamp_gap=.0,         # tail lamp gasket sits on the body: + grows the gasket outline LAMP_EDGE
    lamp_flange=7.,      # hidden gasket flange behind the panel, 4 to 6.5 mm below the skin
    lamp_embed=10.,      # how far the gasket runs back into the body opening
    louvre_side=0.)      # + widens every louvre at its ends

def sk(edges): return b.make_face(b.Wire(edges) if not isinstance(edges, b.Wire) else edges)
def xz(face): return face                                     # outlines are drawn directly in the x-z plane at y = 0
def P(x, z, y=0): return (x, y, z)
def ext(face, y0, y1): return b.extrude(b.Pos(0, y0, 0) * face, amount=y1 - y0, dir=(0, 1, 0))
def solid1(s):
    """largest-first solids of a boolean result; asserts there is exactly one"""
    q = b.Shape.cast(s.wrapped).solids() if hasattr(s, 'wrapped') else [x for i in s for x in i.solids()]
    assert len(q) == 1, [(round(x.volume), str(x.bounding_box())) for x in q]; return q[0]
def try_fillet(s, edges, *radii):
    for r in radii:
        try:
            q = b.fillet(edges, r)
            if q.is_valid: return q
        except Exception: pass
    print('  fillet skipped', radii, len(edges)); return s

# ---------------------------------------------------------------- engine-cover louvres
def louvres():
    C = [c for c in islands(*src('bumperRCustom_a blkplastic_mgl')) if c[0][:, 1].max() < 1800]
    C.sort(key=lambda c: c[0][:, 1].min()); out = []; T = 2.5
    def crown(X, Z):                       # even polynomial through the measured crown: symmetric, no facets
        A = np.stack([X**0, (X/500)**2, (X/500)**4, (X/500)**6], 1); c = np.linalg.lstsq(A, Z, rcond=None)[0]
        return (lambda x: c[0]+c[1]*(x/500)**2+c[2]*(x/500)**4+c[3]*(x/500)**6), (lambda x: (2*c[1]*(x/500)+4*c[2]*(x/500)**3+6*c[3]*(x/500)**5)/500)
    def bez(S, n=8):                       # one polynomial arc per crown, so lofts through many sections share their (empty) knot vector
        from math import comb
        u = np.linspace(0, 1, len(S)); M_ = np.stack([comb(n, i)*u**i*(1-u)**(n-i) for i in range(n+1)], 1)
        C_ = np.linalg.lstsq(M_[:, 1:-1], S-M_[:, :1]*S[0]-M_[:, -1:]*S[-1], rcond=None)[0]; return np.vstack([S[:1], C_, S[-1:]])
    def section(y, f, df, xe, r, h, dz=0):
        """closed outline at y: crowned top, corner radius r, side flange h deep; T thick. Same edge count at every station."""
        def rail(x_side, r, off, h):
            # corner centre so the arc is tangent to the crown (offset by off) and to the vertical side
            x0 = x_side - r
            for _ in range(30):
                s = df(x0); n = np.array([-s, 1])/np.hypot(s, 1); x0 += .7*((x_side-r) - (x0 + (-off-r)*n[0]))
            s = df(x0); n = np.array([-s, 1])/np.hypot(s, 1); t = np.array([x0, f(x0)+dz]) - off*n; c = t - r*n
            a0 = np.arctan2(n[1], n[0]); m = c + r*np.array([np.cos(a0/2), np.sin(a0/2)])
            xs = np.linspace(-x0, x0, 41); S = np.array([[x, f(x)+dz] - off*np.array([-df(x), 1])/np.hypot(df(x), 1) for x in xs]); tv = np.array([1, s])/np.hypot(1, s)
            return S, t, m, np.array([x_side, c[1]]), np.array([x_side, h]), tv
        zb = f(xe)+dz-h; o = rail(xe, r, 0, zb); i = rail(xe-T, r-T, T, zb); q = lambda p, s=1: (float(s*p[0]), float(y), float(p[1]))
        def side(R):
            S, t, m, e, bt, tv = R
            return [b.Line(q(bt, -1), q(e, -1)), b.ThreePointArc(q(e, -1), q(m, -1), q(t, -1)),
                    b.Bezier(*[q(p) for p in bez(S)]), b.ThreePointArc(q(t), q(m), q(e)), b.Line(q(e), q(bt))]
        E = side(o)+[b.Line(q(o[4]), q(i[4]))]+side(i)+[b.Line(q(i[4], -1), q(o[4], -1))]
        return b.Wire(E)
    for k, (V, F) in enumerate(C):
        yr = V[:, 1].max(); rr = V[(V[:, 1] > yr-.12)]; xmax = V[:, 0].max()
        if k: fr = V[V[:, 1] < V[:, 1].min()+4]
        else: fr = V[(V[:, 1] > 892) & (V[:, 1] < 895)]
        yf = fr[:, 1].mean() if k == 0 else np.median(fr[:, 1])
        xr = rr[:, 0].max(); xf = fr[:, 0].max()-.5
        g = crown(rr[np.abs(rr[:, 0]) < xr-13][:, 0], rr[np.abs(rr[:, 0]) < xr-13][:, 2]); h = crown(fr[np.abs(fr[:, 0]) < xf-9][:, 0], fr[np.abs(fr[:, 0]) < xf-9][:, 2])
        d = MATE['louvre_side']
        if k:
            front = section(yf, *h, xf+d, 4.5, 6.); rear = section(yr, *g, xr+d, 12., 25.); s = b.Solid.loft([front, rear], ruled=True)
        else:      # the first slat has a rolled leading edge: the straight slat line runs into a parabola 5.2 mm deep over the first 14 mm
            y0 = V[:, 1].min(); y1 = y0+14.3; S = []
            for y in [*np.linspace(y0, y1, 6), yr]:
                t = (y-yf)/(yr-yf); mix = lambda a, c: a+(c-a)*t; xe = mix(xf, xr)+d
                S.append(section(y, lambda x: mix(h[0](x), g[0](x)), lambda x: mix(h[1](x), g[1](x)), xe, mix(4.5, 12.), mix(6., 25.), -5.2*(max(0, y1-y)/14.3)**2))
            s = solid1(b.Solid.loft(S[:6]) + b.Solid.loft(S[5:], ruled=True))
        out.append(Part(f'engine_louvre_{k+1}', s, 'black', (V, F), 'Crown, ends and pitch measured; mesh slats taper from 0 to 2.5 mm, made 2.5 mm constant; side flange runs out to 6 mm at the front.'))
    return out

# ---------------------------------------------------------------- rear grille
M = .545                                                       # lean of the rear face: dy/dz
NRM = Vec(0, 1, -M).normalized()
def slab(ya, ka, yb, kb, z0=60, z1=460):
    """region between two leaning, crowned faces y = y? + M (z-250) - k x^2 (arcs in plan, straight in the lean direction)"""
    X = 800; f = lambda y, k, x: (x, y+M*(z0-250)-k*x*x, z0)
    E = [b.ThreePointArc(f(ya, ka, -X), f(ya, ka, 0), f(ya, ka, X)), b.Line(f(ya, ka, X), f(yb, kb, X)), b.ThreePointArc(f(yb, kb, X), f(yb, kb, 0), f(yb, kb, -X)), b.Line(f(yb, kb, -X), f(ya, ka, -X))]
    return b.extrude(sk(E), amount=(z1-z0)*np.hypot(1, M), dir=(0, M, 1))
PANEL, HONEY, RIM, DUCT = (2036.5, 1.0e-5), (2053.5, 1.0e-5), (2065.5, 1.84e-5), (1974., 1.2e-5)      # y at z = 250, plan crown
def grille_edge():
    """named curve GRILLE_EDGE: half outline of the body opening in x-z, fitted to the source body lip (same loop as the source surround)"""
    side = [(746.4, 326.), (736.2, 287.8), (721.2, 252.3), (699.1, 219.6), (674.4, 196.8), (647., 180.2), (616., 170.2), (586., 166.2), (548., 165.)]
    return dict(top=338., side=side, bottom=165., corner=3.)
def d_face(top, side, bottom, corner):
    xt = side[0][0]+(top-side[0][1])*.22
    def half(s):
        S = [(s*x, 0, z) for x, z in side]; t0 = Vec(-s*.22, 0, -1); return b.Spline(*S, tangents=[t0, (-s, 0, 0)])
    E = [b.Line((-xt, 0, top), (xt, 0, top)), b.Line((xt, 0, top), P(*side[0])), half(1), b.Line(P(*side[-1]), (-side[-1][0], 0, side[-1][1])), half(-1), b.Line((-side[0][0], 0, side[0][1]), (-xt, 0, top))]
    f = sk(E); return f if not corner else b.fillet([v for v in f.vertices() if v.Z > top-.1], corner)
def grille():
    g = MATE['grille_gap']; E = grille_edge()
    outer = d_face(E['top']-g, [(x-g*np.cos(a), z+g*np.sin(a)) for (x, z), a in zip(E['side'], np.linspace(.2, np.pi/2, len(E['side'])))], None, E['corner'])
    ins = [(728.5, 311.), (720.5, 283.), (701.5, 243.5), (677., 213.8), (650., 194.), (622., 181.), (592., 173.4), (565., 171.), (540., 170.5)]
    inner = d_face(322.5, ins, None, 5.)
    F_, Pn, D = RIM, PANEL, DUCT
    D_ = lambda f: ext(f, 1800, 2200)
    # everything above the inclined step line is a shallow tray, below it is the deep recess
    def above(o): z = lambda x: 211.5+abs(x)*.043+o; return ext(sk(b.Polyline((-900, 0, z(900)), (0, 0, z(0)), (900, 0, z(900)), (900, 0, 500), (-900, 0, 500), close=True).edges()), 1750, 2250)
    def below(o): z = lambda x: 211.5+abs(x)*.043+o; return ext(sk(b.Polyline((-900, 0, z(900)), (0, 0, z(0)), (900, 0, z(900)), (900, 0, 50), (-900, 0, 50), close=True).edges()), 1750, 2250)
    t = 2.5
    body = D_(outer) & (slab(Pn[0]-t, Pn[1], *F_) + (slab(D[0]-t, D[1], *F_) & below(t)))
    s = body - (D_(inner) & slab(*Pn, F_[0]+60, F_[1])) - (D_(inner) & slab(*D, F_[0]+60, F_[1]) & below(0))
    s = solid1(s)
    c = [e for e in s.edges() if abs(e.center().Y-(F_[0]+M*(e.center().Z-250)-F_[1]*e.center().X**2)) < 6 and e.length > 200 and e.center().Z > 100 and abs(e @ .5 - Vec((e @ .5).X, F_[0]+M*((e @ .5).Z-250)-F_[1]*(e @ .5).X**2, (e @ .5).Z)) < .3]
    s = solid1(try_fillet(s, c, 2., 1.5, 1.))
    C = islands(*src('bumperRCustom_a blkplastic_mgl'))[0]
    surround = Part('rear_grille_surround', s, 'black', C, 'Outline, band width, lean, back panel and lower recess measured; 2.5 mm wall assumed.')
    # honeycomb: hexagonal cells on the leaning plane, drafted, cut out of a plate that keeps a 2.5 mm border
    pl = Plane(origin=(0, HONEY[0]+M*(275-250), 275), x_dir=(1, 0, 0), z_dir=NRM)          # local y runs DOWN or up the lean; symmetric cells
    up = 1 if pl.y_dir.Z > 0 else -1; px, ph, fl = 110.4, 44.5*np.hypot(1, M), 89.
    plate_in = b.offset(inner, -.4); hole_lim = b.offset(plate_in, -2.5)
    proj = lambda f: b.extrude(b.Pos(0, 1800, 0)*f, amount=400, dir=(0, 1, 0))
    plate = proj(plate_in) & slab(PANEL[0]+.4, PANEL[1], *HONEY)
    cells = []
    def hexw(w, off):
        a, c, h = fl/2-w*.55, (px-fl)+fl/2-w*1.15, ph/2-w
        return [(-a, h), (a, h), (c, 0), (a, -h), (-a, -h), (-c, 0)]
    for i in range(-7, 8):
        for j in range(-4, 3):
            cx = i*px; cy = up*((j+.5)*ph + (ph/2 if i % 2 else 0)); zc = 275+(j+.5+(.5 if i % 2 else 0))*44.5
            if zc < 135 or zc > 362: continue
            w = [b.Wire(b.Polyline(*[pl.offset(o).from_local_coords((float(cx+x), float(cy+y), 0)) for x, y in hexw(q, 0)], close=True).edges()) for o, q in ((12, 2.0-.5), (-34, 2.0-.5-.045*46+1.2))]
            cells.append(b.Solid.loft(w, ruled=True))
    lim = proj(hole_lim); s = plate
    s = s - [q for c in cells for q in (c & lim).solids()]
    s = solid1(s)
    honey = Part('rear_grille_honeycomb', s, 'black', src('bumperRHoneycomb metalpainted_001|bumperrhoneycomb_a'), 'Cell pitch 110.4 x 44.5 mm, web width and depth measured and made regular; a 2.5 mm border is added so the cut cells stay joined.')
    return [surround, honey]
def dome_head(r, h, stem):
    """domed fastener along +Z, seated at z = 0"""
    R = (r*r+h*h)/(2*h); w = b.Wire([b.Line((0, 0, -stem), (r, 0, -stem)), b.Line((r, 0, -stem), (r, 0, .4)), b.ThreePointArc((r, 0, .4), (R*np.sin(np.arcsin(min(1, r/R))/2), 0, .4+h-R+R*np.cos(np.arcsin(min(1, r/R))/2)), (0, 0, .4+h)), b.Line((0, 0, .4+h), (0, 0, -stem))])
    return b.revolve(sk(w), Axis.Z)
def fasteners():
    I = islands(*src('bumperR_a chrome')); out = []
    for n, k, r, h, note in (('grille_screws', 12, 2.9, 1.8, '15 small heads round the grille; positions and size measured'), ('valance_rivets', 9, 7.4, 2.2, '8 domed heads by the exhaust cut-outs; positions and size measured')):
        S = [i for i in I if len(i[0]) == k]; so = []
        for V, F in S:
            c = V.mean(0); T = np.array(tris(F)); a = V[T]; nn = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]).sum(0); nn /= np.linalg.norm(nn)
            t = (V@nn).max(); base = c+nn*(t-(c@nn)-h-.4); so.append(b.Plane(origin=tuple(base), z_dir=tuple(nn)).location*dome_head(r, h, 2.5))
        out.append(Part(n, b.Compound(so), 'chrome', join(*S), note))
    return out

# ---------------------------------------------------------------- tail lamps
def lamp_edge():
    """named curve LAMP_EDGE: outline of the lamp opening in x-z (left side), straight sides, true radii, one spline for the sweep"""
    L1 = b.Line((560, 0, 491.9), (480.2, 0, 492.0)); L2 = b.Line((480.2, 0, 492.0), (479.8, 0, 371.)); L3 = b.Line((479.8, 0, 371.), (706., 0, 370.9))
    s = b.Spline((560, 0, 491.9), (641.4, 0, 490.3), (688.2, 0, 485.), (717.9, 0, 469.8), (735.9, 0, 444.5), (746.4, 0, 413.8), (747.9, 0, 396.), (742.6, 0, 380.3), (728., 0, 372.7), (706., 0, 370.9), tangents=[(1, 0, -.004), (-1, 0, 0)])
    f = sk([L1, L2, L3, s]); f = b.fillet([v for v in f.vertices() if v.X < 485], 21)
    return b.offset(f, MATE['lamp_gap']) if MATE['lamp_gap'] else f
def surf(fun, x=(465, 765), z=(355, 510), n=9):
    return b.Face.make_surface_from_array_of_points([[Vec(X, fun(X, Z), Z) for Z in np.linspace(*z, n)] for X in np.linspace(*x, n)], tol=.002)
# lens outline in x-z as pairs (rim, front edge) of (x, y, z): straight inboard side, bottom and top, one fair spline round the outboard end
LAMP_TOP = ((512.2, 2091., 477.3), (513.9, 2148.4, 473.7)); LAMP_BOT = ((510.7, 2071.2, 382.2), (512.8, 2138.3, 388.8)); LAMP_IN = ((493.4, 2082., 428.), (499.5, 2143.5, 428.))
LAMP_END = [((641., 2086.1, 473.7), (640.3, 2143.4, 469.5)), ((675.6, 2084.6, 470.7), (674.5, 2141.8, 466.6)), ((692.6, 2083., 466.1), (692., 2140.6, 461.4)), ((708.6, 2080., 456.), (707.8, 2138.7, 450.2)),
            ((718., 2077.5, 445.), (712.6, 2137.9, 444.4)), ((727.6, 2074., 428.3), (721.8, 2135.5, 428.4)), ((733.2, 2070.3, 410.5), (727.8, 2133.4, 411.8)), ((734.5, 2067.7, 398.2), (729., 2131.9, 400.)),
            ((732.2, 2065.7, 390.3), (727.1, 2131.3, 394.6)), ((727.7, 2064.8, 385.3), (723.6, 2131.1, 391.2)), ((721., 2064.7, 382.6), (717.5, 2130.9, 388.7)), ((710., 2065.2, 382.05), (707., 2131.2, 388.1))]
def lamp_outline(y, d=0., at_y=None):
    """closed wire of the lens skirt in the plane y, offset d mm inwards, drawn at at_y; always line, arc, line, arc, line, spline"""
    e = lambda p: np.array([p[0][k]+(p[1][k]-p[0][k])*(y-p[0][1])/(p[1][1]-p[0][1]) for k in (0, 2)]); ya = y if at_y is None else at_y; q = lambda p: (float(p[0]), ya, float(p[1]))
    E = smooth_resample(np.array([e(p) for p in LAMP_END]), 60, .35); T, Bt, xl = e(LAMP_TOP), e(LAMP_BOT), e(LAMP_IN)[0]
    tt = (E[0]-T)/np.linalg.norm(E[0]-T); tb = (Bt-E[-1])/np.linalg.norm(Bt-E[-1]); tg = np.gradient(E, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; tg[0], tg[-1] = tt, tb
    nin = np.stack([tg[:, 1], -tg[:, 0]], 1); E = (E+d*nin)[np.linspace(0, 59, 13).round().astype(int)]; r1, r2 = 10.5-d, 8.5-d; x0 = xl+d
    def corner(p, t, r):      # circle tangent to the side x = x0 and to the line p + s t (t points away from the side)
        n = np.array([-t[1], t[0]]); n = n if n[1]*(430-p[1]) > 0 else -n; c = np.array([x0+r, 0.]); c[1] = p[1]+(r-(c[0]-p[0])*n[0])/n[1]; a = c-r*n; m = -n+np.array([-1., 0]); return a, c+r*m/np.linalg.norm(m), np.array([x0, c[1]])
    a1, m1, s1 = corner(E[0], tt, r1); a2, m2, s2 = corner(E[-1], -tb, r2)
    return b.Wire([b.Line(q(s2), q(s1)), b.ThreePointArc(q(s1), q(m1), q(a1)), b.Line(q(a1), q(E[0])), b.Spline(*map(q, E), tangents=[(tt[0], 0, tt[1]), (tb[0], 0, tb[1])]), b.Line(q(E[-1]), q(a2)), b.ThreePointArc(q(a2), q(m2), q(s2))])
def lamp_loft(d=0., y0=2040., y1=2165.): return b.Solid.loft([lamp_outline(y0, d), lamp_outline(y1, d)], ruled=True)
def tail_lamp():
    g = islands(*src('bumperR_a rubber_smooth')); g = [i for i in g if len(i[0]) > 150 and i[0][:, 0].min() > 0][0]
    L = max(boundary_loops(*g), key=lambda l: np.ptp(l[:, 0])); X, Z = (L[:, 0]-614)/134, (L[:, 2]-431)/61
    A = lambda X, Z: np.stack([X*0+1, X, Z, X*X, X*Z, Z*Z], -1); c = np.linalg.lstsq(A(X, Z), L[:, 1], rcond=None)[0]
    c = np.array(c); f0 = lambda x, z: float(A(np.array((x-614)/134), np.array((z-431)/61))@c)
    print('  lamp seat surface rms mm', round(float(np.sqrt(np.mean((A(X, Z)@c-L[:, 1])**2))), 2))
    before = lambda fun: b.extrude(surf(fun), amount=-260, dir=(0, 1, 0))
    O = lamp_edge(); inset = lambda d: b.offset(O, -d); IN = inset(8.6); full = lambda f: ext(f, 1950, 2200)      # every outline is offset straight from LAMP_EDGE
    ring = (full(O)-full(IN)) & (before(lambda x, z: f0(x, z)+2.6) - before(lambda x, z: f0(x, z)-MATE['lamp_embed']))
    ring = solid1(ring); fl = MATE['lamp_flange']      # hidden flange behind the panel, so a slightly large opening never shows a gap
    if fl: ring = solid1(ring + ((full(b.offset(O, fl))-full(inset(4))) & (before(lambda x, z: f0(x, z)-4.) - before(lambda x, z: f0(x, z)-6.5))))
    top = [e for e in ring.edges() if e.length > 25 and abs((e@.5).Y-f0((e@.5).X, (e@.5).Z)-2.6) < .3]
    ring = solid1(try_fillet(ring, top, 2.2, 1.8, 1.2))
    out = [Part('tail_lamp_gasket_left', ring, 'rubber', g, 'Outline and 9 mm section measured.')]
    # a sealing lip from the gasket to the lens skirt closes the 5 to 10 mm slot between them, 7 mm below the gasket face
    lip = (full(inset(7)) - lamp_loft(0)) & (before(lambda x, z: f0(x, z)-7.) - before(lambda x, z: f0(x, z)-9.5)); ring = solid1(ring+lip)
    out = [Part('tail_lamp_gasket_left', ring, 'rubber', g, 'Outline and 9 mm section measured; the recessed 2.5 mm lip that closes the slot round the lens is added (the source is open there).')]
    # everything below is measured on the taillightL_a / glassLTL_a objects
    FACE = lambda x, z, o=0.: (lambda X, Z: 2141.72-4.37*X+5.19*Z-.22*X*X-.07*X*Z-.09*Z*Z+o)((x-614)/120, (z-430)/45)      # lens front, 0.05 mm fit
    RIMP = lambda x, z, o=0.: 2078.06-4.04*(x-614)/120+9.19*(z-430)/45+o                                                        # plane of the rim, 0.6 mm fit
    JZ = lambda x: 427.55+.0038*(x-500)                                                                                         # red | amber joint
    tilt = lambda o, up: b.extrude(sk(b.Polyline((400, 1950, JZ(400)+o), (800, 1950, JZ(800)+o), (800, 1950, JZ(800)+o+up), (400, 1950, JZ(400)+o+up), close=True).edges()), amount=300, dir=(0, 1, 0))
    WL = 2.5; o_ = solid1(lamp_loft(0) & (before(FACE) - before(RIMP)))
    o_ = solid1(try_fillet(o_, [e for e in o_.edges() if all(abs((e@t).Y-FACE((e@t).X, (e@t).Z)) < .1 for t in (.1, .5, .9))], 1.8, 1.4, 1.))
    lens = solid1(o_ - ((lamp_loft(WL) - tilt(0, 1.1)) & before(lambda x, z: FACE(x, z, -WL))))
    RL = lambda d, r: b.Pos(526.4, 0, 428.6)*b.Rot(90, 0, 0)*b.RectangleRounded(48.-2*d, 58.2-2*d, r)      # reversing lamp outline
    lens = lens - full(RL(2.4, 2.4))
    ax = Vec(4.37/120, 1, -5.19/45).normalized(); SC = [(516.8, 462.9), (519.8, 395.6), (710., 427.9)]; at = lambda x, z: Plane(origin=(x, FACE(x, z), z), x_dir=(1, 0, .0364), z_dir=ax).location
    for x, z in SC: lens = lens - at(x, z)*b.Cylinder(1.8, 12)
    red, amber = solid1(lens & tilt(.1, 90)), solid1(lens & tilt(-.1, -90))
    S = lambda n: islands(*src(n))[0]; ls = 'glassLTL_a gls_ridgesCH1_003_custom_'
    n = 'Outline, skirt draft, front curve and joint measured; 2.5 mm wall assumed. The red half is closed along the joint by an assumed 1 mm floor. Moulded inner ribs are left off.'
    out += [Part('tail_lamp_lens_red_left', red, 'lens_red', S(ls+'red'), n), Part('tail_lamp_lens_amber_left', amber, 'lens_amber', S(ls+'amber'), n)]
    # reversing lamp lens: 3.6 mm proud, rounded shoulder, a plug through the window in the coloured lens
    rv = full(RL(0, 4.3)) & (before(lambda x, z: FACE(x, z, 3.6)) - before(FACE)); rv = solid1(rv)
    rv = solid1(try_fillet(rv, [e for e in rv.edges() if abs((e@.5).Y-FACE((e@.5).X, (e@.5).Z)-3.6) < .1], 2.8, 2.2, 1.5))
    rv = solid1(rv + (full(RL(2.55, 2.25)) & (before(lambda x, z: FACE(x, z, .2)) - before(lambda x, z: FACE(x, z, -WL))))); rv = solid1(rv - (full(RL(5, 1.2)) & (before(lambda x, z: FACE(x, z, 1.1)) - before(lambda x, z: FACE(x, z, -9)))))
    out.append(Part('tail_lamp_reversing_lens_left', rv, 'lens_clear', S('glassLTL_a gls_patternCH1_003'), 'Outline, position and height above the lens measured; plug and 2.5 mm wall assumed.'))
    sc = solid1(dome_head(3.6, 1.05, .0) + b.Pos(0, 0, -4)*b.Cylinder(1.5, 8.2)) - b.Pos(0, 0, 1.35)*b.Box(.9, 9, 1.3)
    out.append(Part('tail_lamp_screws_left', b.Compound([at(x, z)*b.Rot(0, 0, a)*solid1(sc) for (x, z), a in zip(SC, (25, -40, 70))]), 'chrome', src('glassLTL_a screw_002'), 'Three 7.2 mm lens screws, positions and head size measured; slot and shank assumed.'))
    # housing: outline of the rim carried straight back, closed at the back, two bulb sockets
    YB = 2012.; prism = lambda d, y0: b.extrude(sk(lamp_outline(2078., d, at_y=y0).edges()), amount=2120-y0, dir=(0, 1, 0)); rim = before(RIMP)
    h = (prism(0, YB) - prism(2., YB+2)) & rim; tube = lambda x, z, r, y0, y1: b.Pos(x, (y0+y1)/2, z)*b.Rot(90, 0, 0)*b.Cylinder(r, y1-y0)
    BU = [('upper', 615.2, 455.7, 2023.9), ('lower', 615.2, 409.9, 2009.8)]
    for _, x, z, y in BU: h = h + tube(x, z, 7.6, YB, y+4)
    for _, x, z, y in BU: h = h - tube(x, z, 5.6, YB-5, 2080)
    out.append(Part('tail_lamp_housing_left', solid1(h), 'black', S('taillightL_a frame'), 'Rim outline, rim plane and depth measured (back wall 4 mm deeper so the lower reflector clears it); 2 mm wall, bulb sockets assumed.'))
    # reflectors: one measured plan curve carried up the 15.6 degree lean, split by the divider under the lens joint
    PC = np.array([(400, 2063.4), (485, 2055.3), (558, 2048.3), (572, 2039.2), (584, 2031.3), (598, 2026.3), (615, 2023.6), (632, 2023.8), (648, 2028.4), (663.5, 2036.9), (675.5, 2045.2), (745, 2043.3), (830, 2041)])      # y on z = 412
    from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d
    gx = np.arange(400, 830, .5); gy = gaussian_filter1d(PchipInterpolator(*PC.T)(gx), 6); py = lambda x: float(np.interp(x, gx, gy)); XV = np.linspace(540, 692, 39)      # 3 mm smoothing rounds the trough's edges
    K = .272; Z0, Z1 = 370., 490.
    q = lambda x, y: (float(x), float(y)+K*(Z0-412), Z0)
    def plan(o): sl = lambda x: (1, (py(x+.5)-py(x-.5)), 0); return [b.Line(q(485, py(485)+o), q(540, py(540)+o)), b.Spline(*[q(x, py(x)+o) for x in XV], tangents=[sl(540), sl(692)]), b.Line(q(692, py(692)+o), q(745, py(745)+o))]
    def behind(o):
        return b.extrude(sk(plan(o)+[b.Line(q(745, py(745)+o), q(745, 1900)), b.Line(q(745, 1900), q(485, 1900)), b.Line(q(485, 1900), q(485, py(485)+o))]), amount=(Z1-Z0)*np.hypot(1, K), dir=(0, K, 1))
    bh = behind(0); sh = b.extrude(sk(plan(0)+plan(-1.5)+[b.Line(q(e, py(e)), q(e, py(e)-1.5)) for e in (485, 745)]), amount=(Z1-Z0)*np.hypot(1, K), dir=(0, K, 1)) & prism(2.15, YB+2.1); dz = lambda o, up: b.Pos(0, 0, 1.6)*tilt(o, up)      # divider about 1.6 mm above the joint line, as measured
    for k, (side, x, z, y) in enumerate(BU):
        r = sh & (dz(1.05, 90) if k == 0 else dz(-.5, -90)); r = solid1(r - tube(x, z, 9.3, 1990, 2100))
        out.append(Part(f'tail_lamp_reflector_{side}_left', r, 'reflector', S('taillightL_a LBK_smoothChrome_'+('hl_br' if k == 0 else 'turn')), 'Trough curve and lean measured, both troughs share one curve; 1.5 mm wall and bulb hole assumed.'))
    ch = ((prism(2.1, YB+2) - prism(3.1, YB+2)) & before(lambda x, z: RIMP(x, z, -.05))) + (prism(2.6, YB+2) & before(lambda x, z: 2105.5-.031*(x-610)) & dz(-.45, 1.5))
    ch = solid1(ch & lamp_loft(WL+.2) - bh)
    out.append(Part('tail_lamp_chamber_left', ch, 'chrome', src('taillightL_a chrome'), 'Bright liner from rim to reflectors and the divider between the red and amber chambers, measured; 1 and 1.5 mm walls assumed.'))
    for side, x, z, y in BU:      # measured radii along the bulb axis
        w = b.Wire([b.Line((0, 0, 0), (5.3, 0, 0)), b.Line((5.3, 0, 0), (5.3, 0, 6)), b.Spline((5.3, 0, 6), (8.1, 0, 10), (8.7, 0, 15), (8.7, 0, 20), (6.2, 0, 27.8), (0, 0, 30.4), tangents=[(.5, 0, 1), (-1, 0, 0)]), b.Line((0, 0, 30.4), (0, 0, 0))])
        out.append(Part(f'tail_lamp_bulb_{side}_left', b.Pos(x, y, z)*b.Rot(-90, 0, 0)*solid1(b.revolve(sk(w), Axis.Z)), 'glass', S('taillightLBulbs_a gls_lightBulb_custom_0'+('1' if side == 'upper' else '2')), 'Size and position measured.'))
    return out+[mirror(p) for p in out]

# ---------------------------------------------------------------- plate, bracket, plate lamps
TP = .2465                                                                       # lean of the plate dy/dz
PLATE = Plane(origin=(0, 2130.2, 373.), x_dir=(1, 0, 0), z_dir=(0, 1, -TP))        # origin on the plate's back face, z outwards (rear)
def plate():
    U = PLATE if PLATE.y_dir.Z > 0 else Plane(PLATE.origin, x_dir=(-1, 0, 0), z_dir=PLATE.z_dir)
    put = lambda s: U.location*s; W, H = 297.4, 148.9
    r = lambda w, h, rr: b.RectangleRounded(w, h, rr)
    s = b.extrude(r(W, H, 11), 1.2)+(b.Pos(0, 0, 1.2)*b.extrude(r(W-6, H-6, 8)-r(W-12, H-12, 5.5), 1.2)); s = solid1(s); holes = [(-101, 47), (101, 47)]
    for x, y in holes: s = s-b.Pos(x, y, 0)*b.Cylinder(3.3, 10)
    s = solid1(s); base = src('PlateJPN_White301_a JPN_Plate_base'); P_ = [Part('number_plate_blank', put(s), 'white', base, 'Source size and position (297 x 149 mm), registration left off; 1.2 mm with a raised rim.')]
    # bracket: two uprights with hooks under the plate, a cross bar, two feet to the body
    br = []
    for x in (-102.2, 102.2):
        br += [b.Pos(x, 0, -1.15)*b.Box(18, 149.5, 2), b.Pos(x, -75.6, 1.0)*b.Box(18, 1.8, 6.3), b.Pos(x, -72.6, 3.3)*b.Box(18, 7.8, 1.7), b.Pos(x, 8, -7.5)*b.Box(18, 22, 12.)]
    br += [b.Pos(0, 0, -1.15)*b.Box(279, 18, 2)]
    s = br[0]
    for q in br[1:]: s = s+q
    for x, y in holes: s = s-b.Pos(x, y, 0)*b.Cylinder(3.3, 10)
    P_.append(Part('number_plate_bracket', put(solid1(s)), 'steel', select(src('JPN_PlateBracket_a JPN_Plate_Bolt_metal'), lambda c: True), 'Uprights, hooks and cross bar measured; the source legs are loose sheets, replaced by two solid feet.'))
    for x, y in holes:
        hd = b.Pos(0, 0, 1.25)*dome_head(9., 3., .0)+b.Pos(0, 0, -2.)*b.Cylinder(3., 7); cut = b.Pos(0, 0, 4.6)*b.Box(2., 30, 2.4)
        P_.append(Part(f'number_plate_bolt_{"left" if x*U.x_dir.X > 0 else "right"}', put(b.Pos(x, y, 0)*solid1(hd-cut)), 'chrome', None, 'Position measured on the source plate; plain slotted dome head instead of the Japanese seal.', True))
    return P_
def plate_lamp():
    yz = lambda pts: sk(b.Polyline(*[(0, y, z) for y, z in pts], close=True).edges())
    prof = [(2096, 344.2), (2183., 339.7), (2191.6, 420.4), (2122.3, 424.8)]
    def box(o, x0, x1, back=0):
        f = yz(prof); f = b.offset(f, -o, kind=b.Kind.INTERSECTION) if o else f; return b.Pos(x0, 0, 0)*b.extrude(f, amount=x1-x0, dir=(1, 0, 0))
    s = box(0, 156, 185.6); s = solid1(s)
    wedge = lambda o: b.extrude(sk(b.Polyline((150, 2183.6-o, 330), (190, 2175.4-o, 330), (190, 2000, 330), (150, 2000, 330), close=True).edges()), amount=120, dir=(0, 8.6, 80.7))
    s = solid1(s & wedge(0))
    E = [e for e in s.edges() if ((e@.5).X > 184 and (e@.5).Y > 2130) or ((e@.5).Y > 2172 and 158 < (e@.5).X < 183 and abs((e@0).X-(e@1).X) > 10)]; s = solid1(try_fillet(s, E, 4.5, 4, 3))
    s = solid1(s-(box(2.2, 158.2, 183.4) & wedge(2.2))-b.extrude(yz([(2060, 330), (2107, 330), (2128, 440), (2060, 440)]), amount=400, dir=(1, 0, 0)))
    # window in the inner wall, lens, gasket, hood lip: one rounded slot, leaning like the housing
    t = .0725; c = (2164.7, 380.4); slot = lambda w, h, r: Plane(origin=(0, c[0], c[1]), x_dir=(0, 1, -t), z_dir=(1, 0, 0)).location*b.RectangleRounded(w, h, r)
    pr = lambda f, x0, x1: b.Pos(x0, 0, 0)*b.extrude(f, amount=x1-x0, dir=(1, 0, 0))
    s = solid1(s-pr(slot(18.6, 74.6, 3.5), 150, 160))
    lip = pr(slot(33.5, 80.5, 5)-slot(27.4, 90, 1), 143.4, 156.6) & (b.Pos(150, 2200, 380)*b.Box(40, 60, 200))
    lip = max(lip.solids(), key=lambda q: q.volume); s = solid1(s+lip)
    N = islands(*src('bumperRCustom_a blkplastic_mgl')); R = src('bumperR_a rubber_smooth'); s_src = join(*[i for i in N if i[0][:, 0].min() > 140 and i[0][:, 1].min() > 2090])
    lens = pr(slot(17.8, 73.8, 3.2), 149.2, 160.)+pr(slot(21., 77., 4.5), 151.2, 153.8); lens = solid1(lens); face = [e for e in lens.edges() if abs((e@.5).X-149.2) < .01]; lens = solid1(try_fillet(lens, face, 2.2, 1.5))
    gk = solid1(pr(slot(24.8, 80.6, 5.5)-slot(18.6, 74.6, 3.5), 153.9, 155.9))
    note = 'Housing, lens and gasket sizes measured; 2.2 mm walls assumed.'
    out = [Part('plate_lamp_housing_left', s, 'black', s_src, note), Part('plate_lamp_lens_left', lens, 'lens_clear', select(src('bumperR_a gls_patternch1_009'), lambda c: c[0] > 0), note),
           Part('plate_lamp_gasket_left', gk, 'rubber', None, note)]
    return out+[mirror(p) for p in out]
def boot_lock():
    n = Vec(0, .949, -.317); pl = Plane(origin=(0, 2148.6, 481.2), x_dir=(1, 0, 0), z_dir=n)      # origin on the body skin
    pr = [b.Line((0, 0, -6), (11, 0, -6)), b.Line((11, 0, -6), (11, 0, -.5)), b.Line((11, 0, -.5), (16, 0, -.5)), b.Line((16, 0, -.5), (16, 0, 1.6)), b.Line((16, 0, 1.6), (11.6, 0, 4.4)), b.Line((11.6, 0, 4.4), (9.4, 0, 7.5)), b.Line((9.4, 0, 7.5), (9.4, 0, 22.)), b.Line((9.4, 0, 22.), (7.6, 0, 22.)), b.Line((7.6, 0, 22.), (7.6, 0, 12)), b.Line((7.6, 0, 12), (0, 0, 12)), b.Line((0, 0, 12), (0, 0, -6))]
    s = solid1(b.revolve(sk(b.Wire(pr)), Axis.Z)); s = solid1(try_fillet(s, [e for e in s.edges() if abs((e@.5).Z-22) < .01 or abs((e@.5).Z-1.6) < .01], .7, .4))
    core = solid1(b.Pos(0, 0, 16.55)*b.Cylinder(7.4, 9)-b.Pos(0, 0, 20.8)*b.Box(1.8, 8.5, 2.6)); I = islands(*src('bumperR_a chrome'))[0]
    return [Part('boot_lock_barrel', pl.location*s, 'chrome', I, 'Diameters, length and axis measured.'), Part('boot_lock_cylinder', pl.location*core, 'steel', src('bumperR_a keyhole_001'), 'Face measured; key slot 8.5 x 1.8 mm guessed.')]

# ---------------------------------------------------------------- exhaust
TAIL = dict(ro=32.4, wall=1.5, elbow=40., tip=38.); SIL = dict(x=190.6, y0=1657.7, y1=1802.7, z0=69.2, z1=187.1, r=8.)
def bend(p, v, q, r):
    """start, middle and end of the radius-r arc that rounds the corner v between p and q"""
    a, c = (p-v)/np.linalg.norm(p-v), (q-v)/np.linalg.norm(q-v); h = np.arccos(a@c)/2; m = (a+c)/np.linalg.norm(a+c)
    return v+a*r/np.tan(h), v+m*(r/np.sin(h)-r), v+c*r/np.tan(h)
def exhaust():
    def pipe(path, ro, t):
        pl = Plane(origin=path@0, z_dir=path%0); o = b.sweep(pl*b.Circle(ro), path=path); i = b.sweep(pl*b.Circle(ro-t), path=path); return solid1(o-i)
    pts = [(94.5, 1392, 93), (94.5, 1392, 69), (142.5, 1628, 30.5), (339.5, 1628, 30.5)]
    a = b.FilletPolyline(*pts, radius=22)
    c1, R1, r2 = np.array([339.5, 104.]), 73.5, 27.; th = np.arcsin((117.-r2-c1[1])/(R1-r2)); c2 = c1+(R1-r2)*np.array([np.cos(th), np.sin(th)])      # two tangent arcs
    at = lambda c, r, t: (float(c[0]+r*np.cos(t)), 1628, float(c[1]+r*np.sin(t)))
    hook = [b.ThreePointArc(at(c1, R1, -np.pi/2), at(c1, R1, (th-np.pi/2)/2), at(c1, R1, th)), b.ThreePointArc(at(c1, R1, th), at(c2, r2, (th+np.pi/2)/2), at(c2, r2, np.pi/2))]
    # the source hook stops in the air at x = 340; carried on inboard and into the front of the silencer
    e0 = hook[1]@1; tail = b.FilletPolyline(tuple(e0), (132., 1628., e0.Z), (132., SIL['y0']+1., e0.Z), radius=22)
    path = b.Wire(a.edges()+hook+tail.edges()); m = [i for i in islands(*src('bumperR_a chrome')) if len(i[0]) == 149 and i[0][:, 0].min() > 0][0]
    out = [Part('exhaust_pipe_left', pipe(path, 20., 2.), 'steel', m, 'Centre line and 40 mm outside diameter measured up to the hook end; the run from there into the silencer is guessed; 2 mm wall assumed.')]
    # tail pipe: 65 mm tube from the silencer end, 90 degree elbow, turned down 47.6 degrees at the tip and cut square
    end = np.array([430.8, 1898.2, 84.]); dn = np.array([0, .675, -.738]); c = end-dn*(102.45-84)/.738
    A0, A1 = np.array([187.6, 1752.4, 107.5]), np.array([430.8, 1752.4, 103.6])
    E = []; cur = A0
    for v, nx, r in ((A1, c, TAIL['elbow']), (c, end, TAIL['tip'])):
        i, mid, j = bend(cur, v, nx, r); E += [b.Line(tuple(cur), tuple(i)), b.ThreePointArc(tuple(i), tuple(mid), tuple(j))]; cur = j
    E.append(b.Line(tuple(cur), tuple(end))); tp = pipe(b.Wire(E), TAIL['ro'], TAIL['wall'])
    tp = solid1(try_fillet(tp, [e for e in tp.edges() if abs(np.dot(np.array(tuple(e@.3))-end, dn)) < .05 and abs(np.dot(np.array(tuple(e@.8))-end, dn)) < .05], .7, .5))
    out.append(Part('exhaust_tailpipe_left', tp, 'chrome', join(src('exhaustL_a Material__287')), 'Diameter 65 mm, axis, tip angle and square cut measured; the source elbow is a sharp mitre, drawn as a 40 mm radius bend; 1.5 mm wall assumed.'))
    out += [mirror(p) for p in out]
    # silencer
    x, y0, y1, z0, z1 = SIL['x'], SIL['y0'], SIL['y1'], SIL['z0'], SIL['z1']; bx = lambda d: b.Pos(0, (y0+y1)/2, (z0+z1)/2)*b.fillet(b.Box(2*(x-d), y1-y0-2*d, z1-z0-2*d).edges(), SIL['r']-d)
    s = solid1(bx(0)) - solid1(bx(1.5))
    for k in (-1, 1): s = s - b.Pos(k*190, 1752.4, 107.5)*b.Rot(0, 90, 0)*b.Cylinder(TAIL['ro'], 20) - b.Pos(k*132, y0, e0.Z)*b.Rot(90, 0, 0)*b.Cylinder(20., 20)
    out.append(Part('exhaust_silencer', solid1(s), 'steel', src('exhaustL_a Standardmaterial'), 'Box size and position measured (the source has 5 mm chamfers, drawn as 8 mm radii); hollow, 1.5 mm wall and pipe holes assumed.'))
    return out

ALL = dict(louvres=louvres, grille=grille, fasteners=fasteners, tail_lamp=tail_lamp, plate=plate, plate_lamp=plate_lamp, boot_lock=boot_lock, exhaust=exhaust)
if __name__ == '__main__':
    fast = '--fast' in sys.argv; want = [a for a in sys.argv[1:] if a[0] != '-'] or list(ALL); parts = []
    for w in want:
        t = time.time(); q = ALL[w](); print(w, len(q), 'parts', round(time.time()-t, 1), 's', flush=True); parts += q
    run_group('rear' if want == list(ALL) else 'rear_'+'_'.join(want), parts, bop=not fast)
