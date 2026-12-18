#!/usr/bin/env python3
"""Markdown results table for experiment 06 from the per-panel QA files (out/<name>_qa.json), plus a combined qa json.
usage: results_table.py out.md out.json"""
import sys, json, re
P = ['front_clam', 'cabin', 'rear_clam', 'tail_panel', 'door_left', 'door_right', 'sill_left', 'sill_right']
rows, allq = [], {}
def g(q, *k, d='–'):
    for kk in k:
        if not isinstance(q, dict) or kk not in q: return d
        q = q[kk]
    return q
for n in P:
    q = json.load(open(f'/home/claude/v9/out/{n}_qa.json')); allq[n] = q
    cq = q.get('cage_quality', ''); m = re.search(r'interior poles (\d+) \(on creases (\d+)\)', cq); a40 = re.search(r'angle < 40: (\d+)', cq)
    dv = q.get('deviation_mm_uniform_area', {}); s2m, m2s = dv.get('surface_to_mesh', {}), dv.get('mesh_to_surface', {})
    ps = q.get('print_stl', {}); ip = sum(v.get('intersecting_triangle_pairs', 0) for v in ps.values() if isinstance(v, dict))
    ipn = ' (mirror)' if all('note' in v for v in ps.values()) and ps else ''
    vol = sum(v.get('volume_cm3', 0) for v in ps.values())
    bop = re.search(r'(\d+)', str(q.get('bop_self_intersections', ''))); wt = re.search(r'p5 ([\d.]+) p50 ([\d.]+)', ' '.join(q.get('wall_thickness', [''])[:1]))
    sv = re.search(r'volume ([\d.]+) cm3', ' '.join(q.get('cad_solid', [])))
    rows.append(f"| {n.replace('_', ' ')} | {g(q, 'cage', 'quads')} | {m.group(1) if m else '–'} / {m.group(2) if m else '–'} | {a40.group(1) if a40 else '–'} | "
                f"{s2m.get('p50', '–')} / {s2m.get('p99', '–')} / {s2m.get('max', '–')} | {m2s.get('p99', '–')} / {m2s.get('max', '–')} | "
                f"{g(q, 'blender_vs_ours', 'ours_to_blender_max')} | {vol:.0f} cm³, {ip} pairs{ipn} | "
                f"{sv.group(1) if sv else '–'} cm³, {bop.group(1) if bop else '–'} faces | {(wt.group(1) + ' / ' + wt.group(2)) if wt else '–'} |")
hdr = ('| Panel | Quads | Poles (all / on creases) | Quads < 40° | Surface → mesh p50 / p99 / max (mm) | Mesh → surface p99 / max (mm) '
       '| Blender vs ours max (mm) | 3 mm print STL (volume, self-intersecting triangle pairs) | 3 mm CAD solid (volume, BOP self-intersecting faces) | CAD wall p5 / p50 (mm) |\n'
       '|---|---|---|---|---|---|---|---|---|---|')
open(sys.argv[1], 'w').write(hdr + '\n' + '\n'.join(rows) + '\n'); json.dump(allq, open(sys.argv[2], 'w'), indent=1)
print(hdr); print('\n'.join(rows))
