import sys, numpy as np
sys.path.insert(0, '/home/claude/v9')
from layout import Panel
p = Panel('rear_clam', '/home/claude/v9/targets/rear_clam.obj', sharp_deg=8)
li = int(sys.argv[1]); thr = float(sys.argv[2]); l = p.loops[li]; X = p.V[l]; U = p.UV[l]
for k in range(len(l)):
    a, b, c = U[k-1], U[k], U[(k+1) % len(U)]; d1 = b-a; d2 = c-b
    t = np.degrees(np.arctan2(d1[0]*d2[1]-d1[1]*d2[0], d1@d2))
    print(k, X[k].round().astype(int).tolist(), U[k].round().astype(int).tolist(), round(t), '<<<' if abs(t) > thr else '')
