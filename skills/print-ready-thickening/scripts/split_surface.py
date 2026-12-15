#!/usr/bin/env python3
"""Cut an open design surface into print sections with planes (before thickening): flat cuts become flat walls that
can be glued. Each plane is given as 'nx,ny,nz,d' (keeps the side where n.p >= d); one output per combination.
usage: split_surface.py surface.stl outprefix --plane 1,0,0,0 --plane 0,1,0,-1300
       -> outprefix_0.stl ... (every combination of sides; empty pieces are skipped)"""
import argparse, itertools, numpy as np, trimesh
ap = argparse.ArgumentParser(); ap.add_argument('surface'); ap.add_argument('prefix'); ap.add_argument('--plane', action='append', default=[])
a = ap.parse_args()
m = trimesh.load(a.surface, process=False); m.merge_vertices()
planes = [np.array(list(map(float, p.split(',')))) for p in a.plane]
k = 0
for signs in itertools.product([1, -1], repeat=len(planes)):
    p = m
    for (n, s) in zip(planes, signs):
        nrm = n[:3] * s; org = nrm * (n[3] * s) / (nrm @ nrm)
        p = trimesh.intersections.slice_mesh_plane(p, nrm, org, cap=False)
        if p is None or len(p.faces) == 0: break
    if p is None or len(p.faces) == 0: continue
    p.merge_vertices(); p.export(f'{a.prefix}_{k}.stl'); print(f'{a.prefix}_{k}.stl', len(p.faces), 'triangles, area %.0f cm2' % (p.area / 100)); k += 1
