# Extract the outer body panels, weld, scale to real size in mm, save each as OBJ + summary.
import bpy, numpy as np, json, trimesh, sys
SRC = '/mnt/user-data/uploads/9e22fd69-Lamborghini_Miura_P400_body_model.blend'
PANELS = {'front_clam': 'hood_a_LODS0 carpaint', 'cabin': 'body_a_LODS0 carpaint', 'rear_clam': 'bumperR_a_LODS0 carpaint',
          'door_L': 'doorLF_a_LODS0 carpaint', 'door_R': 'doorRF_a_LODS0 carpaint', 'tail_panel': 'trunk_a_LODS0 carpaint',
          'sill_covers': 'skirtL_a_LODS0|AndOthers carpaint_secondary'}
bpy.ops.wm.open_mainfile(filepath=SRC)
raw = {}
for k, n in PANELS.items():
    o = bpy.data.objects[n]; M = np.array(o.matrix_world)
    V = np.array([v.co[:] for v in o.data.vertices]) @ M[:3, :3].T + M[:3, 3]
    F = np.array([p.vertices[:] for p in o.data.polygons])
    raw[k] = (V, F)
allV = np.vstack([v for v, f in raw.values()])
L_model = allV[:, 1].max() - allV[:, 1].min()
L_real = 4360.0                               # Lamborghini Miura P400 overall length, mm
s = L_real / L_model
print(f'model body length {L_model*1000:.1f} mm-units -> scale x{s:.4f}  (= x1000 * {s/1000:.5f})')
info = {'scale': s, 'L_model_m': L_model}
for k, (V, F) in raw.items():
    m = trimesh.Trimesh(V * s, F, process=False); m.merge_vertices(digits_vertex=2); m.remove_unreferenced_vertices()
    m.export(f'raw_{k}.obj')
    ext = m.bounds[1] - m.bounds[0]
    sym = None
    if k not in ('door_L', 'door_R'):
        Vm = m.vertices.copy(); Vm[:, 0] *= -1
        d = trimesh.proximity.closest_point(m, Vm[::max(1, len(Vm)//800)])[1]; sym = float(np.percentile(d, 99))
    info[k] = dict(verts=len(m.vertices), tris=len(m.faces), size_mm=ext.round(1).tolist(), comps=len(m.split(only_watertight=False)), mirror_p99_mm=sym)
    print(k.ljust(12), info[k])
A = np.vstack([trimesh.load(f'raw_{k}.obj').vertices for k in PANELS])
print('scaled body: length %.0f  width %.0f  height (lowest to highest panel point) %.0f mm' % tuple(A.max(0)[[1, 0, 2]] - A.min(0)[[1, 0, 2]]))
json.dump(info, open('extract.json', 'w'), indent=1)
