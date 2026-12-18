#!/usr/bin/env python3
"""Make the right-hand panel from the left-hand one by mirroring x -> -x: the fitted cage (faces reversed so normals
still point out; creases, sharpness, corners and pins carried over), its limit samples, its crease lines and the target
mesh. Also measures how far the game's own right-hand panel is from the mirrored left one (it should be ~0).
usage: mirror_panel.py left_name right_name"""
import sys, json, numpy as np, trimesh
L, R = sys.argv[1], sys.argv[2]; O = '/home/claude/v9/out/'; T = '/home/claude/v9/targets/'
c = json.load(open(O + f'{L}_fit.json'))
c['P'] = (np.array(c['P']) * [-1, 1, 1]).tolist(); c['F'] = [f[::-1] for f in c['F']]
if c.get('pin_xyz'): c['pin_xyz'] = (np.array(c['pin_xyz']) * [-1, 1, 1]).tolist()
c['name'] = c.get('name', L).replace('left', 'right').replace('Left', 'Right')
json.dump(c, open(O + f'{R}_fit.json', 'w'))
d = dict(np.load(O + f'{L}_fit_limit.npz')); d['X'] = d['X'] * [-1, 1, 1]; d['Tri'] = d['Tri'][:, ::-1]
np.savez(O + f'{R}_fit_limit.npz', **d)
try:
    ln = json.load(open(O + f'{L}_lines.json'))
    json.dump({k: [(np.array(q) * [-1, 1, 1]).tolist() for q in v] for k, v in ln.items()}, open(O + f'{R}_lines.json', 'w'))
except FileNotFoundError: pass
m = trimesh.load(T + f'{L}.obj', process=False, force='mesh'); m.vertices = m.vertices * [-1, 1, 1]; m.faces = m.faces[:, ::-1]
m.export(T + f'{R}.obj')
try:
    g = trimesh.load(f'/home/claude/v9/panels_clean/miura_p400_{R}.obj', process=False, force='mesh')
    P, _ = trimesh.sample.sample_surface_even(g, 50000); _, dd, _ = trimesh.proximity.closest_point(m, P)
    print(f'game {R} vs mirrored {L} target: p50 {np.median(dd):.2f} p99 {np.percentile(dd, 99):.2f} max {dd.max():.2f} mm '
          '(the target is peeled, so the edge strips differ by the peel width)')
except Exception as e: print('no game right-hand mesh to compare:', e)
print('wrote', R)
