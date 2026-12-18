# Rear clam (two rear wings + front cross-bar + middle bar + rear face with tail-light opening + lower valance), +x half,
# mirrored about x = 0. Target: targets/rear_clam.obj (rolled edges peeled at 6 mm). Feature reading: out/rear_clam_NOTES.md.
#
# ONE logical grid of ROWS (lines running front -> rear along the wing, and round onto the valance) and STATIONS (lines running
# across: from the opening edges at the top, over the wing, down the side, under the car).
#   rows    C, M, B, L0 (centre, bar middle, front-bar jog, lip bottom / bar seam) - only inside the bars
#           L1 lip top -> middle-bar root -> tail-panel opening edge; L2 crest; L3, L4 supports; L5 crown; L6, L7 side;
#           L8 arch flare (-> side row -> P -> ledge fold c21); L9 arch fold (-> side row -> rear-opening corner B);
#           L10 arch flange edge (-> side row); F11, Ffb front leg; L11..L14, Rt lower quarter (from the arch flange edge
#           at the bottom, round under the car); No, Mn, M2, Mv, Cv valance (x = 516, 425, 340, 150, 0)
#   stations s0 front edge; s1 front-bar lip top c33/35 -> front arch flare; s2 front-bar lip bottom -> front arch fold;
#           saf front arch flange edge; s3 s4 s5; sa middle-bar flange bottom -> rear arch flange edge -> bottom flange edge;
#           sb middle-bar fold c1 -> rear arch fold -> bottom fold; sc middle-bar rear edge -> rear flare / support;
#           sv0, sv1 (y ~1790, ~1940; under the car: valance front edge / notch top); se rear-face outline crease
#           c121 + c16 (top fold, rear corner) -> c10 (rear-opening side fold) -> valance rear edge; sR tail-light edge
#           (top + round + outer side) -> below the light corner -> rear-opening side edge; on the rear face sR2, sR3,
#           sR4 (x 650, 560, light inner edge), sM, sC.
# The arch flange is a ring: flare / fold / flange edge are rows over the arch top and stations down its front and rear sides
# (ring corners at the arch's 45 deg points). The engine opening, tail-panel opening, arch, rear opening, valance notch and
# tail light are cells left out of the grid.
import sys, os, numpy as np
sys.path.insert(0, '/home/claude/v9'); sys.path.insert(0, '/home/claude/v9/rear_clam_work')
from rc_common import load, chainpoly, loopseg, at, nearest_on, top, side, rear, below
p = load(); V = p.V
LIPT = chainpoly(p, [62, 63, 64]); CREST = chainpoly(p, [57, 55]); CROWN = chainpoly(p, [42, 44])
FLARE = V[p.chains[81]]; FOLD = chainpoly(p, [73, 76, 77, 88, 90, 92, 102, 100, 98, 95, 96])
EDGE = loopseg(p, 0, 82, 138); C121 = V[p.chains[121]]; C16 = V[p.chains[16]]; C10 = chainpoly(p, [11, 10, 7])
C21 = V[p.chains[21]]; C1 = V[p.chains[1]]; C35 = V[p.chains[35]]
LIPB = loopseg(p, 0, 0, 14); INNER = loopseg(p, 0, 230, 244)   # lip bottom (engine opening), inner edge (tail-panel opening)
N = {}
def nd(r, s, xyz=None, uv=None, snap=None, corner=False):
    nm = f'{r}_{s}'; p.node(nm, xyz=None if xyz is None else np.asarray(xyz, float), uv=uv, snap=snap, corner=corner); N[(r, s)] = nm
def uvn(r, s): return p.nodes[N[(r, s)]]['uv']
def lerp(r, s, a, b, t, snap=None):                  # node (r, s) on the flat map between nodes a and b (keys)
    nd(r, s, uv=(1 - t) * uvn(*a) + t * uvn(*b), snap=snap)
def X3(r, s): return p.to3d(uvn(r, s))[0]

# ---------------------------------------------------------------- front edge s0 (outline, top to bottom)
nd('C', 's0', (0, 783, 924), snap='bnd'); nd('M', 's0', (270, 784, 918), snap='bnd')
nd('B', 's0', (521, 786, 897), snap='bnd', corner=True)        # front-bar front edge / jog (outline turns 59 deg)
nd('L0', 's0', (548, 830, 886), snap='bnd', corner=True)       # end of the jog (-62 / -45 deg)
nd('L1', 's0', (579, 833, 881), snap='bnd'); nd('L2', 's0', CREST[0], snap='bnd')
nd('L5', 's0', (796, 812, 651), snap='bnd', corner=True)       # crown meets the front edge
for r, t in (('L3', 0.3), ('L4', 0.7)): lerp(r, 's0', ('L2', 's0'), ('L5', 's0'), t, snap='bnd')
for r, z in (('L6', 605), ('L7', 560), ('L8', 510), ('L9', 455), ('L10', 395), ('F11', 300)):
    nd(r, 's0', side(p, 845, z, near=(850, 840, z)), snap='bnd')
nd('Ffb', 's0', (832, 865, 189), snap='bnd', corner=True)      # front leg bottom-front corner

# ---------------------------------------------------------------- front bar (rows C, M, B, L0 x stations s0 s1 s2)
for r, x in (('C', 0), ('M', 270), ('B', 521)):
    nd(r, 's1', at(C35, 'x', max(x, 0.5)) if x > 0 else C35[-1])
    nd(r, 's2', (x, 899, 870), snap='bnd')
nd('L0', 's1', C35[0]); nd('L0', 's2', (564, 902, 840), snap='bnd')                   # A0: front-outer corner of the engine opening (r ~25 mm round)
nd('L1', 's1', LIPT[0])                                         # A1: lip-top corner (bar lip top c33/35 meets the wing's c62/63)

# ---------------------------------------------------------------- arch ring corners
# The ring corners sit low on the arch's front and rear sides (fold at z 420 / 400), so the ring rows L8 L9 L10 cover the
# arch top and upper sides, and leave the arch roughly level towards the front edge and the rear corner.
def up_out(pt, mm, sgn):                              # point on the side mm "outward" of pt (up, and forward (-1) / rearward (+1))
    q = np.asarray(pt, float) + np.array([0, sgn * 0.6 * mm, 0.8 * mm])
    return side(p, q[1], q[2], near=q)
fold_f = at(FOLD, 'z', 420, near=(865, 990, 420)); edge_f = at(EDGE, 'z', 420, near=(856, 985, 420))
fold_r = at(FOLD, 'z', 400, near=(865, 1640, 400)); edge_r = at(EDGE, 'z', 400, near=(848, 1640, 400))
nd('L10', 'saf', edge_f, snap='bnd'); nd('L9', 's2', fold_f); nd('L8', 's1', up_out(fold_f, 17, -1))
nd('L10', 'sa', edge_r, snap='bnd'); nd('L9', 'sb', fold_r); nd('L8', 'sc', up_out(fold_r, 17, +1))
def fold_y(y, z=500): return at(FOLD, 'y', y, near=(875, y, z))

# ---------------------------------------------------------------- stations over the top (rows L0 .. L5), y per station
YS = dict(s1=(None, 900, 915), s2=(None, 930, 945), saf=(950, 965, 990), s2c=(1065, 1065, 1065), s3=(1170, 1170, 1170), s4=(1320, 1320, 1320),
          s5=(1440, 1440, 1440), s5b=(1575, 1560, 1550), sa=(None, 1585, 1585), sb=(None, 1630, 1625), sc=(None, 1690, 1680),
          sv0=(1840, 1840, 1835), sv1=(2068, 2070, 2065))
for s, ys in YS.items():
    if ys[0] is not None:
        if s in ('sv0', 'sv1'): nd('L1', s, at(INNER, 'y', ys[0]), snap='bnd')
        else:
            nd('L0', s, at(LIPB, 'y', ys[0]), snap='bnd'); nd('L1', s, at(LIPT, 'y', ys[0]))
    nd('L2', s, at(CREST, 'y', ys[1])); nd('L5', s, at(CROWN, 'y', ys[2]))
nd('L1', 's2', at(LIPT, 'y', 925))
# the middle bar and its corners
# The lip (wing) and the bar's front flange are one wall that wraps a sharp vertical corner (c0) at the engine opening's
# rear-outer corner. Developed, the wall is straight there and the top surface round X spans 270 deg: X (lip-top corner)
# is a saddle point and gets 5 edges (wall corner X-M0, lip top, c1, bar root, station sb). The lip-top and c1 creases stop
# one node short of X (no pole on a crease).
nd('C', 'sa', (0, 1616, 659), snap='bnd'); nd('M', 'sa', (270, 1616, 652), snap='bnd'); nd('Lb', 'sa', (536, 1616, 642), snap='bnd')
nd('Lc', 'sa', (505, 1616, 645), snap='bnd'); nd('Lc', 'sb', at(C1, 'x', 505)); nd('Lc', 'sc', (505, 1671, 662), snap='bnd')   # bar row 30 mm inboard of the root: the c1 crease runs sharp to it (its last, fading segment is short)
nd('L0', 'sb', (551, 1617, 637), snap='bnd', corner=True)      # M0: bottom of the wall corner (engine opening's rear-outer corner)
nd('L0', 'sa', at(LIPB, 'y', 1603), snap='bnd'); nd('L1', 'sa', top(p, 554, 1603, near=(554, 1603, 676)))
for r, x in (('C', 0.5), ('M', 270), ('Lb', 536)): nd(r, 'sb', at(C1, 'x', x))
nd('L1', 'sb', C1[0])                                          # X: top of the wall corner (c1 meets the lip top)
nd('C', 'sc', (0, 1671, 672), snap='bnd'); nd('M', 'sc', (270, 1671, 668), snap='bnd'); nd('Lb', 'sc', (536, 1671, 657), snap='bnd')
nd('L1', 'sc', (546, 1675, 649), snap='bnd', corner=True)      # M3: bar rear edge meets the tail-panel opening edge
TOPS = ['s0', 's1', 's2', 'saf', 's2c', 's3', 's4', 's5', 's5b', 'sa', 'sb', 'sc', 'sv0', 'sv1']
# row L1b: between the lip top / inner edge and the crest (the crest's inboard support); near the rear it sits on the foot of
# the shelf inboard of the crest (c61), where the tail panel seats
L4T = dict(s2=0.8, saf=0.85, s2c=0.86, s3=0.87, s4=0.87, s5=0.85, s5b=0.82, sa=0.8)   # crown's inboard support; over the front-middle part it sits near
for s in TOPS[1:]:                                                 # the concave line of the crown's small step (c46 / c48)
    lerp('L3', s, ('L2', s), ('L5', s), 0.3); lerp('L4', s, ('L2', s), ('L5', s), L4T.get(s, 0.72))

# ---------------------------------------------------------------- arch: flare L8, fold L9, edge L10 over the top
for s, y in (('s2c', 1065), ('s3', 1170), ('s4', 1320), ('s5', 1440), ('s5b', 1530)):
    nd('L8', s, at(FLARE, 'y', y, near=(868, y, 550))); nd('L9', s, fold_y(y)); nd('L10', s, at(EDGE, 'y', y, near=(863, y, 535)), snap='bnd')
nd('L8', 's2', up_out(fold_y(1012), 17, -0.3)); nd('L8', 'saf', up_out(fold_y(1040), 17, 0)); nd('L9', 'saf', fold_y(1025))
nd('L8', 'sb', up_out(fold_y(1622, 430), 17, 0.3)); nd('L8', 'sa', up_out(fold_y(1590), 17, 0)); nd('L9', 'sa', fold_y(1605))
for s in ['s1', 's2', 'saf', 's2c', 's3', 's4', 's5', 's5b', 'sa', 'sb', 'sc']:
    lerp('L6', s, ('L5', s), ('L8', s), 0.33); lerp('L7', s, ('L5', s), ('L8', s), 0.67)

# ---------------------------------------------------------------- front leg: s1 flare-down, s2 fold-down, saf edge-down
for r, zf, zs in (('L9', None, 400), ('L10', 380, 365), ('F11', 290, 290)):
    if zf: nd(r, 's2', at(FOLD, 'z', zf, near=(860, 950, zf)))
    f = at(FOLD, 'z', zs, near=(860, 950, zs)); nd(r, 's1', side(p, f[1] - 20, zs, near=(f[0], f[1] - 20, zs)))
nd('F11', 'saf', at(EDGE, 'z', 290, near=(838, 927, 290)), snap='bnd')
nd('Ffb', 's2', FOLD[0]); nd('Ffb', 'saf', (817, 918, 187), snap='bnd', corner=True)
nd('Ffb', 's1', (832, 895, 188), snap='bnd')

# ---------------------------------------------------------------- rear arch side, bottom flange: sa edge, sb fold, sc support
RE = dict(L11=(835, 1668, 313), L12=(802, 1683, 203), L13=(748, 1694, 123), L14=(660, 1706, 76))
for r, xyz in RE.items(): nd(r, 'sa', xyz, snap='bnd')
nd('Rt', 'sa', (559, 1709, 65), snap='bnd', corner=True)       # end of the bottom flange (outline turns 98 deg)
nd('L10', 'sb', at(FOLD, 'z', 355, near=(858, 1660, 355)))
for r in ('L11', 'L12', 'L13', 'L14'): nd(r, 'sb', nearest_on(FOLD, X3(r, 'sa')))
nd('Rt', 'sb', (561, 1711, 52), snap='bnd')                    # fold end (flange end edge = outline)

# ---------------------------------------------------------------- rear-face outline crease se, light sR
nd('L1', 'se', (522, 2166, 548), snap='bnd', corner=True)      # J1: tail-panel opening edge meets the rear top fold
nd('L2', 'se', at(C121, 'x', 557)); nd('L3', 'se', at(C121, 'x', 615)); nd('L4', 'se', at(C121, 'x', 675))
nd('L5', 'se', C16[-1], corner=True)                           # K: crown, rear top fold c121 and rear corner c16 meet
nd('L6', 'se', at(C16, 'z', 500)); nd('L7', 'se', at(C16, 'z', 430))
nd('L8', 'se', C16[0], corner=True)                            # P: rear corner c16, ledge fold c21, side fold c10 meet
LL = p.loops[1]; LV = V[LL]
def light(xyz):                                       # map position of the point of the light's edge nearest to xyz (interpolated)
    q = np.asarray(xyz, float); best = (1e18, None)
    for k in range(len(LL)):
        a_, b_ = LV[k], LV[(k + 1) % len(LL)]; d_ = b_ - a_; t = np.clip((q - a_) @ d_ / max(d_ @ d_, 1e-12), 0, 1)
        dd = np.linalg.norm(a_ + t * d_ - q)
        if dd < best[0]: best = (dd, (1 - t) * p.UV[LL[k]] + t * p.UV[LL[(k + 1) % len(LL)]])
    return best[1]
def ndl(r, s, xyz, corner=False): nd(r, s, uv=light(xyz), snap=('loop', 1), corner=corner)
ndl('L2', 'sR', (572, 2137, 492)); ndl('L3', 'sR', (620, 2134, 491)); ndl('L4', 'sR', (668, 2131, 488))
ndl('L5', 'sR', (710, 2127, 476)); ndl('L6', 'sR', (738, 2116, 446))
ndl('L7', 'sR', (743, 2101, 380), corner=True)                 # light bottom-outer corner (r ~12 round: node at its middle)
ndl('L7', 'sR2', (650, 2101, 371)); ndl('L7', 'sR3', (560, 2103, 371))
nd('L7', 'sR4', uv=0.5 * (p.UV[LL[34]] + p.UV[LL[35]]), snap=('loop', 1), corner=True)   # light bottom-inner corner (r ~15 round: node at its middle)
ndl('T1', 'sR4', (486, 2137, 481), corner=True)                # light top-inner corner (r ~20 round: node at its middle)
nd('T0', 'sR4', (516, 2143, 508), snap='bnd', corner=True)     # J2: rear-face top edge meets the jog
nd('Jm', 'se', (519, 2155, 528), snap='bnd')                   # middle of the jog
# ledge fold c21 = row L8 beyond P, ledge edge = row L9 beyond B
for s, x in (('sR', 751), ('sR2', 650), ('sR3', 560), ('sR4', 488), ('sM', 270), ('sC', 0.5)): nd('L8', s, at(C21, 'x', x))
nd('L9', 'sR', (747, 2061, 336), snap='bnd', corner=True)      # B: rear-opening top-outer corner (ledge edge meets side edge)
for s, x in (('sR2', 650), ('sR3', 560), ('sR4', 488), ('sM', 270), ('sC', 0)): nd('L9', s, (x, 2066 + 0.026 * (616 - x), 337), snap='bnd')
nd('T0', 'sM', (270, 2155, 513), snap='bnd'); nd('T0', 'sC', (0, 2161, 516), snap='bnd')
for s, x, z in (('sM', 270, 455), ('sC', 0, 445)): nd('T1', s, rear(p, x, z, near=(x, 2140, z)))
for s, x, z in (('sM', 270, 385), ('sC', 0, 385)): nd('L7', s, rear(p, x, z, near=(x, 2110, z)))
nd('Tm', 'sR4', uv=light((480, 2121, 428)), snap=('loop', 1))   # middle of the light's straight inner edge
for s, x, z in (('sM', 270, 418), ('sC', 0, 415)): nd('Tm', s, rear(p, x, z, near=(x, 2125, z)))
nd('L9', 'se', at(C10, 'z', 306, near=(748, 2080, 306)))

# ---------------------------------------------------------------- rear quarter side and underside: sc, sv0, sv1, se, sR
SIDE_Z = dict(sv0=dict(L8=440, L9=380, L10=320, L11=255, L12=185), sv1=dict(L8=420, L9=360, L10=300, L11=245, L12=195))
SIDE_Y = dict(sv0=dict(L8=1800, L9=1800, L10=1800, L11=1800, L12=1800), sv1=dict(L8=2045, L9=2030, L10=2012, L11=1995, L12=1975))
for s, zs in SIDE_Z.items():     # sv1 runs ~40 mm in front of the rear-opening side fold c10 (its support line)
    for r, z in zs.items(): y = SIDE_Y[s][r]; nd(r, s, side(p, y, z, near=(830, y, z)))
UNDER = dict(sv0=dict(L13=(715, 1790), L14=(640, 1790)), sv1=dict(L13=(705, 1940), L14=(635, 1940)))
for s, d in UNDER.items():
    for r, (x, y) in d.items(): nd(r, s, below(p, x, y, near=(x, y, 100)))
nd('Rt', 'sv0', (564, 1821, 78), snap='bnd', corner=True)      # valance root: concave outline corner (-89 deg)
nd('Rt', 'sv1', below(p, 578, 1940, near=(578, 1940, 100)))
for s in ('sv0', 'sv1'):
    lerp('L6', s, ('L5', s), ('L8', s), 0.33); lerp('L7', s, ('L5', s), ('L8', s), 0.67)
    lerp('L3', s, ('L2', s), ('L5', s), 0.3); lerp('L4', s, ('L2', s), ('L5', s), 0.72)
# sc below the flare corner: support ~18 mm outside the fold
for r in ('L9', 'L10', 'L11', 'L12', 'L13', 'L14'):
    lerp(r, 'sc', (r, 'sb'), (r, 'sv0'), 0.12)
nd('Rt', 'sc', (562, 1740, 58), snap='bnd')
# side fold c10 (se) and side edge (sR) for rows L10 .. L14, Rt
EDGE_R = dict(L10=(741, 2049, 304), L11=(730, 2035, 272), L12=(710, 2017, 234), L13=(686, 2003, 207), L14=(632, 1987, 174))
for r, xyz in EDGE_R.items():
    nd(r, 'sR', xyz, snap='bnd'); nd(r, 'se', nearest_on(C10, np.array(xyz, float)))
nd('Rt', 'sR', (587, 1989, 171), snap='bnd', corner=True)      # flange end, outer corner (+85 deg)
nd('Rt', 'se', (588, 2003, 164), snap='bnd', corner=True)      # flange end, inner corner (-97 deg)

# ---------------------------------------------------------------- valance
nd('No', 'sv0', (516, 1821, 78), snap='bnd', corner=True)      # notch outer front corner (+77 deg)
nd('No', 'sv1', (473, 1936, 117), snap='bnd'); nd('Mn', 'sv1', (425, 1953, 127), snap='bnd'); nd('M2', 'sv1', (376, 1932, 115), snap='bnd')
nd('M2', 'sv0', (350, 1872, 89), snap='bnd', corner=True); nd('Mv', 'sv0', (290, 1823, 69), snap='bnd'); nd('Cv', 'sv0', (0, 1812, 65), snap='bnd')   # notch front-inner round (r ~60): node at its middle; nd('Cv', 'sv0', (0, 1812, 65), snap='bnd')
for r, x in (('Mv', 230), ('Cv', 0.5)): nd(r, 'sv1', below(p, x, 1945, near=(x, 1945, 120)))
for r, x in (('No', 500), ('Mn', 425), ('M2', 340), ('Mv', 210), ('Cv', 0)): nd(r, 'se', (x, 2004, 161), snap='bnd')

# ---------------------------------------------------------------- row L1b
for s_ in ['s0', 's1', 's2', 'saf', 's2c', 's3', 's4', 's5', 's5b', 'sa', 'sb', 'sc', 'sv0']:
    lerp('L1b', s_, ('L1', s_), ('L2', s_), 0.5, snap='bnd' if s_ == 's0' else None)
nd('L1b', 'sv1', top(p, 539, 2068, near=(539, 2068, 535)))        # shelf foot (c61 runs out at y 2063; measured in sections)
SHELF = np.array([[537, 2063, 533], [542, 2095, 539], [550, 2135, 547], [552, 2167, 551.]])   # foot of the rise to the crest
nd('L1b', 'se', at(C121, 'x', 538)); ndl('L1b', 'sR', (532, 2139, 492))
# ---------------------------------------------------------------- station sw: support line ~25 mm in front of se (the rear-face
# outline crease c121 / c16, then the side fold c10, then the valance rear edge), from the inner edge to the valance centre
nd('L1', 'sw', at(INNER, 'y', 2135), snap='bnd'); nd('L1b', 'sw', SHELF[2]); nd('L2', 'sw', at(CREST, 'y', 2140)); nd('L5', 'sw', at(CROWN, 'y', 2128))
for r in ('L3', 'L4'): lerp(r, 'sw', (r, 'sv1'), (r, 'se'), 0.72)
for r in ('L6', 'L7', 'L8', 'L9', 'L10', 'L11', 'L12', 'L13', 'L14', 'Rt', 'No', 'Mn', 'M2', 'Mv', 'Cv'):
    a_, b_ = uvn(r, 'sv1'), uvn(r, 'se'); dmap = np.linalg.norm(b_ - a_)
    lerp(r, 'sw', (r, 'sv1'), (r, 'se'), float(np.clip(1 - 25.0 / dmap, 0.4, 0.85)))
# =====================================================================================================================
# cells: (row a, row b, station c, station d) -> quad (a,c) (a,d) (b,d) (b,c)
CELLS = []
def block(rows, sts, skip=()):
    for a, b in zip(rows[:-1], rows[1:]):
        for c, d in zip(sts[:-1], sts[1:]):
            if (a, c) in skip: continue
            CELLS.append((a, b, c, d))
block(['C', 'M', 'B', 'L0'], ['s0', 's1', 's2'])                                    # front bar
block(['L0', 'L1'], ['s0', 's1', 's2', 'saf', 's2c', 's3', 's4', 's5', 's5b', 'sa', 'sb'])        # lip strip (last cell ends at the wall corner M0-X)
block(['C', 'M', 'Lc', 'Lb'], ['sa', 'sb', 'sc'])                                         # middle bar
MAIN_S = ['s0', 's1', 's2', 'saf', 's2c', 's3', 's4', 's5', 's5b', 'sa', 'sb', 'sc', 'sv0', 'sv1', 'sw', 'se']
block(['L1', 'L1b', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'L8', 'L9', 'L10'], MAIN_S)        # wing top + side over the arch
block(['L10', 'F11', 'Ffb'], ['s0', 's1', 's2', 'saf'])                             # front leg
block(['L10', 'L11', 'L12', 'L13', 'L14', 'Rt'], ['sa', 'sb', 'sc', 'sv0', 'sv1', 'sw', 'se', 'sR'])   # rear quarter
block(['L1b', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'L8', 'L9', 'L10'], ['se', 'sR'])        # strip beside the light, wedge, flange corner
block(['L7', 'L8', 'L9'], ['sR', 'sR2', 'sR3', 'sR4', 'sM', 'sC'])                  # rear face below the light, ledge
block(['T0', 'T1', 'Tm', 'L7'], ['sR4', 'sM', 'sC'])                                      # rear face inboard of the light
block(['Rt', 'No'], ['sv0', 'sv1', 'sw', 'se']); block(['No', 'Mn', 'M2'], ['sv1', 'sw', 'se']); block(['M2', 'Mv', 'Cv'], ['sv0', 'sv1', 'sw', 'se'])
QUADS = [[N[(a, c)], N[(a, d)], N[(b, d)], N[(b, c)]] for a, b, c, d in CELLS]
# the jog at the tail-panel opening's rear corner (J1 - Jm - J2): two cells instead of (L1..L2) x (se..sR)
QUADS += [[N[('Lb', 'sa')], N[('Lb', 'sb')], N[('L1', 'sb')], N[('L0', 'sb')]],    # bar flange cell at the wall corner
          [N[('Lb', 'sb')], N[('Lb', 'sc')], N[('L1', 'sc')], N[('L1', 'sb')]]]    # bar root cell
QUADS += [[N[('Jm', 'se')], N[('L1b', 'sR')], N[('L1b', 'se')], N[('L1', 'se')]],
          [N[('Jm', 'se')], N[('T0', 'sR4')], N[('T1', 'sR4')], N[('L1b', 'sR')]]]

# creases: chains of (row, station) keys
CR = []
def crease(keys, tag, sh):
    for a, b in zip(keys[:-1], keys[1:]): CR.append((N[a], N[b], tag, sh))
def row(r, sts): return [(r, s) for s in sts]
def col(s, rows): return [(r, s) for r in rows]
SH = dict(lip=3, bar_lip=3, c1=10, crest=3, crown=3, fold=10, top_fold=10, rear_corner=10, ledge_fold=10, side_fold=10)
crease(col('s1', ['C', 'M', 'B', 'L0', 'L1']), 'bar_lip', SH['bar_lip'])
crease(row('L1', ['s1', 's2', 'saf', 's2c', 's3', 's4', 's5', 's5b', 'sa']), 'lip', SH['lip'])
crease(col('sb', ['C', 'M', 'Lc', 'Lb']), 'c1', SH['c1'])
crease(row('L2', MAIN_S), 'crest', SH['crest'])
crease(row('L5', MAIN_S), 'crown', SH['crown'])
crease(row('L9', ['s2', 'saf', 's2c', 's3', 's4', 's5', 's5b', 'sa', 'sb']) , 'fold', SH['fold'])
crease(col('s2', ['L9', 'L10', 'F11', 'Ffb']), 'fold', SH['fold'])
crease(col('sb', ['L9', 'L10', 'L11', 'L12', 'L13', 'L14', 'Rt']), 'fold', SH['fold'])
crease(col('se', ['L1', 'L1b', 'L2', 'L3', 'L4', 'L5']), 'top_fold', SH['top_fold'])
crease(row('L1b', ['sv1', 'sw', 'se']), 'shelf', 2)
crease(col('sR', ['L8', 'L9']), 'flange_corner', 10)    # ledge / side-flange corner edge (B up to the ledge fold next to P)
crease(col('sv1', ['L1', 'L1b']), 'band_valley', 2)   # transverse valley across the inner band at y ~2063
crease(col('se', ['L5', 'L6', 'L7', 'L8']), 'rear_corner', SH['rear_corner'])
crease(row('L8', ['se', 'sR', 'sR2', 'sR3', 'sR4', 'sM', 'sC']), 'ledge_fold', SH['ledge_fold'])
crease(col('se', ['L8', 'L9', 'L10', 'L11', 'L12', 'L13', 'L14', 'Rt']), 'side_fold', SH['side_fold'])

# =====================================================================================================================
if __name__ == '__main__' or True:
    import collections
    # sanity: every quad edge, used by <= 2 quads
    E = collections.Counter(tuple(sorted((q[t], q[(t + 1) % 4]))) for q in QUADS for t in range(4))
    bad = [e for e, n in E.items() if n > 2]
    assert not bad, bad
    D = collections.Counter((q[t], q[(t + 1) % 4]) for q in QUADS for t in range(4))     # consistent winding: each directed edge once
    assert not [e for e, n in D.items() if n > 1], ('inconsistent winding', [e for e, n in D.items() if n > 1][:6])
    for q in QUADS:
        for t in range(4):
            a, b = q[t], q[(t + 1) % 4]
            if (a, b) not in p.edges and (b, a) not in p.edges: p.edge(a, b, 1)
    for a, b, tag, sh in CR:
        k = (a, b) if (a, b) in p.edges else (b, a)
        assert k in p.edges, ('crease not on a quad edge', a, b)
        p.edges[k]['crease'] = tag; p.edges[k]['sharp'] = float(sh)
    for q in QUADS: p.patch(*q)
    p.build()
    TARGET = {'lip': [LIPT], 'bar_lip': [C35], 'c1': [C1], 'crest': [CREST], 'crown': [CROWN], 'fold': [FOLD],
              'top_fold': [C121], 'shelf': [SHELF], 'flange_corner': [np.array([[747, 2061, 336], [748, 2075, 338], [751, 2091, 341.]])], 'band_valley': [np.array([[521, 2061, 527], [537, 2064, 533.]])], 'rear_corner': [C16], 'ledge_fold': [C21], 'side_fold': [C10]}
    for tag, polys in TARGET.items():
        if tag in p.half_cage['lines']: p.half_cage['lines'][tag] = [np.asarray(q).tolist() for q in polys]
    c = p.write('/home/claude/v9/out/rear_clam_cage0.json', '/home/claude/v9/out/rear_clam_lines.json', mirror=True, name='Miura P400 rear clam')
    print('cage', len(c['P']), 'points', len(c['F']), 'quads', len(c['crease']), 'creases', len(c['corners']), 'corners')
    if os.environ.get('PLOT', '1') == '1':
        p.plot('/home/claude/v9/out/rear_clam_layout.png', labels=False, dpi=60)
    if os.environ.get('ZOOM'):
        x0, x1, y0, y1 = map(float, os.environ['ZOOM'].split(','))
        p.plot('/home/claude/v9/out/rear_clam_zoom.png', labels=True, dpi=60, xlim=(x0, x1), ylim=(y0, y1))
if os.environ.get('DIAG'):
    import collections
    H = p.half_cage; inv = {v: k[1] for k, v in H['pid'].items() if k[0] == 'n'}
    P_ = H['P']; F_ = H['F']
    E = collections.Counter(tuple(sorted((q[t], q[(t + 1) % 4]))) for q in F_ for t in range(4))
    bnd = set(v for e, n in E.items() if n == 1 for v in e); fv = collections.Counter(v for q in F_ for v in q)
    on_mirror = set(v for v in range(len(P_)) if abs(P_[v][0]) < 0.75)
    print('irregular boundary:', [(inv.get(v), fv[v]) for v in bnd if fv[v] not in (1, 2) and v not in on_mirror])
    print('1-face boundary (corners?):', [(inv.get(v), p.nodes[inv[v]]['corner']) for v in bnd if fv[v] == 1 and v not in on_mirror])
    print('2-face but corner=True:', [inv.get(v) for v in bnd if fv[v] == 2 and inv.get(v) and p.nodes[inv[v]]['corner']])
    rows_ = []
    for q in F_:
        Q = P_[q]; ang = []
        for k in range(4):
            u_ = Q[(k - 1) % 4] - Q[k]; w_ = Q[(k + 1) % 4] - Q[k]
            ang.append(np.degrees(np.arccos(np.clip(u_ @ w_ / (np.linalg.norm(u_) * np.linalg.norm(w_) + 1e-9), -1, 1))))
        rows_.append((min(ang), [inv.get(v, v) for v in q], [round(a) for a in ang], round(float(min(np.linalg.norm(Q - np.roll(Q, 1, 0), axis=1))))))
    for r in sorted(rows_)[:22]: print('quad', round(r[0]), r[1], r[2], 'shortest side', r[3])
import json as _json
_json.dump({k[1]: int(v) for k, v in p.half_cage['pid'].items() if k[0] == 'n'}, open('/home/claude/v9/rear_clam_work/names.json', 'w'))
