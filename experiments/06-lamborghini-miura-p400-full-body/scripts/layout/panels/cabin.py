# Miura P400 CABIN (half, mirrored about x = 0): roof, rain gutter, A-pillar + windscreen-base cowl, rear buttress (sail).
# Target: targets/cabin.obj (cabin_work/make_target.py): debris layer + hidden door-jamb wall/shelf at the pillar foot dropped,
# rolled edges peeled only where they exist (cabin_work/cabin_peel.py, 6 mm).
#
# The half is a disk shaped like a long strip with two blocks hanging off it (measured, see out/cabin_NOTES.md):
#   ROOF block   : centre cut | header | rear edge | roof-edge crease L_J (c18, convex ~43 deg, top of the gutter)
#   GUTTER       : L_J | drop face 13 mm | lip crease M1 (c1, ~65 deg) | under face 27 mm | boundary F (side-window top)
#   A-PILLAR     : boundary J (windscreen) | windscreen face | crease M1 (c3, ~63 deg) | outer face | boundary F
#                  (the gutter's two faces turn down into the pillar's two faces: the same two rows, M1 the same line)
#   FOOT + COWL  : J | cowl top | wall-top edge (now the boundary H)   -- one row to the centre
#   NECK/BUTTRESS: one column of cells between the slit/front edge D and the rear edge A+B; rows: L_J (c21 shallow valley),
#                  ridge c19 (~28 deg), two shoulder rows, waist c12 (concave fold), three plain rows, bottom edge.
import sys; sys.path.insert(0, '/home/claude/v9')
import numpy as np, trimesh
from layout import Panel
p = Panel('cabin', '/home/claude/v9/targets/cabin.obj', half=True, keep_side=+1, sharp_deg=8)

def uv_of(xyz):
    """flat-map position of the mesh point closest to xyz (barycentric, not nearest vertex: the roof triangles are 200 mm)"""
    cp, _, t = trimesh.proximity.closest_point(p.m, [xyz]); f = p.m.faces[t[0]]
    T = p.m.vertices[f]; v0, v1, v2 = T[1] - T[0], T[2] - T[0], cp[0] - T[0]
    G = np.array([[v0 @ v0, v0 @ v1], [v0 @ v1, v1 @ v1]]); l = np.linalg.solve(G, [v2 @ v0, v2 @ v1])
    w = np.array([1 - l.sum(), l[0], l[1]]); return w @ p.UV[f]
def N(name, xyz=None, uv=None, snap=None, corner=False):
    p.node(name, uv=uv_of(xyz) if xyz is not None else uv, snap=snap, corner=corner)
def lerp(a, b, t): return (1 - t) * p.nodes[a]['uv'] + t * p.nodes[b]['uv']
B = 'bnd'; CH = lambda i: ('chain', i)
C_ROOFEDGE, C_LIP, C_PILLAR, C_VALLEY, C_RIDGE, C_WAIST, C_WTOP = 18, 1, 3, 21, 19, 12, 26

# ---------------- roof: rows h (header), 1, 2, 3, a (rear);  columns 0 (centre), 1, 2, 3, J (roof edge L_J)
YS = {'1': 290, '2': 450, '3': 610}
N('r_h_0', (0, 92, 944), snap=B); N('r_h_1', (180, 95, 944), snap=B); N('r_h_2', (360, 104, 937), snap=B); N('r_h_3', (480, 123, 928), snap=B)
N('r_h_J', (556, 148, 919), snap=B, corner=True)                                   # RC: windscreen top corner, L_J starts
N('r_a_0', (0, 774, 925), snap=B); N('r_a_1', (180, 774, 921), snap=B); N('r_a_2', (360, 775, 913), snap=B)
N('r_a_3', (525, 776, 905), snap=B, corner=True)                                   # KC: rear edge kicks back here
N('r_a_J', (578, 757, 893), snap=B, corner=True)                                   # N_E: apex of the slit behind the gutter
X_J = {'1': (559, 290, 924), '2': (564, 450, 920), '3': (572, 610, 911)}
for k, y in YS.items():
    N(f'r_{k}_0', (0, y, 960), snap=B); N(f'r_{k}_J', X_J[k], snap=CH(C_ROOFEDGE))
for k in YS:
    for j, t in (('1', 0.33), ('2', 0.66)):
        p.nodes[f'r_{k}_{j}'] = dict(uv=lerp(f'r_{k}_0', f'r_{k}_J', t), corner=False)
    # column 3 bends from x 480 (front) to 525 (rear): interpolate between header and rear ends, then keep it ~45 mm in from L_J
    p.nodes[f'r_{k}_3'] = dict(uv=lerp(f'r_{k}_0', f'r_{k}_J', 0.87 + 0.04 * (int(k) - 1)), corner=False)
rows, cols = ['h', '1', '2', '3', 'a'], ['0', '1', '2', '3', 'J']
for i in rows:
    for a, b in zip(cols[:-1], cols[1:]):
        path = B if (i in ('h',) or (i == 'a' and b != 'J')) else 'line'
        p.edge(f'r_{i}_{a}', f'r_{i}_{b}', 1, path=path)
for j in cols:
    for a, b in zip(rows[:-1], rows[1:]):
        if j == '0': p.edge(f'r_{a}_{j}', f'r_{b}_{j}', 1, path=B)
        elif j == 'J': p.edge(f'r_{a}_{j}', f'r_{b}_{j}', 1, path='chain', chain=C_ROOFEDGE, crease='roof_edge', sharp=10)
        else: p.edge(f'r_{a}_{j}', f'r_{b}_{j}', 1)
for a, b in zip(rows[:-1], rows[1:]):
    for c, d in zip(cols[:-1], cols[1:]):
        p.patch(f'r_{a}_{c}', f'r_{a}_{d}', f'r_{b}_{d}', f'r_{b}_{c}')

# ---------------- gutter (outboard of L_J, from the windscreen corner RC to the slit N_E): lip M1 + boundary F
N('g_h_M', (566, 160, 909), snap=CH(C_LIP), corner=True)                           # PX: lip crease kinks 42 deg into the pillar crease
N('g_h_F', (540, 160, 901), snap=B, corner=True)                                   # F kinks 45 deg into the pillar's outer edge
for k, y in YS.items():
    N(f'g_{k}_M', (568 + 0.03 * (y - 160), y, 912), snap=CH(C_LIP)); N(f'g_{k}_F', (544 + 0.015 * (y - 160), y, 900), snap=B)
N('g_a_M', (587, 750, 877), snap=B, corner=True)                                   # lip ends at the slit
N('g_a_F', (560, 750, 869), snap=B, corner=True)                                   # side-window top-rear corner
for a, b in zip(rows[:-1], rows[1:]):
    p.edge(f'g_{a}_M', f'g_{b}_M', 1, path='chain', chain=C_LIP, crease='gutter_lip', sharp=10)
    p.edge(f'g_{a}_F', f'g_{b}_F', 1, path=B)
for k in rows:
    pa = B if k == 'a' else 'line'
    p.edge(f'r_{k}_J', f'g_{k}_M', 1, path=pa); p.edge(f'g_{k}_M', f'g_{k}_F', 1, path=pa)
for a, b in zip(rows[:-1], rows[1:]):
    p.patch(f'r_{a}_J', f'g_{a}_M', f'g_{b}_M', f'r_{b}_J'); p.patch(f'g_{a}_M', f'g_{a}_F', f'g_{b}_F', f'g_{b}_M')

# ---------------- A-pillar: J (windscreen edge) | M1 crease (c3) | F;  rows top (= RC/PX/Ft) 1 2 3 0 (bottom)
PJ = {'1': (596, 89, 873), '2': (668, -40, 783), '3': (727, -155, 683), '0': (744.7, -201.8, 638.3)}
PM = {'1': (614, 89, 856), '2': (667, -40, 785), '3': (735, -145, 666), '0': (756, -197, 618)}
PF = {'1': (588, 89, 848), '2': (641, 0, 777), '3': (705, -130, 670), '0': (735.6, -216.2, 592.6)}
for k in PJ:
    N(f'p_{k}_J', PJ[k], snap=B); N(f'p_{k}_M', PM[k], snap=CH(C_PILLAR)); N(f'p_{k}_F', PF[k], snap=B, corner=(k == '0'))
MITRE_S = 10
prow = [('r_h_J', 'g_h_M', 'g_h_F')] + [(f'p_{k}_J', f'p_{k}_M', f'p_{k}_F') for k in ('1', '2', '3', '0')]
for (j0, m0, f0), (j1, m1, f1) in zip(prow[:-1], prow[1:]):
    p.edge(j0, j1, 1, path=B); p.edge(m0, m1, 1, path='chain', chain=C_PILLAR, crease='pillar', sharp=10); p.edge(f0, f1, 1, path=B)
for j, m, f in prow[1:]: p.edge(j, m, 1); p.edge(m, f, 1)
p.edges[('p_0_M', 'p_0_F')].update(crease='foot', sharp=3)   # the pillar-foot facet folds along c11 (21 deg)
# the gutter -> pillar elbow is a mitre: mesh edge PX-Ft bends 38 deg; crease the cross line there
p.edges[('r_h_J', 'g_h_M')].update(crease='mitre', sharp=MITRE_S); p.edges[('g_h_M', 'g_h_F')].update(crease='mitre', sharp=MITRE_S)
for (j0, m0, f0), (j1, m1, f1) in zip(prow[:-1], prow[1:]):
    p.patch(j0, m0, m1, j1); p.patch(m0, f0, f1, m1)

# ---------------- pillar foot: the pillar's outer face ends in a small facet; the crease M1 runs on to the wall-top edge
N('f_Ja', (754.9, -228.1, 617.1), snap=B)
N('f_WT', (766.5, -211.3, 613.4), snap=B, corner=True)                             # wall-top rear end (crease reaches the edge)
N('f_P0', (765.8, -216.4, 592.6), snap=B, corner=True)
p.edge('p_0_J', 'f_Ja', 1, path=B); p.edge('p_0_M', 'f_WT', 1, crease='pillar', sharp=10)
p.edge('p_0_F', 'f_P0', 1, path=B); p.edge('f_P0', 'f_WT', 1, path=B); p.edge('f_Ja', 'f_WT', 1)
p.patch('p_0_J', 'p_0_M', 'f_WT', 'f_Ja'); p.patch('p_0_M', 'p_0_F', 'f_P0', 'f_WT')

# ---------------- cowl (windscreen base) to the centre: one row, J (glass edge) | H (front edge = wall top, then rolled edge peeled)
CJ = [(750.9, -268.7, 617.4), (744.5, -308.6, 617.8), (723.3, -380.8, 617.7), (693.4, -432.7, 618.7), (646.8, -483.3, 619.4),
      (597.2, -523.9, 619.6), (536.9, -560.8, 619.4), (450.0, -597.7, 619.2), (366.9, -621.4, 620.1), (302.8, -630.9, 620.5),
      (150, -647, 621), (0, -654.4, 621)]
CH_ = [(758.7, -267.1, 614.7), (752.3, -308.8, 615.3), (729.4, -384.3, 615.9), (698.9, -436.6, 617.3), (650.7, -488.8, 618.1),
       (601.2, -529.4, 618.4), (539.9, -567.2, 618.1), (452.0, -604.3, 617.9), (365.4, -629.4, 618.6), (306.8, -677.5, 615.4),
       (150, -698, 615.6), (0, -706.6, 615.8)]
# stations ~45 mm apart on the narrow (10 mm) curved strip: with ~100 mm the boundary B-spline cut 5-7 mm into the strip
HCORNER = {8, 9}                       # the front edge has two corners where the narrow strip widens into the centre cowl
prev = ('f_Ja', 'f_WT')
for i, (a, b) in enumerate(zip(CJ, CH_)):
    N(f'w_{i}_J', a, snap=B); N(f'w_{i}_H', b, snap=B, corner=(i in HCORNER))
    p.edge(prev[0], f'w_{i}_J', 1, path=B); p.edge(prev[1], f'w_{i}_H', 1, path=B)
    p.edge(f'w_{i}_J', f'w_{i}_H', 1, path=B if i == len(CJ) - 1 else 'line')
    p.patch(prev[0], prev[1], f'w_{i}_H', f'w_{i}_J'); prev = (f'w_{i}_J', f'w_{i}_H')

# ---------------- neck + buttress: one column between the front (slit, then edge D) and the rear edge (A, then B)
N('t_K2', (555, 821, 886), snap=B, corner=True)                                    # rear-edge corner of the roof tab
N('t_V', (584, 823, 883), snap=B)                                                  # L_J (shallow valley c21) reaches the rear edge
N('b_rD', (602, 764, 896), snap=B, corner=True); N('b_rB', (606, 824, 888), snap=B, corner=True)   # ridge c19 ends
BD = {'s1': (662, 741, 846), 's2': (754, 697, 738), 'wt': (795, 663, 658), 'w': (797, 647, 624), 'l0': (824, 631, 590), 'l1': (859, 584, 500), 'l2': (869, 531, 400), 'l3': (860, 470, 290), 'l4': (847, 425, 217), 'b': (834, 402, 181)}
BB = {'s1': (662, 819, 840), 's2': (750, 808, 740), 'wt': (791, 803, 667), 'w': (799, 801, 645), 'l0': (835, 800, 590), 'l1': (864, 806, 500), 'l2': (867, 818, 400), 'l3': (854, 835, 290), 'l4': (840, 847, 217), 'b': (831, 853, 186)}
for k in BD:
    N(f'b_{k}D', BD[k], snap=B, corner=(k in ('w', 'b', 'l4'))); N(f'b_{k}B', BB[k], snap=B, corner=(k in ('w', 'b')))
p.edge('r_a_J', 't_V', 1); p.edge('t_V', 't_K2', 1, path=B); p.edge('t_K2', 'r_a_3', 1, path=B)
p.patch('r_a_3', 'r_a_J', 't_V', 't_K2')                                             # roof tab
p.edge('r_a_J', 'b_rD', 1, path=B); p.edge('b_rD', 'b_rB', 1, path='chain', chain=C_RIDGE, crease='ridge', sharp=3); p.edge('b_rB', 't_V', 1, path=B)
p.patch('r_a_J', 'b_rD', 'b_rB', 't_V')                                             # channel behind the slit
WAIST_S = float(__import__('os').environ.get('WAIST_S', 10))
seq = ['r', 's1', 's2', 'wt', 'w', 'l0', 'l1', 'l2', 'l3', 'l4', 'b']
for a, b in zip(seq[:-1], seq[1:]):
    p.edge(f'b_{a}D', f'b_{b}D', 1, path=B); p.edge(f'b_{a}B', f'b_{b}B', 1, path=B)
for k in seq[1:]:
    if k == 'w': p.edge('b_wD', 'b_wB', 1, path='chain', chain=C_WAIST, crease='waist', sharp=WAIST_S)
    elif k == 'wt': p.edge('b_wtD', 'b_wtB', 1, path='chain', chain=C_WTOP, crease='waist_top', sharp=3)
    elif k == 'b': p.edge('b_bD', 'b_bB', 1, path=B)
    else: p.edge(f'b_{k}D', f'b_{k}B', 1)
for a, b in zip(seq[:-1], seq[1:]):
    p.patch(f'b_{a}D', f'b_{b}D', f'b_{b}B', f'b_{a}B')

# ---------------- consistent patch orientation on the map (counter-clockwise)
for i, pc in enumerate(p.patches):
    q = np.array([p.nodes[n]['uv'] for n in pc]); a = 0.5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
    if a < 0: p.patches[i] = [pc[0], pc[3], pc[2], pc[1]]
p.build()
c = p.write('/home/claude/v9/out/cabin_cage0.json', '/home/claude/v9/out/cabin_lines.json', mirror=True, name='Miura P400 cabin')
print('cage', len(c['P']), 'points', len(c['F']), 'quads', len(c['crease']), 'creases, corners', len(c['corners']))
if __name__ == '__main__' and '--plot' in sys.argv: p.plot('/home/claude/v9/out/cabin_layout.png', dpi=60)
