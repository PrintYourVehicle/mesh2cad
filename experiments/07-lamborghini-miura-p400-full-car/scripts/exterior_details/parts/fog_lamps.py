"""Rectangular lamps in the inner mouth bays (left built, right mirrored).   python3 parts/fog_lamps.py [fast] [pic|nopic]
Measured from foglightL_a, foglightLBulbs_a and glassLFL_a, drawn in the lamp's own axes: x across, y up, z out through the lens."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import *
import bpy, build123d as b
from shapely.geometry import LineString

MATE = dict(origin=(474.638, -2000.106, 243.140), normal=(.11685, -.97315, -.19831), roll=1.3)     # lamp position and aim, measured
FACE = dict(w=73.9, h=38.65, bow=803., r=11.)            # half width, half height at the middle, top/bottom arc radius, corner radius
WIN = dict(r=64.9, h=35.2)                               # reflector mouth: a circle cut by the top and bottom walls
BOWL = [(0, -36.3), (21.3, -33.9), (38., -26.8), (52.7, -15.5), (64.9, -.8), (75., 16.)]     # reflector section; last point is above the cut
RIDGES = dict(x0=-24.3, x1=68.2, y0=-16.5, y1=10.5, n=16, depth=.8)

n = np.array(MATE['normal']); n /= np.linalg.norm(n); X = np.array([1., 0, 0])-n*n[0]; X /= np.linalg.norm(X); U = np.cross(n, X); a_ = np.radians(MATE['roll']); X = np.cos(a_)*X-np.sin(a_)*U; U = np.cross(n, X)
AT = b.Plane(origin=MATE['origin'], x_dir=tuple(X), z_dir=tuple(n)).location
V = lambda *p: b.Vector(*map(float, p))
line = lambda p, q: b.Edge.make_line(V(*p), V(*q))
def arcs(w, ht, hb, R, z):
    """band between two bowed arcs, closed by straight sides; ht/hb are the y of the arcs on the centre line"""
    s = R-np.sqrt(R*R-w*w); e = [((-w, ht-s), (0, ht), (w, ht-s)), ((w, hb+s), (0, hb), (-w, hb+s))]
    A = [b.Edge.make_three_point_arc(*(V(*q, z) for q in p)) for p in e]
    return b.Wire.combine([A[0], line((w, ht-s, z), (w, hb+s, z)), A[1], line((-w, hb+s, z), (-w, ht-s, z))])[0]
def outline(d, z):
    """lamp outline, d mm inside the rim"""
    f = b.Face(arcs(FACE['w']-d, FACE['h']-d, -FACE['h']+d, FACE['bow']-d, z)); return f.fillet_2d(FACE['r']-d, f.vertices()).outer_wire()
def back(d, z, w=56.8, t=30.4, bo=-35.9, r=8.): f = b.Face(arcs(w-d, t-d, bo+d, 4000., z)); return f.fillet_2d(max(r-d, 1), f.vertices()).outer_wire()
def loft(ws):
    s = b.Solid.make_loft(ws, ruled=True); return s if s.volume > 0 else b.Solid(b.Shell([-f for f in s.faces()]))
one = lambda s: max(s.solids(), key=lambda k: k.volume)
def fil(s, ed, r):
    for k in (1, .6, .35):
        try:
            g = s.fillet(r*k, list(ed))
            if g.is_valid: return g
        except Exception: pass
    print('  fillet skipped', r); return s
def at_z(s, z): return [e for e in s.edges() if all(abs(e.position_at(t).Z-z) < .01 for t in (0, .37, .8))]
def revolve(P, spl=None):
    e = [line((r, 0, z), (r2, 0, z2)) for (r, z), (r2, z2) in zip(P, P[1:])]
    return b.Solid.revolve(b.Face(b.Wire.combine(e+(spl or []))[0]), 360, b.Axis.Z)

def dish(d):
    """solid that fills the reflector bowl, grown by d; the bowl leans 3.2 mm down towards its bottom like the source"""
    from scipy.interpolate import CubicSpline
    P = np.array(BOWL, float); f = CubicSpline(P[:, 0], P[:, 1], bc_type=((1, 0.), 'not-a-knot')); r = np.linspace(0, 75, 14); m = f(r, 1); k = np.c_[m, -np.ones(14)]/np.sqrt(1+m*m)[:, None]; p = np.c_[r, f(r)]+d*k
    s = b.Edge.make_spline([V(q[0], 0, q[1]) for q in p]); z = p[-1, 1]; g = b.Solid.revolve(b.Face(b.Wire.combine([s, line((*[p[-1, 0], 0], z), (0, 0, z)), line((0, 0, z), (0, 0, p[0, 1]))])[0]), 360, b.Axis.Z)
    return one(g.transform_geometry(b.Matrix([[1, 0, 0, 0], [0, 1, 3.2/36.3, 0], [0, 0, 1, 0]])))
def band(d):
    """space between the reflector's top and bottom walls, drafted, grown by d"""
    zs = (2., -45.); top = lambda z: WIN['h']+z*(5.8/27)*(z < 0); bot = lambda z: -WIN['h']-z*(1.7/27)*(z < 0)
    return loft([arcs(90, top(z)+d, bot(z)-d, FACE['bow'], z) for z in (0., -45.)]).fuse(loft([arcs(90, top(0)+d, bot(0)-d, FACE['bow'], z) for z in (2., 0.)]))

def lamp():
    base = np.array([.08, -6.8, -45.44]); ax = np.array([.0254, .1982, .9798]); BP = b.Plane(origin=tuple(base), x_dir=(1, 0, 0), z_dir=tuple(ax)).location      # bulb: level in the car
    # housing: 1.6 mm pressing, rim to back plate
    t = 1.6; hz = lambda d: loft([outline(d, -1.6), outline(d, -2.6), back(d, -38.6)]+([back(d+4.2, -41.6)] if d == 0 else []))
    solid = hz(0); inner = loft([outline(t, -1.), outline(t, -2.6), back(t, -37.4), back(t+4.2, -40.)])
    hous = one(solid-inner-BP*b.Cylinder(9.6, 40)); solid = one(solid)
    # reflector: bowl of revolution between flat top and bottom walls
    cav = one(dish(0) & band(0)); refl = (dish(1.) & band(1.)) & (b.Pos(0, 0, -26.3)*b.Box(200, 200, 50)); refl = refl+loft([outline(1.8, -2.3), outline(1.8, -1.3)])
    refl = one(refl-cav-BP*b.Cylinder(7.8, 40))
    # bezel: flat chrome frame, window edge rounded
    bez = one(loft([outline(.2, -1.2), outline(.2, 0.)])-(b.Cylinder(WIN['r'], 20) & b.extrude(b.Face(arcs(90, WIN['h'], -WIN['h'], FACE['bow'], -5)), amount=10, dir=(0, 0, 1))))
    win = [e for e in at_z(bez, 0.) if abs(e.position_at(.5).X) < 65.5 and abs(e.position_at(.5).Y) < 36]; bez = fil(bez, win, .8)
    # lens: glass cap standing on the bezel, 3 mm front, rounded edge
    le = loft([outline(.3, .05), outline(1.8, 6.1)]); le = fil(le, at_z(le, 6.1), 2.2); le = one(le-loft([outline(2.8, -.5), outline(4.2, 3.1)]))
    R = RIDGES; p = (R['x1']-R['x0'])/R['n']; w = p-.5; ro = ((w/2)**2+R['depth']**2)/(2*R['depth']); H = R['y1']-R['y0']
    for i in range(R['n']): le = le-b.Pos(R['x0']+(i+.5)*p, (R['y0']+R['y1'])/2, 3.1-ro+R['depth'])*b.Rot(90, 0, 0)*b.Cylinder(ro, H)
    le = one(le); print('  ridge pitch', round(p, 2))
    # bulb and socket
    pf = b.Edge.make_spline([V(r, 0, z) for r, z in ((4.4, 0), (5.1, 5), (6.7, 7.7), (7.25, 13), (6.9, 18.5), (5.1, 23.8), (2.7, 25.9), (0, 26.4))], tangents=[V(0, 0, 1), V(-1, 0, 0)])
    bulb = BP*b.Solid.revolve(b.Face(b.Wire.combine([pf, line((0, 0, 26.4), (0, 0, 0)), line((0, 0, 0), (4.4, 0, 0))])[0]), 360, b.Axis.Z)
    sock = one(BP*revolve([(0, -7), (9.3, -7), (9.3, 16), (7.8, 16), (7.8, -.2), (0, -.2), (0, -7)])-dish(1.0))
    # clips: 1.6 mm straps that follow the housing roof and hook over the lens edge
    q = [(24.8, -64.5), (30.7, -38.6), (38.4, -2.), (38.4, 1.2), (36.6, 6.3), (32.2, 6.3)]; g = LineString([(z, y) for y, z in q]); o = g.buffer(1.6, single_sided=True, join_style=2, cap_style=2)
    if o.centroid.y < g.centroid.y: o = g.buffer(-1.6, single_sided=True, join_style=2, cap_style=2)
    pts = [(-38.5-5.45, y, z) for z, y in list(o.exterior.coords)[:-1]]; clip = b.extrude(b.Face(b.Wire.make_polygon([V(*k) for k in pts], close=True)), amount=10.9, dir=(1, 0, 0)).solid()
    if clip.volume < 0: clip = -clip
    bend = [e for e in clip.edges() if abs(e.tangent_at(.5).X) > .99 and e.position_at(.5).Z > 0 and e.position_at(.5).Y > 34]
    out = [e for e in bend if min(np.hypot(e.position_at(.5).Y-y, e.position_at(.5).Z-z) for y, z in q) > .5]; clip = fil(clip, out, 1.5)
    cl2 = b.Pos(77, 0, 0)*clip
    # mounting stud: hexagon under the housing, screw in its front flat
    hexa = b.Pos(1.4, -43, -15.5)*b.Rot(90, 0, 0)*b.extrude(b.RegularPolygon(12., 6), amount=6.5, both=True); hexa = fil(one(hexa), [e for e in one(hexa).edges() if e.center().Y < -49.4], .8)
    sc = (1.4, -45.2); scr = b.Pos(*sc, -15.5+10.39+1.4)*b.Cylinder(3.8, 2.8); scr = fil(one(scr), at_z(one(scr), -15.5+10.39+2.8), 1.); shank = b.Pos(*sc, -9.)*b.Cylinder(2.5, 8.)
    slot = b.Pos(*sc, -15.5+10.39+2.6)*b.Box(1.1, 12, 1.6); scr = one((scr+shank)-slot); hexa = one(hexa)-shank
    lev = b.Pos(0, -43, -15.5)*b.Rot(-11.44, 0, 0)*b.Pos(0, 43, 15.5); scr = lev*scr; hexa = one(lev*one(hexa)-solid)      # the stud stands upright in the car, not in the lamp
    return dict(housing=hous, bezel=bez, reflector=refl, lens=le, bulb=bulb, socket=sock, clip_inner=clip, clip_outer=cl2, stud=hexa, screw=scr)

def build():
    S = {k: AT*one(s) for k, s in lamp().items()}; I = lambda nm: islands(*src(nm))
    m = I('foglightL_a blkplastic_mgl'); clips = sorted([k for k in m if len(k[0]) == 18], key=lambda k: k[0][:, 0].mean()); hx = [k for k in m if len(k[0]) == 12][0]
    T = {'housing': ('black', I('foglightL_a frame')[0], 'measured'), 'bezel': ('chrome', I('foglightL_a chrome')[0], 'measured outline and window'), 'reflector': ('reflector', I('foglightL_a LBK_smoothChrome')[0], 'measured; fair bowl between flat walls'),
         'lens': ('glass', I('glassLFL_a gls_ridgesCH1_003')[0], 'measured cap; ridged area where the source paints it, ridge pitch and depth guessed'), 'bulb': ('white', I('foglightLBulbs_a incandescent_1')[0], 'measured'),
         'socket': ('black', None, 'guessed: holds the bulb'), 'clip_inner': ('black', clips[0], 'measured, moved about 1 mm outwards to clear the housing'), 'clip_outer': ('black', clips[1], 'measured, moved about 1 mm outwards to clear the housing'),
         'stud': ('black', hx, 'measured'), 'screw': ('steel', I('foglightL_a screw_010')[0], 'measured, lowered about 3 mm and smaller so it clears the housing')}
    P = [Part(f'fog_lamp_{k}_left', S[k], *T[k], reconstructed=T[k][1] is None) for k in S]
    return P+[mirror(p) for p in P]
SRC = [k for k in names() if k.startswith(('foglightL', 'foglightR'))]+['glassLFL_a gls_ridgesCH1_003', 'glassRFL_a gls_ridgesCH1_003']
CAMS = {'front': ((.12, -1, .1), (474, -2005, 240), 230), 'three': ((-.45, -1, -.12), (474, -2005, 240), 230)}
if __name__ == '__main__':
    a = sys.argv[1:]
    if 'pic' not in a: run_group('fog_lamps', build(), bop='fast' not in a)
    if 'nopic' not in a: compare('fog', 'fog_lamps', CAMS, SRC, samples=10, res=(1000, 750), show_panels=False)
