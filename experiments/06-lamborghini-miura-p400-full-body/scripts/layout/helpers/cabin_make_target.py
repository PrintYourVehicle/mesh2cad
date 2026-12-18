# Build targets/cabin.obj from the cleaned cabin panel:
#  1. drop the two 14-triangle debris pieces (a copy of the roof skin 1.25 mm UNDER the roof at the filled vent, x 149-452, y 691-770: hidden layer)
#  2. drop the pillar-foot door-jamb wall + shelf ("flap") on both sides: ray tests show 99 % / 97 % of their view directions blocked, 86-94 % by the door
#  3. peel the rolled edges only where an edge is rolled (cabin_peel.py, 6 mm), then keep the largest piece
import numpy as np, trimesh, subprocess
m = trimesh.load('/home/claude/v9/panels_clean/miura_p400_cabin.obj', process=False, force='mesh'); m.merge_vertices()
a_all = m.area
m = max(m.split(only_watertight=False), key=lambda q: q.area); a1 = m.area
c = m.triangles_center; n = m.face_normals; ax = np.abs(c[:, 0])
wall = (ax > 690) & (c[:, 1] < -213) & (c[:, 1] > -450) & (c[:, 2] < 613.5) & (np.abs(n[:, 2]) < 0.35)
flap = (ax > 690) & (c[:, 1] < -213) & (c[:, 1] > -450) & (c[:, 2] < 600)
drop = wall | flap
print(f'debris dropped {a_all - a1:.0f} mm2; wall {m.area_faces[wall].sum():.0f} mm2, flap {m.area_faces[flap & ~wall].sum():.0f} mm2 (both sides) dropped; faces {drop.sum()}')
m.update_faces(~drop); m.remove_unreferenced_vertices()
m.export('/home/claude/v9/cabin_work/cabin_prepeel.obj')
subprocess.run(['python3', '/home/claude/v9/cabin_work/cabin_peel.py', '/home/claude/v9/cabin_work/cabin_prepeel.obj', '/tmp/cabin_peeled.obj', '6'], check=True)
t = trimesh.load('/tmp/cabin_peeled.obj', process=False, force='mesh'); t.merge_vertices()
ps = t.split(only_watertight=False); big = max(ps, key=lambda q: q.area)
print('pieces', [len(q.faces) for q in ps], 'kept', len(big.faces), 'faces, area', round(big.area))
big.export('/home/claude/v9/targets/cabin.obj')
# 4. the game mesh is triangulated differently left and right, so the peel bites differently on the narrow cowl strip
#    (it removed the -x cowl entirely between x -366 and -530). Make the target exactly symmetric: keep the +x half, mirror it.
h = trimesh.intersections.slice_mesh_plane(big, [1, 0, 0], [0, 0, 0], cap=False); h.merge_vertices()
h.vertices[np.abs(h.vertices[:, 0]) < 1e-6, 0] = 0.0
mr = h.copy(); mr.vertices[:, 0] *= -1; mr.faces = mr.faces[:, ::-1]
s = trimesh.util.concatenate([h, mr]); s.merge_vertices(digits_vertex=4)
s = max(s.split(only_watertight=False), key=lambda q: q.area)
print('symmetric target: faces', len(s.faces), 'area', round(s.area), 'boundary loops', len(trimesh.grouping.group_rows(s.edges_sorted, require_count=1)) )
# 5. the peel left the rolled bottom edge of the buttress in place for y < ~650 (long triangles reach in beyond 6 mm): cut it
#    off along the roll crease (4.2 mm above the edge; the plane matches the peeled height at y 700-845)
a0 = s.area
s = trimesh.intersections.slice_mesh_plane(s, [0, -0.0127, 1], [0, 420, 180.6], cap=False); s.merge_vertices()
c = s.triangles_center; rr = (np.abs(c[:, 0]) > 820) & (c[:, 1] < 432) & (c[:, 2] < 222)   # last 40 mm of the rolled front edge at the bottom corner
print(f'buttress bottom roll cut: {a0 - s.area:.0f} mm2; front-bottom corner roll remnant: {s.area_faces[rr].sum():.0f} mm2')
s.update_faces(~rr); s.remove_unreferenced_vertices()
s.export('/home/claude/v9/targets/cabin.obj')
