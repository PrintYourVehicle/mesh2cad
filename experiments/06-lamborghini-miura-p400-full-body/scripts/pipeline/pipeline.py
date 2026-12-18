#!/usr/bin/env python3
"""Everything after the fit, for one panel (experiment 06):
  cage quality -> NURBS sheet (STEP) -> .blend (+ SolidCraft reader check, + Blender subdivision comparison)
  -> SDF print solid (STL, per half for panels that cross the centre) -> back skin -> closed 3 mm cage -> CAD solid (STEP)
  -> checks: STEP read-back, OpenCASCADE self-intersections, Boolean half-cut, wall thickness; deviation from the game mesh.
usage: pipeline.py NAME fitted.json target.obj [--halves] [--stages a,b,...]   (writes out/NAME_* and out/NAME_qa.json)
With --stages, exactly the named stages run. Without it, every stage runs whose output does not exist yet."""
import argparse, json, os, subprocess, sys, re, numpy as np, trimesh
SK = '/home/claude/skills/mesh-to-subd-nurbs/scripts'; TK = '/home/claude/skills/print-ready-thickening/scripts'; V8 = '/home/claude/v8'
BLENDCHECK = '/home/claude/tools/blendcheck/target/debug/blendcheck'
ap = argparse.ArgumentParser(); ap.add_argument('name'); ap.add_argument('fit'); ap.add_argument('target')
ap.add_argument('--halves', action='store_true', help='thicken each half separately (panels that cross x = 0)')
ap.add_argument('--mirror-half', action='store_true', help='with --halves on a mirror-symmetric cage: thicken the +x half only and mirror it for the -x half')
ap.add_argument('--stages', default=''); ap.add_argument('--voxel-budget', default='35e6'); ap.add_argument('--thickness', default='3')
a = ap.parse_args(); _res = lambda f: os.path.abspath(f) if os.path.exists(f) else os.path.join('/home/claude/v9/out', f); a.target = _res(a.target); a.fit = _res(a.fit); N = a.name; force = set(a.stages.split(',')) if a.stages else set()
os.chdir('/home/claude/v9/out')
qa_f = f'{N}_qa.json'; qa = json.load(open(qa_f)) if os.path.exists(qa_f) else {}
def run(cmd, timeout=3600):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0: print(r.stdout[-2000:], r.stderr[-3000:]); raise SystemExit(f'failed: {cmd}')
    return r.stdout + r.stderr
def need(stage, *outs): return (stage in force) if force else not all(os.path.exists(o) for o in outs)
def save(): json.dump(qa, open(qa_f, 'w'), indent=1)
lim = a.fit.replace('.json', '_limit.npz')

# 1. cage quality and deviation (uniform area samples, both directions)
if need('quality', qa_f) or 'quality' not in qa:
    out = run(f'python3 {SK}/cage_quality.py {a.fit}'); qa['cage_quality'] = out.strip().splitlines()[0]
    c = json.load(open(a.fit)); qa['cage'] = dict(points=len(c['P']), quads=len(c['F']), creases=len(c['crease']),
                                                  semi_sharp=int(sum(1 for s in c.get('crease_s', []) if s < 10)), corners=len(c['corners']))
    d = np.load(lim); S = trimesh.Trimesh(d['X'], d['Tri'], process=False); m = trimesh.load(a.target, process=False, force='mesh')
    dev = {}
    for nm, A_, B_ in (('surface_to_mesh', S, m), ('mesh_to_surface', m, S)):
        p, _ = trimesh.sample.sample_surface_even(A_, 60000, seed=1); dd = trimesh.proximity.closest_point(B_, p)[1]
        dev[nm] = dict(p50=round(float(np.median(dd)), 3), p99=round(float(np.percentile(dd, 99)), 3), max=round(float(dd.max()), 3))
    qa['deviation_mm_uniform_area'] = dev; save(); print('quality', qa['cage'], dev)

# 2. NURBS sheet
if need('nurbs', f'{N}_NURBS_surface.step'):
    out = run(f'python3 {SK}/cage_to_nurbs_step.py {a.fit} {N}_NURBS_surface.step --level 5 --stride 2 --sew 0.01')
    qa['nurbs_sheet'] = [l for l in out.splitlines() if 'faces' in l or 'valid' in l][-1].strip(); save(); print('nurbs', qa['nurbs_sheet'])

# 3. blend + SolidCraft reader + Blender comparison
if need('blend', f'{N}_SubD_cage.blend'):
    run(f'python3 {SK}/cage_to_blend.py {a.fit} {N}_SubD_cage.blend'); [os.remove(f) for f in os.listdir('.') if f.endswith('.blend1')]
    out = run(f'{BLENDCHECK} {N}_SubD_cage.blend'); qa['solidcraft_reader'] = [l for l in out.splitlines() if 'FORM' in l][0][:200]
    out = run(f'Q=6 python3 {SK}/blendcmp.py {N}_SubD_cage.blend {lim}'); qa['blender_vs_ours'] = json.loads([l for l in out.splitlines() if l.startswith('{')][0])
    save(); print('blend', qa['solidcraft_reader'], qa['blender_vs_ours'])

# 4. SDF print solid(s) from the limit surface
d = np.load(lim); S = trimesh.Trimesh(d['X'], d['Tri'], process=True)
parts = [('', S)]
if a.halves:
    L = trimesh.intersections.slice_mesh_plane(S, [1, 0, 0], [0, 0, 0], cap=False); R = trimesh.intersections.slice_mesh_plane(S, [-1, 0, 0], [0, 0, 0], cap=False)
    parts = [('_L', L), ('_R', R)]
for sfx, P_ in parts:
    srf, sol = f'{N}_surface{sfx}.stl', f'{N}_3mm_print{sfx}.stl'
    if need('sdf', sol):
        P_.export(srf)
        if a.mirror_half and sfx == '_R':        # exact mirror image of the +x half (the cage is mirrored, so the surface is)
            m_ = trimesh.load(f'{N}_3mm_print_L.stl', process=False); m_.vertices[:, 0] *= -1; m_.faces = m_.faces[:, ::-1]; m_.export(sol)
            qa.setdefault('print_stl', {})[sol] = dict(qa['print_stl'][f'{N}_3mm_print_L.stl'], note='mirror of the _L half'); save()
            print('sdf', sol, 'mirrored from _L'); continue
        out = run(f'python3 {TK}/thicken.py {srf} {sol} --thickness {a.thickness} --voxel-budget {a.voxel_budget} --decimate 0.9', timeout=7200)
        v = run(f'python3 {TK}/verify_solid.py {sol} {srf}', timeout=3600)
        qa.setdefault('print_stl', {})[sol] = json.loads([l for l in v.splitlines() if l.startswith('{')][0]); save(); print('sdf', sol, qa['print_stl'][sol])

# 5. back skin, closed cage, CAD solid
if need('solid', f'{N}_3mm_solid.step'):
    backs = []
    for sfx, P_ in parts:
        run(f'python3 {SK}/back_skin.py {N}_3mm_print{sfx}.stl {N}_surface{sfx}.stl {N}_back{sfx}.obj'); backs.append(trimesh.load(f'{N}_back{sfx}.obj', force='mesh'))
    trimesh.util.concatenate(backs).export(f'{N}_back.obj')
    mx = '--mirror-x 0' if 'mir' in json.load(open(a.fit)) else ''
    out = run(f'python3 {SK}/cage_thicken.py {a.fit} {N}_3mm_cage.json --thickness {a.thickness} --back {N}_back.obj {mx}')
    qa['closed_cage'] = [l for l in out.splitlines() if 'closed cage' in l][-1].strip()
    out = run(f'python3 {SK}/cage_to_nurbs_step.py {N}_3mm_cage.json {N}_3mm_solid.step --level 5 --stride 2 --sew 0.01 --solid')
    qa['cad_solid'] = [l.strip() for l in out.splitlines() if 'solid:' in l or 'B-spline faces' in l]
    c = json.load(open(f'{N}_3mm_cage.json')); c['name'] = c.get('name', N).replace(' 3mm solid', '') + ' 3mm SubD solid'; json.dump(c, open(f'{N}_3mm_cage.json', 'w'))
    run(f'python3 {SK}/cage_to_blend.py {N}_3mm_cage.json {N}_3mm_SubD_cage.blend'); [os.remove(f) for f in os.listdir('.') if f.endswith('.blend1')]
    out = run(f'{BLENDCHECK} {N}_3mm_SubD_cage.blend'); qa['solidcraft_reader_3mm'] = [l for l in out.splitlines() if 'FORM' in l][0][:200]
    save(); print('solid', qa['closed_cage'], qa['cad_solid'])

# 6. checks on the CAD solid
if need('checks', f'{N}_checks.done'):
    out = run(f'python3 {V8}/readback.py {N}_3mm_solid.step'); qa['step_readback'] = [l.strip() for l in out.splitlines() if 'read' in l][:2]
    out = run(f'timeout 1800 python3 {V8}/bop_check.py {N}_3mm_solid.brep', timeout=2000); qa['bop_self_intersections'] = out.strip().splitlines()[-1]
    out = run(f'python3 {V8}/bool_test.py {N}_3mm_solid.brep'); qa['boolean_half_cut'] = out.strip().splitlines()[-1]
    nq = len(json.load(open(a.fit))['F'])
    out = run(f'cd {V8} && python3 wall_thick.py /home/claude/v9/out/{N}_3mm_cage.json={nq}'); qa['wall_thickness'] = [l.strip() for l in out.splitlines() if 'wall thickness' in l or 'thin zone' in l]
    open(f'{N}_checks.done', 'w').write('ok'); save(); print('checks', qa['bop_self_intersections'], qa['boolean_half_cut'], qa['wall_thickness'][:3])
print(json.dumps(qa, indent=1)[:3000])
