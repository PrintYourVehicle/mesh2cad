# Miura P400 LEFT DOOR (x > 0 side; not mirrored). Target: targets/door_left.obj (door_work/door_peel.py: rolled edges peeled
# on the front, bottom, lower rear edge and the ledge's inner edge; the window frame has no roll and is kept as it is).
#
# Why not layout.Panel: the door is genus 1. Its window-frame bar is a closed flat tube (~30 x 3.5 mm) joined to the door top
# at its root (y 557-641) and to the frame header ("cap") at its top, so LSCM cannot flatten it. door_layout3d.Door is the
# same method with explicit 3D nodes and quads (see door_layout3d.py).
#
# What the door is (measured, see out/door_left_NOTES.md):
#   skin (gently curved, z 175-610) -> rounded SHOULDER (chain c55, convex ~18 deg/edge) -> flat LEDGE (window sill, ~50 mm,
#   inward) with a soft second line (c21) -> ledge inner edge = outline (front part, V tip at y -439, jog at y -208/-195);
#   rear part: the SAIL (inner window-frame wall, ~65 deg) grows out of the ledge from y ~430 (a step that starts at zero height:
#   foot line = concave crease, top line = the LIP FOLD, a 12-19 mm inward flange whose free edge is the outline);
#   the BAR (outer window-frame member) = closed tube: square front face (corners OF / IF, ~80-96 deg) and a thin rear knife;
#   the CAP (frame header) = a 3 mm hairpin plate over the sail top: upper plate (free edge = outline), fold (F2/F1 = the bar's
#   OF/IF carried over the top), lower sheet joined to the sail top line, rear bullnose.
# Grid: rows r0 bottom, r1, r2, r3 shoulder, r4 ledge line, r5 ledge inner edge / sail foot; columns C0 front, C1a/C1b (jog),
# C2, C3 lip edge, C4 lip fold, C5 bar front = sail middle, C5b (skin only, continues up the bar's outer face as OM), C6 rear.
import sys; sys.path.insert(0, '/home/claude/v9')
import numpy as np, os
from door_layout3d import Door
LF0 = float(os.environ.get('LF0', 3.0))   # sharpness where the sail step starts (zero height at y ~430)

p = Door('door_left', '/home/claude/v9/targets/door_left.obj')
V = p.V; vid = p.vid
loop = p.loop

# ---------- design lines (mesh polylines)
def wline(pts, step=5.0):          # polyline through waypoints (mesh feature-edge points), densified and snapped to the mesh
    P = np.asarray(pts, float); out = [P[0]]
    for a, b in zip(P[:-1], P[1:]):
        n = max(1, int(np.linalg.norm(b - a) / step)); out += [a + (b - a) * t for t in np.linspace(0, 1, n + 1)[1:]]
    out = np.array(out); return np.vstack([out[:1], p.snap_many(out[1:-1]), out[-1:]])
shoulder = wline([(801, -509, 595), (805, -404, 594), (807, -301, 593), (807, -193, 592), (808, -71, 592), (809, 52, 592),
                  (809, 171, 593), (810, 286, 595), (805, 393, 601), (795, 473, 611), (797, 558, 615), (797, 636, 622)])   # c55
ledge_ln = wline([(769, -395, 612), (770, -301, 612), (771, -208, 612), (782, -71, 606), (785, 52, 604), (788, 171, 604),
                  (791, 286, 605), (790, 352, 606), (780, 450, 612), (795, 557, 615)])       # c21, then onto the bar's IF foot
fin_in = V[p.sharp_path(vid((795, 557, 615)), vid((795, 641, 621)))]             # c7 (bar inner face meets the ledge)
lipfold = V[p.sharp_path(vid((752, 429, 616)), vid((599.2, 692.3, 875.3)))]      # c50 + its last bit to the cap front
sailfoot = wline([(752, 429, 616), (750, 449, 620), (749, 542, 621), (746.6, 641.9, 624.2)])    # c45/c47 (concave)
OFl = V[p.sharp_path(vid((797, 566, 620)), vid((635.2, 723.2, 874.4)))]          # c36  bar outer-front corner
IFl = V[p.sharp_path(vid((795, 557, 615)), vid((633.8, 721.8, 872.7)))]          # c13 + c35 bar inner-front corner
tipl = V[p.sharp_path(vid((794.9, 640.6, 621.1)), vid((632.5, 745.4, 869.8)))]    # bar rear knife (c2 and its foot)
F2l = V[p.sharp_path(vid((635.2, 723.2, 874.4)), vid((605.7, 693.4, 878.0)))]    # cap upper fold (continues OF)
F1l = V[p.sharp_path(vid((633.8, 721.8, 872.7)), vid((606.3, 692.6, 875.8)))]    # cap lower fold (continues IF)
Ltop = V[p.sharp_path(vid((599.2, 692.3, 875.3)), vid((604.4, 745.0, 869.1)))]   # sail top meets the cap's lower sheet
bottom = V[[v for v in loop if V[v, 2] < 260 and V[v, 1] > -560]]; bottom = bottom[np.argsort(bottom[:, 1])]
frontE = V[[v for v in loop if V[v, 1] < -500 and V[v, 2] < 600]]; frontE = frontE[np.argsort(frontE[:, 2])]
rearE = V[[v for v in loop if V[v, 1] > 380 and V[v, 0] > 800 and V[v, 2] < 612]]; rearE = rearE[np.argsort(rearE[:, 2])]
lipE = V[p.bnd_path(vid((731.6, 409.1, 615.3)), vid((588.8, 690.2, 875.3)))]       # lip free edge (outline)
sailR = V[p.bnd_path(vid((746.6, 641.9, 624.2)), vid((604.4, 745.0, 869.1)))]      # sail rear edge (outline)
inner = V[p.bnd_path(vid((709.3, -438.9, 616.2)), vid((731.6, 409.1, 615.3)))]     # ledge inner edge (outline)

at, frac = p.at, p.frac
def bot(y): return at(bottom, 1, y)
def sk(y, z): return p.ray(y, z)

# ---------- main grid: column y per row (r0 .. r3), rows r4/r5 on their lines
cols = {   # name: (y at r0, y at r1, y at r2, y at r3)
    'C0b': (-430, -410, -385, -360), 'C1a': (-300, -280, -260, -240), 'C1b': (-70, -100, -130, -160), 'C2': (150, 150, 150, 150),
    'C3': (200, 260, 330, 395), 'C4': (240, 300, 380, 450), 'C4b': (280, 345, 430, 505), 'C5': (320, 395, 480, None), 'C5b': (355, 445, 530, float(os.environ.get('OMY', 628)))}
for c, ys in cols.items():
    z0 = bot(ys[0])[2]
    p.node(f'r0_{c}', bot(ys[0]))
    z3 = at(shoulder, 1, ys[3])[2] if ys[3] is not None else 620
    p.node(f'r1_{c}', sk(ys[1], z0 + (z3 - z0) * 0.33)); p.node(f'r2_{c}', sk(ys[2], z0 + (z3 - z0) * 0.66))
    y2b = ys[2] + 0.6 * ((ys[3] if ys[3] is not None else 566) - ys[2]); p.node(f'r2b_{c}', sk(y2b, z0 + (z3 - z0) * 0.88))
    if ys[3] is not None: p.node(f'r3_{c}', at(shoulder, 1, ys[3]))
# C0 = front edge, all on the outline; C6 = rear edge (outline)
p.node('r0_C0', V[vid((843.5, -544.5, 174.2))], corner=True)
p.node('r1_C0', at(frontE, 2, 320)); p.node('r2_C0', at(frontE, 2, 455)); p.node('r2b_C0', at(frontE, 2, 545))
p.node('r3_C0', V[vid(shoulder[0])])
p.node('r4_C0', V[vid((757, -488, 611))])
p.node('r5_C0', V[vid((709.3, -438.9, 616.2))], corner=True)                       # V tip of the ledge
p.node('r0_C6', V[vid((834.0, 389.3, 180.1))], corner=True)
p.node('r1_C6', at(rearE, 2, 320)); p.node('r2_C6', at(rearE, 2, 455)); p.node('r2b_C6', at(rearE, 2, 545))
p.node('r3_C6', V[vid((806.6, 635.1, 610.3))], corner=True)                                       # skin rear-top corner (bar's outer-rear foot)
p.node('r4_C6', V[vid((794.9, 640.6, 621.1))])                                       # bar rear knife foot (outline)
p.node('r5_C6', V[vid((746.6, 641.9, 624.2))])                                       # sail foot rear end (outline)
# ledge rows
p.node('r5_C0b', at(inner, 1, -330)); p.node('r4_C0b', p.snap(0.5 * (at(inner, 1, -330) + at(shoulder, 1, -360))))
for c, y in (('C1a', -225), ('C1b', -180), ('C2', 150), ('C3', 405), ('C4', 450), ('C4b', 505)):  # r4 nodes
    p.node(f'r4_{c}', at(ledge_ln, 1, y))
p.node('r3_C5', V[vid((797, 566, 620))], corner=True); p.node('r4_C5', V[vid((795, 557, 615))], corner=True)   # bar front corners' feet (OF, IF)
p.node('r5_C1a', V[vid((771.3, -208.2, 611.7))], corner=True)
p.node('r5_C1b', V[vid((757.1, -194.6, 617.1))], corner=True)
p.node('r5_C2', at(inner, 1, 150))
p.node('r5_C3', V[vid((731.6, 409.1, 615.3))], corner=True)                                       # lip starts (concave outline point)
p.node('r5_C4', V[vid((752, 429, 616))])
p.node('r5_C4b', at(sailfoot, 1, 495)); p.node('r5_C5', at(sailfoot, 1, 557))

# ---------- sail: rows s1 (z 700), s2 (z 790), top
for r, z in (('s0', 650), ('s1', 710), ('s2', 790)):
    a = at(lipfold, 2, z); b = at(sailR, 2, z)
    p.node(f'{r}_C3', at(lipE, 2, z)); p.node(f'{r}_C4', a); p.node(f'{r}_C6', b)
    p.node(f'{r}_C4b', p.snap(0.75 * a + 0.25 * b)); p.node(f'{r}_C5', p.snap(0.5 * (a + b)))
p.node('t_C3', V[vid((581.5, 690.1, 877.4))], corner=True)                            # plate front-inner corner (lip edge top)
p.node('t_C4', V[vid((599.2, 692.3, 875.3))])                                        # lip fold top = cap front, lower
p.node('t_C4b', frac(Ltop, 0.25)); p.node('t_C5', frac(Ltop, 0.5))
p.node('t_C6', V[vid((604.4, 745.0, 869.1))])                                        # sail rear edge top (outline)

# ---------- bar tube: stations k = 1..3 between the root ring and the top ring
def ring(t):
    tip = frac(tipl, t); of = frac(OFl, t); if_ = frac(IFl, t)
    # outer face = side of OF; walk 3 mm from the tip towards OF and IF on the surface (snap keeps it on the right face
    # because the start point is pushed outward / inward along the local face normal)
    n_out = np.cross(of - tip, frac(tipl, min(t + 0.02, 1)) - tip); n_out /= np.linalg.norm(n_out)
    if n_out[0] < 0: n_out = -n_out
    ro = tip + 3.0 * (of - tip) / np.linalg.norm(of - tip); ri = tip + 3.0 * (if_ - tip) / np.linalg.norm(if_ - tip)
    om = 0.5 * (of + ro)
    return dict(OF=of, IF=if_, Ro=p.snap(ro + 1.0 * n_out), Ri=p.snap(ri - 1.0 * n_out), OM=p.snap(om + 1.0 * n_out))
BT = [float(x) for x in os.environ.get('BT', '0.12,0.35,0.6,0.82').split(',')]
for k, t in enumerate(BT, 1):
    for key, x in ring(t).items(): p.node(f'b{k}_{key}', x)
# root ring = main-grid points: OF=r3_C5, OM=r3_C5b, Ro=r3_C6, Ri=r4_C6, IF=r4_C5. Top ring (e) at the cap's outer edge:
p.node('e_OF', V[vid((635.2, 723.2, 874.4))]); p.node('e_IF', V[vid((633.8, 721.8, 872.7))])
p.node('e_Ro', V[vid((634.2, 741.6, 872.3))]); p.node('e_Ri', V[vid((632.5, 745.4, 869.8))])
p.node('e_OM', p.snap((635.2, 732.0, 873.3)))
# cap
p.node('c_F2f', V[vid((605.7, 693.4, 878.0))]); p.node('c_F2m', frac(F2l, 0.5)); p.node('c_F1m', frac(F1l, 0.5)); p.node('c_FEm', V[vid((580.2, 708.8, 875.4))]); p.node('c_F1f', V[vid((606.3, 692.6, 875.8))])
p.node('c_FEa', V[vid((578.9, 728.1, 872.9))], corner=True); p.node('c_FEb', V[vid((596.9, 728.8, 873.5))], corner=True)
p.node('c_Roe', V[vid((599.3, 741.0, 872.3))], corner=True)

# ---------- quads
R = ['r0', 'r1', 'r2', 'r2b', 'r3']
C = ['C0', 'C0b', 'C1a', 'C1b', 'C2', 'C3', 'C4', 'C4b', 'C5', 'C5b', 'C6']
for i in range(4):                                   # skin
    for j in range(len(C) - 1):
        p.quad(f'{R[i]}_{C[j]}', f'{R[i]}_{C[j+1]}', f'{R[i+1]}_{C[j+1]}', f'{R[i+1]}_{C[j]}')
CL = ['C0', 'C0b', 'C1a', 'C1b', 'C2', 'C3', 'C4', 'C4b', 'C5']
for j in range(len(CL) - 1):                         # ledge r3..r4 (the bar's root opening C5..C6 is left open)
    p.quad(f'r3_{CL[j]}', f'r3_{CL[j+1]}', f'r4_{CL[j+1]}', f'r4_{CL[j]}')
CL5 = CL + ['C6']
for j in range(len(CL5) - 1):                        # ledge r4..r5
    p.quad(f'r4_{CL5[j]}', f'r4_{CL5[j+1]}', f'r5_{CL5[j+1]}', f'r5_{CL5[j]}')
S = ['r5', 's0', 's1', 's2', 't']; SC = ['C3', 'C4', 'C4b', 'C5', 'C6']
for i in range(4):                                   # sail + lip
    for j in range(4):
        p.quad(f'{S[i]}_{SC[j]}', f'{S[i]}_{SC[j+1]}', f'{S[i+1]}_{SC[j+1]}', f'{S[i+1]}_{SC[j]}')
# bar: rings 0..4; around: OF -> OM -> Ro -> Ri -> IF -> OF
rings = [dict(OF='r3_C5', OM='r3_C5b', Ro='r3_C6', Ri='r4_C6', IF='r4_C5')] + \
        [{k: f'b{i}_{k}' for k in ('OF', 'OM', 'Ro', 'Ri', 'IF')} for i in range(1, len(BT) + 1)] + \
        [{k: f'e_{k}' for k in ('OF', 'OM', 'Ro', 'Ri', 'IF')}]
AR = ['OF', 'OM', 'Ro', 'Ri', 'IF']
for i in range(len(rings) - 1):
    a, b = rings[i], rings[i + 1]
    for j in range(5):
        u, w = AR[j], AR[(j + 1) % 5]
        if i == 0 and (u, w) == ('Ro', 'Ri'): pass   # root rear face: its foot r3_C6-r4_C6 is outline
        p.quad(a[u], a[w], b[w], b[u])
# cap (frame header)
p.quad('t_C4', 'c_F1f', 'c_F2f', 't_C3')             # front end of the header
p.quad('t_C4', 't_C4b', 'c_F1m', 'c_F1f')            # lower sheet, front
p.quad('t_C4b', 't_C5', 'e_IF', 'c_F1m')
p.quad('t_C5', 't_C6', 'e_Ri', 'e_IF')               # lower sheet, rear
p.quad('c_F1f', 'c_F1m', 'c_F2m', 'c_F2f')           # hairpin fold (continues the bar's front face)
p.quad('c_F1m', 'e_IF', 'e_OF', 'c_F2m')
p.quad('c_F2f', 'c_F2m', 'c_FEm', 't_C3')            # upper plate, front
p.quad('c_F2m', 'e_OF', 'c_FEa', 'c_FEm')
p.quad('e_OF', 'e_OM', 'c_FEb', 'c_FEa')             # upper plate, middle
p.quad('e_OM', 'e_Ro', 'c_Roe', 'c_FEb')             # upper plate, rear
p.quad('t_C6', 'e_Ri', 'e_Ro', 'c_Roe')              # rear bullnose (continues the bar's rear face)

# ---------- creases (tag -> feature curve)
def cr(seq, tag, s): [p.crease(a, b, tag, s) for a, b in zip(seq[:-1], seq[1:])]
p.line('lipfold', lipfold); p.crease('r5_C4', 's0_C4', 'lipfold', LF0); cr(['s0_C4', 's1_C4', 's2_C4', 't_C4'], 'lipfold', 3.0)
p.line('sailfoot', sailfoot); p.crease('r5_C4', 'r5_C4b', 'sailfoot', LF0); cr(['r5_C4b', 'r5_C5', 'r5_C6'], 'sailfoot', 3.0)
fin_out = wline([(797, 566, 620), (797, 600, 619), (797, 636, 622), (806.6, 635.1, 610.3)])
p.line('fin_out', fin_out); cr(['r3_C5', 'r3_C5b', 'r3_C6'], 'fin_out', float(os.environ.get('FO', 2.0)))
p.line('fin_in', fin_in); p.crease('r4_C5', 'r4_C6', 'fin_in', 3.0)
p.line('OF', np.vstack([OFl, F2l])); cr(['r3_C5'] + [f'b{i}_OF' for i in range(1, len(BT) + 1)] + ['e_OF', 'c_F2m', 'c_F2f'], 'OF', 3.0)
p.line('IF', np.vstack([IFl, F1l])); cr(['r4_C5'] + [f'b{i}_IF' for i in range(1, len(BT) + 1)] + ['e_IF', 'c_F1m', 'c_F1f'], 'IF', 3.0)
elbow = V[p.sharp_path(vid((633.8, 721.8, 872.7)), vid((632.5, 745.4, 869.8)))]
if os.environ.get('ELB', '0') == '1': p.line('elbow_in', elbow); p.crease('e_IF', 'e_Ri', 'elbow_in', 3.0)
p.line('ltop', Ltop); cr(['t_C4', 't_C4b', 't_C5', 't_C6'], 'ltop', 3.0)

if __name__ == '__main__':
    c = p.build()
    p.write('/home/claude/v9/out/door_left_cage0.json', '/home/claude/v9/out/door_left_lines.json', name='Miura P400 door left')
    print('cage', len(c['P']), 'points', len(c['F']), 'quads', len(c['crease']), 'creases', 'corners', len(c['corners']))
    p.plot('/home/claude/v9/out/door_left_layout.png')
