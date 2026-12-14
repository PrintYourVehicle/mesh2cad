# Export every mesh of the car (scaled to mm) as one occluder mesh, plus a ground plane.
import bpy, numpy as np, trimesh, json
s = json.load(open('extract.json'))['scale']
bpy.ops.wm.open_mainfile(filepath='/mnt/user-data/uploads/9e22fd69-Lamborghini_Miura_P400_body_model.blend')
Vs, Fs, off = [], [], 0
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    M = np.array(o.matrix_world); V = np.array([v.co[:] for v in o.data.vertices]) @ M[:3, :3].T + M[:3, 3]
    F = [p.vertices[:] for p in o.data.polygons]
    tri = []
    for f in F:
        for k in range(1, len(f) - 1): tri.append((f[0], f[k], f[k + 1]))
    Vs.append(V * s); Fs.append(np.array(tri) + off); off += len(V)
V = np.vstack(Vs); F = np.vstack(Fs)
z0 = V[:, 2].min() - 120; g = np.array([[-6000, -6000, z0], [6000, -6000, z0], [6000, 6000, z0], [-6000, 6000, z0]])
V = np.vstack([V, g]); F = np.vstack([F, [[off, off + 1, off + 2], [off, off + 2, off + 3]]])
trimesh.Trimesh(V, F, process=False).export('occluders.ply'); print(len(F), 'occluder triangles')
