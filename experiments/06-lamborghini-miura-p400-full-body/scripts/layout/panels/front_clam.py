# Front clam (bonnet + front wings + nose + chin), +x half, mirrored about x = 0.
# Target: targets/front_clam.obj (mouth-end pockets removed, rolled edges peeled: fc_prep.py).
#
# ONE logical grid, L-shaped: rows i0..i10 run from the rear edge to the upper nose lip; rows i11..i14 continue into the chin.
# Columns j0..j6 run from the centre line out/down to the bottom edge (j6 = rear-leg bottom, arch, front-leg bottom, chin bottom).
#   j0 centre | j1 x~10 (vent inner outline; the 1.5 mm centre seam) | j1b x~200 | j2 valley line -> between vent and headlight
#   j3 fender crown -> headlight outer side -> front corner -> lower lip of the mouth | j3b | j4 | j5 wing side lines -> chin lines | j6 bottom edge
# Holes (cells without a patch): vent (i4..i6 x j1..j2), headlight (i5..i8 x j2..j3), wheel-arch notch (i1..i5 x j4..j6),
# slot (i11..i13 x j4..j5). The mouth is the slit between row i10 (upper lip, j0..j3) and column j3 (lower lip, i10..i14).
# The vent, headlight and slot get rings inset inside their hole blocks (outer loop uncreased: its 4 corners are the only poles,
# in flat surface; rim loop creased; opening edge), so no pole sits on a crease.
import sys, os, numpy as np
sys.path.insert(0, '/home/claude/v9')
from layout import Panel
p = Panel('front_clam', '/home/claude/v9/targets/front_clam.obj', sharp_deg=8); p.exact_xyz = True
V = p.V
def top(x, y):
    loc, _, _ = p.full.ray.intersects_location([[x, y, 2000]], [[0, 0, -1.]], multiple_hits=True)
    return loc[np.argmax(loc[:, 2])]
def chain_pt(ci, y=None, x=None, z=None):     # point of chain ci at a given y (or x / z), linear along the chain
    P_ = V[p.chains[ci]]; k = {None: None}
    ax, val = (1, y) if y is not None else ((0, x) if x is not None else (2, z))
    s = P_[:, ax]; o = np.argsort(s); return np.array([np.interp(val, s[o], P_[o, j]) for j in range(3)])
CROWN, VALLEY, NOSE, CHINLIP = 4, 102, 18, 40
# the headlight flange-top chain (51) is a loop with a 73 mm gap at the front: close it into a loop chain of its own
ch51 = p.chains[51]; p.chains.append(np.r_[ch51, ch51[:1]]); HLFL = len(p.chains) - 1
N = {}
def node(key, xyz=None, uv=None, snap=None, corner=False):
    nm = f'n{key[0]}_{key[1]}'; p.node(nm, xyz=xyz, uv=uv, snap=snap, corner=corner); N[key] = nm; return nm
def uvn(k): return p.nodes[N[k]]['uv']
def _bnd_at_x(xt, zmax, keep=lambda q: True):                    # point where the outline crosses x = xt below z = zmax (interpolated on the map)
    for l in p.loops:
        X = p.V[l]; U = p.UV[l]
        for k in range(len(l)):
            a_, b_ = X[k], X[(k + 1) % len(l)]
            if (a_[0] - xt) * (b_[0] - xt) <= 0 and a_[0] != b_[0] and max(a_[2], b_[2]) < zmax and keep(a_):
                t = (xt - a_[0]) / (b_[0] - a_[0]); return (1 - t) * U[k] + t * U[(k + 1) % len(l)]
def mid(a, b, t): return (1 - t) * p.nodes[N[a]]['uv'] + t * p.nodes[N[b]]['uv']
ROWS = ['i0', 'i0b', 'i1', 'i2', 'i3', 'i4', 'i5', 'i5b', 'i6', 'i7', 'i8', 'i9', 'i10', 'i10b', 'i11', 'i12', 'i13', 'i14']
COLS = ['j0', 'j1', 'j1a', 'j1b', 'j1c', 'j2', 'j2b', 'j2c', 'j3', 'j3b', 'j4', 'j5', 'j6']
Y = dict(i1=-850, i2=-1050, i3=-1250, i4=-1440, i5=-1575, i6=-1722, i7=-1860, i8=-2032)
X_J2 = dict(i4=420, i5=422, i6=425, i7=428, i8=430)

# ---- boundary nodes
node(('i0', 'j0'), xyz=(0, -719, 615), snap='bnd')
node(('i0', 'j1'), xyz=(10, -718, 615), snap='bnd'); node(('i0', 'j1b'), xyz=(357, -677, 615), snap='bnd', corner=True)
# the rear edge jogs 40 mm forward at x 357..374 (outline turns -53 / +48 deg); columns j1b and j1c end on the two corners
node(('i0', 'j1c'), xyz=(374, -640, 617), snap='bnd', corner=True)
node(('i0', 'j3'), xyz=(699, -454, 617), snap='bnd', corner=True)            # rear-outer tip of the bonnet
node(('i0', 'j6'), xyz=(842, -555, 173), snap='bnd', corner=True)            # wing rear bottom corner
node(('i1', 'j6'), xyz=(846, -837, 168), snap='bnd', corner=True)            # arch rear bottom corner
node(('i5', 'j6'), xyz=(518, -1578, 19), snap='bnd', corner=True)            # arch front bottom corner
node(('i10', 'j3'), xyz=(705, -1980, 261), snap='bnd', corner=True)          # mouth end
node(('i14', 'j3'), xyz=(0, -2070, 188), snap='bnd')                         # lower lip at the centre
node(('i14', 'j6'), xyz=(0, -1942, 91), snap='bnd')                          # chin bottom at the centre
node(('i10', 'j0'), xyz=(0, -2172, 298), snap='bnd')                         # upper lip at the centre
for i in ('i1', 'i2', 'i3', 'i4', 'i5', 'i6', 'i7', 'i8'): node((i, 'j0'), xyz=top(0, Y[i]), snap='bnd')
# rear edge: valley line end and wing rear edge points
node(('i0', 'j2'), xyz=(600, -560, 617), snap='bnd')
for j, t in (('j3b', 0.25), ('j4', 0.5), ('j5', 0.75)):
    node(('i0', j), uv=mid(('i0', 'j3'), ('i0', 'j6'), t), snap='bnd')
# arch: rear edge (row i1), top (column j4, rows i2..i4), front edge (row i5)
node(('i1', 'j4'), xyz=(884, -934, 412), snap='bnd', corner=False)
node(('i1', 'j5'), uv=mid(('i1', 'j4'), ('i1', 'j6'), 0.5), snap='bnd')
node(('i2', 'j4'), xyz=(888, -1060, 490), snap='bnd'); node(('i3', 'j4'), xyz=(889, -1250, 522), snap='bnd'); node(('i4', 'j4'), xyz=(883, -1450, 470), snap='bnd')
node(('i5', 'j4'), xyz=(865, -1562, 337), snap='bnd'); node(('i5', 'j5'), xyz=(791, -1585, 135), snap='bnd')
# front-leg bottom edge (column j6, rows i6..i10) and chin bottom (row i10..i14 along j6)
node(('i10', 'j6'), xyz=(519, -1933, 111), snap='bnd', corner=True)   # chin tab: inner corner (outline turns 80 deg)
for i, t in (('i6', 0.2), ('i7', 0.4), ('i8', 0.6), ('i9', 0.8)): node((i, 'j6'), uv=mid(('i5', 'j6'), ('i10', 'j6'), t), snap='bnd')
for i, x in (('i11', 400), ('i12', 200), ('i13', 10)):
    node((i, 'j3'), xyz=(x, -2040 if x > 300 else -2062, 192), snap='bnd')
    if i == 'i13': continue                    # 10 mm from the centre: an xyz snap lands on the centre cut, placed below
    if i == 'i11': node((i, 'j6'), xyz=(448, -1896, 86), snap='bnd', corner=True); continue   # chin tab corner (54 deg)
    node((i, 'j6'), xyz=(x, -1925 if x > 300 else -1935, 90), snap='bnd')
# upper lip boundary (row i10, j1..j2)
for j, x in (('j1', 10), ('j1b', 210), ('j2', 430)): node(('i10', j), xyz=(x, -2165 if x < 300 else -2095, 300), snap='bnd')
node(('i10', 'j1a'), uv=_bnd_at_x(45.0, 400, keep=lambda q: q[1] < -2100 and q[2] > 250), snap='bnd')
node(('i0', 'j1a'), uv=_bnd_at_x(45.0, 700, keep=lambda q: q[1] > -760 and q[2] > 590), snap='bnd')
node(('i10', 'j1c'), uv=_bnd_at_x(320.0, 360, keep=lambda q: q[1] < -2000 and q[2] > 240), snap='bnd')

# ---- interior: bonnet top (rows i1..i8; columns j1, j1b on the top surface)
for i in ('i1', 'i2', 'i3', 'i4', 'i5', 'i6', 'i7', 'i8'):
    node((i, 'j1'), xyz=top(4 if i in ('i4', 'i5', 'i6') else 10, Y[i]))   # beside the vent: room for the vent's crest on the 21 mm bar
    if i != 'i5': node((i, 'j1b'), xyz=top(200, Y[i]))      # (i5, j1b) would lie inside the vent opening
    if i != 'i5': node((i, 'j1c'), xyz=top(320, Y[i]))
    if i != 'i5': node((i, 'j1a'), xyz=top(45, Y[i]))     # short spans at the vent's inner corners (see the ring notes)
# j2: valley line (rows i1..i3), then x ~ 420 (rows i4..i8)
for i in ('i1', 'i2', 'i3'): node((i, 'j2'), xyz=chain_pt(VALLEY, y=Y[i]), snap=('chain', VALLEY))
for i in ('i4', 'i5', 'i6', 'i7', 'i8'): node((i, 'j2'), xyz=top(X_J2[i], Y[i]))
# j3: crown (rows i1..i7), then the front corner
for i in ('i1', 'i2', 'i3', 'i4', 'i5', 'i6', 'i7'): node((i, 'j3'), xyz=chain_pt(CROWN, y=Y[i]), snap=('chain', CROWN))
node(('i8', 'j3'), xyz=(735, -1990, 395))
# nose leading edge crease (row i9, j0..j3)
node(('i9', 'j0'), xyz=(0, -2168, 312), snap=('chain', NOSE))
for j, x in (('j1', 10), ('j1a', 45), ('j1b', 210), ('j1c', 320), ('j2', 430)): node(('i9', j), xyz=chain_pt(NOSE, x=x), snap=('chain', NOSE))
node(('i9', 'j3'), xyz=(684, -2016, 354), snap=('chain', NOSE))
# column j2b (rows i8..i10 only): the nose below the headlight curls round the front corner; one more column between x 430
# and the corner lets the cage follow the lip outline there (it ends on the headlight ring's outline, which carries it).
node(('i8', 'j2b'), xyz=(590, -2047, 362)); node(('i9', 'j2b'), xyz=chain_pt(NOSE, x=590), snap=('chain', NOSE))
node(('i10', 'j2b'), uv=_bnd_at_x(590.0, 340, keep=lambda q: q[1] < -1990 and q[2] > 240), snap='bnd')
# wing side columns j3b, j4, j5 between the crown and the arch / bottom (map fractions)
for i in ('i1', 'i2', 'i3', 'i4'):
    node((i, 'j3b'), uv=mid((i, 'j3'), (i, 'j4'), 0.5))
for i, tgt in (('i0', None),):
    pass
# front leg (rows i5..i10 x columns j3..j6): its four sides are set by features (j3: crown -> headlight outer -> front corner
# -> mouth end; j6: bottom edge; i5: crown -> arch front edge; i10: mouth end -> chin corner, the seam to the chin);
# the inner nodes are a Coons interpolation of those sides on the flat map, so they spread evenly by construction.
# The mouth end (i10_j3) is a concave outline corner of about 230 deg (lip edge going inboard, outline going up to the
# nose crease end). With three cells meeting there, row i10 must leave the corner steeply (~115 deg from the lip) and then
# bend toward the bottom edge; rows i8 and i9 bend with it. Positions are set on the map and every cell is checked convex.
FIXED = {('i8', 'j3b'): (175, 120), ('i8', 'j4'): (225, 185), ('i8', 'j5'): (310, 250),
         ('i9', 'j3b'): (215, 105), ('i9', 'j4'): (265, 165), ('i9', 'j5'): (350, 215),
         ('i10', 'j3b'): (318, 138), ('i10', 'j4'): (365, 160), ('i10', 'j5'): (405, 177)}
for k, uv in FIXED.items(): node(k, uv=np.array(uv, float))
node(('i5', 'j3b'), uv=mid(('i5', 'j3'), ('i5', 'j4'), 0.5))
FL_R = ['i5', 'i6', 'i7', 'i8', 'i9', 'i10']; FL_C = ['j3', 'j3b', 'j4', 'j5', 'j6']
def uvn(k): return p.nodes[N[k]]['uv']
def frac(pts):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; return d / d[-1]
Lside = np.array([uvn((r, 'j3')) for r in FL_R]); Rside = np.array([uvn((r, 'j6')) for r in FL_R])
Bside = np.array([uvn(('i5', c)) for c in FL_C]); Tside = np.array([uvn(('i10', c)) for c in FL_C])
sL, sR = frac(Lside), frac(Rside); tB, tT = frac(Bside), frac(Tside)
for ia, r in enumerate(FL_R[1:-1], 1):
    for jb, c in enumerate(FL_C[1:-1], 1):
        if (r, c) in N: continue
        s_ = 0.5 * (sL[ia] + sR[ia]); t_ = 0.5 * (tB[jb] + tT[jb])
        uv = ((1 - t_) * Lside[ia] + t_ * Rside[ia] + (1 - s_) * Bside[jb] + s_ * Tside[jb]
              - ((1 - s_) * (1 - t_) * Bside[0] + (1 - s_) * t_ * Bside[-1] + s_ * (1 - t_) * Tside[0] + s_ * t_ * Tside[-1]))
        node((r, c), uv=uv)
# chin: lip crease (j3b), slot outline top (j4) and bottom (j5) at rows i11..i14
for i, x in (('i11', 400), ('i12', 200), ('i13', 10), ('i14', 0)):
    node((i, 'j3b'), xyz=chain_pt(CHINLIP, x=max(x, 110)) if x >= 110 else (x, -2066, 188), snap=('chain', CHINLIP) if x >= 110 else None)
    node((i, 'j4'), xyz=(x, -2052, 172)); node((i, 'j5'), xyz=(x, -1972, 112))
# row i10b: splits the long chin cells between the mouth end (x 705) and row i11 (x 400); it runs lip edge -> lip crease ->
# bottom edge, both ends on the outline, so it adds no poles.
# The chin's lip edge has a 25 mm jog at x 567..585 (outline turns -88 / +71 deg): between the mouth end and the jog the
# edge IS the lip crease line; inboard of it a 25 mm lip band starts. Row i10b runs along the jog: its j3b node is the
# upper jog corner (where the lip crease starts), its j3 node the lower one; the edge between them is outline.
node(('i10b', 'j3b'), xyz=(585, -2004, 204), snap='bnd', corner=True)
node(('i10b', 'j3'), xyz=(567, -1981, 207), snap='bnd', corner=True)
node(('i10b', 'j6'), xyz=(472, -1938, 106), snap='bnd', corner=True)  # chin tab: outer corner
def _frac_on(a, b, c):
    ua, ub, uc = uvn(a), uvn(b), uvn(c); return float((uc - ua) @ (ub - ua) / ((ub - ua) @ (ub - ua)))
node(('i13', 'j6'), uv=_bnd_at_x(10.0, 120), snap='bnd')
for j, t in (('j4', 0.33), ('j5', 0.67)):
    node(('i10b', j), uv=mid(('i10b', 'j3b'), ('i10b', 'j6'), t))

# row i0b: halves the 400 mm band between the rear edge and row i1 (the wing's rear bottom outline is curved there)
for c in COLS:
    if ('i0', c) in N and ('i1', c) in N:
        snap = 'bnd' if c in ('j0', 'j6') else ('chain', VALLEY) if c == 'j2' else ('chain', CROWN) if c == 'j3' else None
        node(('i0b', c), uv=mid(('i0', c), ('i1', c), 0.5), snap=snap)
# at the rear-edge jog the columns leave the two corners square to the outline, not back along the jog
node(('i0b', 'j1b'), xyz=top(330, -755)); node(('i0b', 'j1c'), xyz=top(420, -700))
# row i5b: support row 1/3 of the way from the arch's front edge (row i5) to row i6; the front leg's lower surface turns
# within ~60 mm of the arch edge and one 145 mm row could not follow it (5 mm). It crosses the vent and headlight
# openings as nodes on their rings' outlines.
for c, t, snap in (('j0', 0.5, 'bnd'), ('j1', 0.5, None), ('j2', 0.5, None), ('j3', 0.5, ('chain', CROWN)),
                   ('j3b', 0.35, None), ('j4', 0.35, None), ('j5', 0.35, None), ('j6', 0.35, 'bnd')):
    node(('i5b', c), uv=mid(('i5', c), ('i6', c), t), snap=snap)
# column j2c: support line 45 mm inboard of the crown fold (doubled line at a fold, as in exp 05); without it the
# creased crown bulges 6-10 mm over the flat strip next to it. In the headlight it ends on the ring's outline.
def _crown_x(y): X_ = p.V[p.chains[CROWN]]; o = np.argsort(X_[:, 1]); return float(np.interp(y, X_[o, 1], X_[o, 0]))
for i in ('i0b', 'i1', 'i2', 'i3', 'i4'):
    y_ = p.to3d(uvn((i, 'j3')))[0][1]; node((i, 'j2c'), xyz=top(_crown_x(y_) - float(os.environ.get('J2C', '45')), y_))
node(('i0', 'j2c'), uv=mid(('i0', 'j2'), ('i0', 'j3'), 0.55), snap='bnd')
node(('i5', 'j2c'), xyz=top(_crown_x(-1575) - float(os.environ.get('J2C', '45')), -1575))
node(('i8', 'j2c'), uv=mid(('i8', 'j2b'), ('i8', 'j3'), 0.5))
node(('i9', 'j2c'), xyz=chain_pt(NOSE, x=640), snap=('chain', NOSE))
node(('i10', 'j2c'), uv=_bnd_at_x(650.0, 340, keep=lambda q: q[1] < -1985 and q[2] > 240), snap='bnd')
# =====================================================================================================================
# grid edges
RI = {r: k for k, r in enumerate(ROWS)}; CI = {c: k for k, c in enumerate(COLS)}
HOLES = set()
def hole(r0, r1, c0, c1):
    for a in range(RI[r0], RI[r1]):
        for b in range(CI[c0], CI[c1]): HOLES.add((a, b))
hole('i4', 'i6', 'j1', 'j2'); hole('i5', 'i8', 'j2', 'j3'); hole('i1', 'i5', 'j4', 'j6'); hole('i11', 'i13', 'j4', 'j5')
for a in range(RI['i10'], RI['i14']):                   # beyond the upper lip, only the chin block (j3..j6) exists
    for b in range(CI['j0'], CI['j3']): HOLES.add((a, b))
cells = []                                               # (row a, row b, col c, col d) over consecutive present columns
for a in range(len(ROWS) - 1):
    ra, rb = ROWS[a], ROWS[a + 1]
    cs = [c for c in COLS if (ra, c) in N and (rb, c) in N]
    for c0, c1 in zip(cs[:-1], cs[1:]):
        if (a, CI[c0]) in HOLES: continue
        inner = [c for c in COLS[CI[c0] + 1:CI[c1]] if (ra, c) in N or (rb, c) in N]
        assert not inner, ('T-junction', ra, rb, c0, c1, inner)
        if (ra, rb, c0, c1) == ('i10', 'i10b', 'j3', 'j3b'): continue   # replaced by the mouth-end cell below
        cells.append((ra, rb, c0, c1))
def side_key(a, b): return tuple(sorted((a, b)))
BND = set()                                              # grid sides that run along the panel's edge
def bnd_run(kind, line, frm, to):
    if kind == 'row':
        ks = [COLS[k] for k in range(CI[frm], CI[to] + 1)]; ks = [c for c in ks if (line, c) in N]
        for x, y in zip(ks[:-1], ks[1:]): BND.add(side_key((line, x), (line, y)))
    else:
        ks = [ROWS[k] for k in range(RI[frm], RI[to] + 1)]; ks = [r for r in ks if (r, line) in N]
        for x, y in zip(ks[:-1], ks[1:]): BND.add(side_key((x, line), (y, line)))
bnd_run('row', 'i0', 'j0', 'j6'); bnd_run('col', 'j0', 'i0', 'i10'); bnd_run('col', 'j6', 'i0', 'i1')
bnd_run('row', 'i1', 'j4', 'j6'); bnd_run('col', 'j4', 'i1', 'i5'); bnd_run('row', 'i5', 'j4', 'j6')
bnd_run('col', 'j6', 'i5', 'i14'); bnd_run('row', 'i14', 'j3', 'j6'); bnd_run('row', 'i10', 'j0', 'j3'); bnd_run('col', 'j3', 'i10', 'i14')
CRE = {}                                                 # grid sides that are creases: key -> (tag, sharpness)
def crease_run(kind, line, frm, to, tag, sh):
    if kind == 'row':
        ks = [c for c in COLS[CI[frm]:CI[to] + 1] if (line, c) in N]; pairs = [((line, x), (line, y)) for x, y in zip(ks[:-1], ks[1:])]
    else:
        ks = [r for r in ROWS[RI[frm]:RI[to] + 1] if (r, line) in N]; pairs = [((x, line), (y, line)) for x, y in zip(ks[:-1], ks[1:])]
    for a_, b_ in pairs: CRE[side_key(a_, b_)] = (tag, sh)
crease_run('row', 'i9', 'j0', 'j3', 'nose_edge', 3.0)
# crown (chain 4, 28 deg convex) and valley (chain 102, 12 deg concave): the mesh's two long folds of the bonnet top;
# smooth they cost 3-4 mm along their whole length, so both become semi-sharp creases on their measured chains.
# Both stop one row short of the vent / headlight rings, whose outline corners are poles: no pole may sit on a crease.
crease_run('col', 'j3', 'i0b', 'i4', 'crown', float(os.environ.get('CROWN_S', '3')))
if float(os.environ.get('VALLEY_S', '2')) > 0: crease_run('col', 'j2', 'i0b', 'i3', 'valley', float(os.environ.get('VALLEY_S', '2')))    # nose leading edge (chain 18, 44 deg)
crease_run('col', 'j3b', 'i10b', 'i14', 'chin_lip', 3.0)  # chin lip (chain 40)
VIA = {}                                                 # grid sides drawn through extra points on the map (around openings)
VIA[side_key(('i5', 'j2'), ('i5', 'j2c'))] = [p.near_uv((590, -1572, 566))]
done = set()
for (ra, rb, c0, c1) in cells:
    for A_, B_ in (((ra, c0), (ra, c1)), ((rb, c0), (rb, c1)), ((ra, c0), (rb, c0)), ((ra, c1), (rb, c1))):
        k = side_key(A_, B_)
        if k in done: continue
        done.add(k); cr = CRE.get(k)
        p.edge(N[A_], N[B_], 1, path='bnd' if k in BND else 'line', via=VIA.get(k, ()), crease=cr[0] if cr else None, sharp=cr[1] if cr else 10)
for (ra, rb, c0, c1) in cells: p.patch(N[(ra, c0)], N[(ra, c1)], N[(rb, c1)], N[(rb, c0)])
# mouth-end cell: mouth end -> i10_j3b -> upper jog corner -> M -> mouth end, with M on the lip edge half way between
p.node('mouth_m', xyz=(653, -1990, 217), snap='bnd')
p.edge(N[('i10b', 'j3b')], 'mouth_m', 1, path='bnd'); p.edge('mouth_m', N[('i10', 'j3')], 1, path='bnd')
p.edge(N[('i10b', 'j3')], N[('i10b', 'j3b')], 1, path='bnd')
p.patch(N[('i10', 'j3')], N[('i10', 'j3b')], N[('i10b', 'j3b')], 'mouth_m')

# =====================================================================================================================
# rings inside the openings: outline (grid nodes, uncreased) -> one or more creased loops -> the opening's edge
def ring(outline, levels, name, corners=()):
    """outline: grid node keys around the opening in cycle order. levels: list of dicts(kind='chain'|'bnd'|'pts',
    chain=id, loop=id, crease=tag|None, sharp=..., inset=mm (how far toward the opening to place the level's points
    before snapping)). Each level gets one node per outline node; consecutive levels are joined by radial edges."""
    prev = [N[k] for k in outline]
    for t in range(len(prev)):                          # outline sides that belong to no grid cell (between two openings)
        a_, b_ = prev[t], prev[(t + 1) % len(prev)]
        if (a_, b_) not in p.edges and (b_, a_) not in p.edges:
            k = side_key(outline[t], outline[(t + 1) % len(outline)]); p.edge(a_, b_, 1, via=VIA.get(k, ()))
    # the opening's centre on the flat map: centroid of its edge loop (the map is conformal and ~1:1 in mm)
    from shapely.geometry import Polygon
    for li_, L_ in enumerate(levels):
        if L_['kind'] == 'bnd': edge_uv = p.UV[p.loops[L_['loop']]]
    # the game mesh's opening edges carry 1-4 mm jags and spikes; offsets and corners are taken from a cleaned outline
    _pg = Polygon(edge_uv).buffer(0).buffer(3, join_style=2).buffer(-6, join_style=2).buffer(3, join_style=2).simplify(1.5); edge_uv = np.array(_pg.exterior.coords)[:-1]
    # corners of the opening (outline turning > 25 deg); a ring node listed in `corners` sits exactly on the nearest one on
    # every level and is a corner vertex, so the creased rim and the edge keep the opening's square corners (a crease or
    # boundary polygon through a plain vertex cuts a 90 deg corner by about a sixth of the neighbouring spans)
    d1 = edge_uv - np.roll(edge_uv, 1, 0); d2 = np.roll(edge_uv, -1, 0) - edge_uv
    turn = np.degrees(np.abs(np.arctan2(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0], (d1 * d2).sum(1))))
    corner_uv = edge_uv[turn > 25]
    for li, L in enumerate(levels):
        cur = []
        if L['kind'] == 'offset':                       # closed map polyline: the opening's edge pushed outward by L['off'] mm
            L['poly'] = np.array(Polygon(edge_uv).buffer(L['off'], join_style=2 if corners else 1).exterior.coords)[:-1]
        for k, pn in zip(outline, prev):
            u0 = p.nodes[pn]['uv']
            nm = f'{name}{li}_{k[0]}_{k[1]}'
            snap = ('chain', L['chain']) if L['kind'] == 'chain' else ('loop', L['loop']) if L['kind'] == 'bnd' else ('poly', L['poly'])
            if k in corners:
                cu = corner_uv[np.argmin(np.linalg.norm(corner_uv - p.nodes[N[k]]['uv'], axis=1))]
                if L['kind'] == 'offset': cu = L['poly'][np.argmin(np.linalg.norm(L['poly'] - cu, axis=1))]
                p.node(nm, uv=cu, snap=snap, corner=(L['kind'] == 'bnd' or os.environ.get('RIMCORNER', '0') == '1'))
            else: p.node(nm, uv=u0, snap=snap)
            cur.append(nm)
        n = len(cur)
        for t in range(n):
            a_, b_ = cur[t], cur[(t + 1) % n]
            path = 'bnd' if L['kind'] == 'bnd' else 'poly' if L['kind'] == 'offset' else ('cloop' if L.get('closed') else 'line')
            p.edge(a_, b_, 1, path=path, loop=L.get('loop'), chain=L.get('chain'), poly=L.get('poly'), crease=L.get('crease'), sharp=L.get('sharp', 10))
            # optional (RADIAL_FROM): crease the diagonal edge at an opening's corner. It pulls the corner in sharply but on
            # this vent (17 mm deep wall, 4 mm from the rim) it folded the surface over itself; off by default. The vent's
            # corners are held by the edge corners (corner=True) and the short-span column j1a instead.
            if outline[t] in corners and li >= int(os.environ.get('RADIAL_FROM', '9')):
                p.edge(prev[t], cur[t], 1, crease=f'{name}_corner', sharp=10.0)
            else: p.edge(prev[t], cur[t], 1)
            p.patch(prev[t], prev[(t + 1) % n], cur[(t + 1) % n], cur[t])
        prev = cur
VENT_OUT = [('i4', 'j1'), ('i4', 'j1a'), ('i4', 'j1b'), ('i4', 'j1c'), ('i4', 'j2'), ('i5', 'j2'), ('i5b', 'j2'), ('i6', 'j2'), ('i6', 'j1c'), ('i6', 'j1b'), ('i6', 'j1a'), ('i6', 'j1'), ('i5b', 'j1'), ('i5', 'j1')]
HL_OUT = [('i5', 'j2'), ('i5', 'j2c'), ('i5', 'j3'), ('i5b', 'j3'), ('i6', 'j3'), ('i7', 'j3'), ('i8', 'j3'), ('i8', 'j2c'), ('i8', 'j2b'), ('i8', 'j2'), ('i7', 'j2'), ('i6', 'j2'), ('i5b', 'j2')]
SLOT_OUT = [('i11', 'j4'), ('i11', 'j5'), ('i12', 'j5'), ('i13', 'j5'), ('i13', 'j4'), ('i12', 'j4')]
LOOP = {}
for li, l in enumerate(p.loops):
    B_ = V[l]
    if B_[:, 1].max() < -1400 and B_[:, 1].min() > -1720 and B_[:, 2].min() > 450: LOOP['vent'] = li
    elif B_[:, 0].min() > 400 and B_[:, 2].min() > 300: LOOP['hl'] = li
    elif B_[:, 2].max() < 200 and B_[:, 1].min() > -2060: LOOP['slot'] = li
print('opening loops', LOOP)
ring(VENT_OUT, [dict(kind='offset', off=float(os.environ.get('VENT_OFF', '6')), crease='vent_crest', sharp=float(os.environ.get('VSH', '3'))),
                dict(kind='bnd', loop=LOOP['vent'])], 'v',
     corners={('i4', 'j1'), ('i4', 'j2'), ('i6', 'j2'), ('i6', 'j1')})
ring(HL_OUT, [dict(kind='chain', chain=121, closed=True, inset=20, crease='hl_pod', sharp=2.0),
              dict(kind='chain', chain=HLFL, closed=True, inset=22, crease='hl_flange', sharp=3.0),
              dict(kind='bnd', loop=LOOP['hl'], inset=40)], 'h')
# the slot is only 34 mm tall and its centre end is 10 mm from the grid's column i13: a rim loop 6 mm out made 4-6 mm
# cells that folded over themselves (1200 self-intersecting pairs). The slot's ring is the edge alone; its rim is left soft.
ring(SLOT_OUT, [dict(kind='bnd', loop=LOOP['slot'])], 's',
     corners={('i11', 'j4'), ('i11', 'j5'), ('i13', 'j5'), ('i13', 'j4')})

# =====================================================================================================================
p.build()
TARGET_CHAINS = {'crown': [4], 'valley': [102], 'nose_edge': [18], 'chin_lip': [40], 'vent_crest': [85, 70], 'hl_pod': [121], 'hl_flange': [51], 'slot_rim': [30, 21]}
for tag, chs in TARGET_CHAINS.items():           # crease targets = the measured feature chains (not our drawn paths)
    if tag in p.half_cage['lines']: p.half_cage['lines'][tag] = [V[p.chains[c]].tolist() for c in chs]
c = p.write('/home/claude/v9/out/front_clam_cage0.json', '/home/claude/v9/out/front_clam_lines.json', mirror=True, name='Miura P400 front clam')
print('cage', len(c['P']), 'points', len(c['F']), 'quads', len(c['crease']), 'creases', len(c['corners']), 'corners')
p.plot('/home/claude/v9/out/front_clam_layout.png', labels=False, dpi=60)
if os.environ.get('ZOOMS'):
    p.plot('/home/claude/v9/out/front_clam_zoom_s.png', labels=True, dpi=70, xlim=(540, 960), ylim=(30, 200))
if os.environ.get('ZOOMV'):
    p.plot('/home/claude/v9/out/front_clam_zoom_v.png', labels=True, dpi=60, xlim=(-290, -50), ylim=(-380, -60))
if os.environ.get('ZOOM'):
    p.plot('/home/claude/v9/out/front_clam_zoom_hl.png', labels=True, dpi=60, xlim=(-140, 290), ylim=(-200, 130))
    p.plot('/home/claude/v9/out/front_clam_zoom_fl.png', labels=True, dpi=60, xlim=(120, 720), ylim=(-60, 490))
# ---- diagnostics: worst-shaped cage quads by node name (half cage)
if os.environ.get('DIAG'):
    H = p.half_cage; inv = {v: k[1] for k, v in H['pid'].items() if k[0] == 'n'}
    def nm(v): return inv.get(v, f'#{v}')
    P_ = H['P']; rows_ = []
    for q in H['F']:
        Q = P_[q]; ang = []
        for k in range(4):
            u_ = Q[(k - 1) % 4] - Q[k]; w_ = Q[(k + 1) % 4] - Q[k]
            ang.append(np.degrees(np.arccos(np.clip(u_ @ w_ / (np.linalg.norm(u_) * np.linalg.norm(w_) + 1e-9), -1, 1))))
        rows_.append((min(ang), [nm(v) for v in q], [round(a) for a in ang]))
    for r in sorted(rows_)[:14]: print('quad', round(r[0]), r[1], r[2])
if os.environ.get('DIAG2'):
    for i in os.environ.get('DIAG2').split(','):
        for j in ('j3', 'j3b', 'j4', 'j5', 'j6'):
            if (i, j) in N:
                uv = p.nodes[N[(i, j)]]['uv']; print(i, j, 'map', uv.round(0), '3D', p.to3d(uv)[0].round(0))
