#!/usr/bin/env python3
"""Fitting target for the LEFT sill cover (experiment 06). Steps, each one checked by sections/pictures (see out/sill_left_NOTES.md):
 1. Left piece of the cleaned sill covers (panels_clean/miura_p400_sill_left.obj, x > 0).
 2. Put back the 32 triangles of the flat underside flange (z = 0..7) that the visibility cleaning of exp 02 removed: they are
    cleaning damage (ragged zig-zag notches between y = 56 and 783), not openings. They are taken unchanged from the raw game mesh
    (assets/.../panels_raw/miura_p400_sill_covers.obj); every cleaned triangle is also in the raw mesh, so step 1 + 2 = raw left piece.
 4. Peel the rolled edges (2-7 mm turned faces along the top-lip inner edge, the ends, the intake's rear lip) with
    sill_peel_edges.py (normal-based: flat in-plane edge triangles are kept, so the outline does not move).
 3. Drop the two END RETURNS: at y = -840 and along the diagonal rear end (y = 918..948) the game mesh turns the panel's end
    inward over ~20 mm in a plane facing -y / +y, closing the channel like an end cap (fake thickness, like the rolls; we add
    our own 3 mm wall with sharp rims). Faces within 35 mm of the end whose normal is within 35 deg of the end direction go.
 5. Drop the forward-turned strip along the intake's rear edge (see below).
usage: sill_make_target.py out.obj"""
import sys, subprocess, numpy as np, trimesh
RAW = '/tmp/m2c/assets/lamborghini-miura-p400/panels_raw/miura_p400_sill_covers.obj'
CLEAN = '/home/claude/v9/panels_clean/miura_p400_sill_left.obj'
c = trimesh.load(CLEAN, process=False, force='mesh'); c.merge_vertices()
r = trimesh.load(RAW, process=False, force='mesh'); r.merge_vertices()
r = [q for q in r.split(only_watertight=False) if q.vertices[:, 0].mean() > 0][0]
from scipy.spatial import cKDTree
d = cKDTree(r.triangles_center).query(c.triangles_center)[0]; assert d.max() < 1e-3, 'cleaned piece is not a subset of the raw piece'
d2 = cKDTree(c.triangles_center).query(r.triangles_center)[0]; back = d2 > 1e-3
print(f'restored {back.sum()} triangles (area {r.area_faces[back].sum():.0f} mm^2), z range {r.triangles_center[back][:, 2].min():.1f}..{r.triangles_center[back][:, 2].max():.1f}')
m = r
C, N = m.triangles_center, m.face_normals
front = (C[:, 1] < -840 + 35) & (N[:, 1] < -np.cos(np.radians(35)))
rear = (C[:, 1] > 948 - 65) & (N[:, 1] > np.cos(np.radians(35)))
print(f'end returns: front {front.sum()} tris {m.area_faces[front].sum():.0f} mm^2, rear {rear.sum()} tris {m.area_faces[rear].sum():.0f} mm^2')
m.update_faces(~(front | rear)); m.remove_unreferenced_vertices()
parts = m.split(only_watertight=False); m = max(parts, key=lambda q: q.area)
print(f'pieces {len(parts)} (kept the largest; dropped {sum(q.area for q in parts) - m.area:.1f} mm^2 of slivers)')
m.export('/tmp/sill_left_noreturns.obj')
subprocess.run([sys.executable, '/home/claude/v9/sill_peel_edges.py', '/tmp/sill_left_noreturns.obj', sys.argv[1], '8'], check=True)
m = trimesh.load(sys.argv[1], process=False, force='mesh'); m.merge_vertices()
# 5. The intake (the diagonal slot at y = 545..627, a real opening: it is in the raw game mesh, with smooth modelled edges) keeps
#    a 4-6 mm strip along its REAR side that turns forward (normal ~(0.6, -0.8, 0)), the rest of the bulge's turned-in leading
#    edge that the peel only partly removed. Drop it, so the opening's rear edge is the bulge's leading fold (chain c32).
sys.path.insert(0, '/home/claude/v9'); from layout import boundary_loops
L = boundary_loops(m.faces); hole = [l for l in L if m.vertices[l][:, 1].min() > 400][0]; V = m.vertices
pts = np.vstack([np.linspace(V[a], V[b], 12) for a, b in zip(hole, np.roll(hole, -1))]); dh = cKDTree(pts).query(V)[0]
N = m.face_normals; turned = np.all(dh[m.faces] < 9, axis=1) & (N[:, 1] < -0.5) & (N[:, 0] > 0.3)
print(f'intake rear strip: {turned.sum()} tris {m.area_faces[turned].sum():.0f} mm^2')
m.update_faces(~turned); m.remove_unreferenced_vertices()
m = max(m.split(only_watertight=False), key=lambda q: q.area)
m.export(sys.argv[1]); print(f'{sys.argv[1]}: {len(m.faces)} triangles, area {m.area:.0f} mm^2')
