#!/usr/bin/env python3
"""Right-hand panel outputs from the left-hand ones, by mirroring x -> -x (faces reversed so normals still point out):
3 mm print STL, closed 3 mm cage -> 3 mm CAD solid STEP and its .blend Form. Run after mirror_panel.py and the light
pipeline stages for the right-hand name.  usage: mirror_outputs.py left_name right_name"""
import sys, json, os, subprocess, numpy as np, trimesh
L, R = sys.argv[1], sys.argv[2]; os.chdir('/home/claude/v9/out')
SK = '/home/claude/skills/mesh-to-subd-nurbs/scripts'
def run(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: print(r.stdout[-1500:], r.stderr[-1500:]); raise SystemExit('failed: ' + c)
    return r.stdout + r.stderr
m = trimesh.load(f'{L}_3mm_print.stl', process=False); m.vertices[:, 0] *= -1; m.faces = m.faces[:, ::-1]; m.export(f'{R}_3mm_print.stl')
c = json.load(open(f'{L}_3mm_cage.json'))
c['P'] = (np.array(c['P']) * [-1, 1, 1]).tolist(); c['F'] = [f[::-1] for f in c['F']]
for k in ('pin_xyz',):
    if c.get(k): c[k] = (np.array(c[k]) * [-1, 1, 1]).tolist()
c['name'] = c.get('name', L).replace('left', 'right'); json.dump(c, open(f'{R}_3mm_cage.json', 'w'))
out = run(f'python3 {SK}/cage_to_nurbs_step.py {R}_3mm_cage.json {R}_3mm_solid.step --level 5 --stride 2 --sew 0.01 --solid')
run(f'python3 {SK}/cage_to_blend.py {R}_3mm_cage.json {R}_3mm_SubD_cage.blend')
for f in os.listdir('.'):
    if f.endswith('.blend1'): os.remove(f)
qf = f'{R}_qa.json'; q = json.load(open(qf)) if os.path.exists(qf) else {}
ql = json.load(open(f'{L}_qa.json'))
q['cad_solid'] = [l.strip() for l in out.splitlines() if 'solid:' in l or 'B-spline faces' in l]
q['print_stl'] = {f'{R}_3mm_print.stl': dict(list(ql.get('print_stl', {}).values())[0], note=f'mirror of {L}_3mm_print.stl')}
q['checks_note'] = f'mirror image of {L}: closed cage, print STL and the checks on them are the same as for {L}'
for k in ('closed_cage', 'bop_self_intersections', 'boolean_half_cut', 'wall_thickness'):
    if k in ql: q[k] = ql[k]
json.dump(q, open(qf, 'w'), indent=1); print(R, q['cad_solid'])
