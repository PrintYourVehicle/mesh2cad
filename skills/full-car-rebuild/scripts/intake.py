#!/usr/bin/env python3
"""Read a vehicle model, list what is in it, and write it out as clean meshes in real millimetres.

usage: intake.py car.blend|.fbx|.glb|.gltf|.obj  OUT_DIR  --length 4360  [--front -y|+y|-x|+x]  [--body REGEX]  [--drop REGEX]  [--list-only]
                 [--like other/index.json]

--length   the real car's overall length in mm, from a published source. The scale is this length / the body's length in the file.
--front    where the car's nose points in the file (after Blender's import, z up). Default -y. The output always has the nose at -y, z up, +x = the car's left.
--body     only objects matching this count for the length (leave out race wings, plates, stands). Look at --list-only first.
--like     a second file of the same car (interior, a detail pack): use the scale, position and front of an earlier run, so both line up.
--drop     objects to leave out: decals, stitching, labels. Everything dropped is listed in index.json: read that list, real parts can match too.

Writes OUT_DIR/meshes/<object>.obj (one per object and material, welded to 0.01 mm) and OUT_DIR/index.json (scale, size, box and triangle count of every part).
x is centred on the body's middle and the lowest point of the whole model is z = 0. Needs bpy, numpy, trimesh."""
import argparse, json, os, re, bpy, numpy as np, trimesh

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--length', type=float); ap.add_argument('--front', default='-y', choices=['-y', '+y', '-x', '+x']); ap.add_argument('--body', default='.'); ap.add_argument('--drop'); ap.add_argument('--list-only', action='store_true'); ap.add_argument('--like')
a = ap.parse_args(); L = json.load(open(a.like)) if a.like else None; a.front = L['front'] if L else a.front
if not L and not a.length and not a.list_only: ap.error('give --length (or --like, or --list-only)')
src = os.path.abspath(a.src); ext = src.lower().rsplit('.', 1)[-1]
if ext == 'blend': bpy.ops.wm.open_mainfile(filepath=src, use_scripts=False)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    dict(fbx=bpy.ops.import_scene.fbx if ext == 'fbx' else None, glb=bpy.ops.import_scene.gltf, gltf=bpy.ops.import_scene.gltf, obj=bpy.ops.wm.obj_import)[ext](filepath=src)
R = {'-y': np.eye(3), '+y': np.diag([-1., -1, 1]), '-x': np.array([[0., -1, 0], [1, 0, 0], [0, 0, 1]]), '+x': np.array([[0., 1, 0], [-1, 0, 0], [0, 0, 1]])}[a.front]
D, dropped = {}, []
for o in bpy.data.objects:
    if o.type != 'MESH' or not len(o.data.polygons): continue
    if a.drop and re.search(a.drop, o.name, re.I): dropped.append(o.name); continue
    o.data.calc_loop_triangles(); V = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]) @ R.T; T = np.array([t.vertices[:] for t in o.data.loop_triangles]); M = np.array([t.material_index for t in o.data.loop_triangles])
    if o.matrix_world.determinant() < 0: T = T[:, ::-1]                       # a mirrored object: keep the faces pointing out
    for k in np.unique(M):
        mt = o.data.materials[k].name if k < len(o.data.materials) and o.data.materials[k] else ''; D[o.name + (' @ ' + mt if len(np.unique(M)) > 1 else '')] = (V, T[M == k], mt)
B = [V[np.unique(T)] for n, (V, T, _) in D.items() if re.search(a.body, n, re.I)]
if not B: raise SystemExit('--body matches no object')
B = np.vstack(B); lo, hi = B.min(0), B.max(0); size = hi - lo; k = a.length / size[1] if a.length else 1.; low = min(V[np.unique(T)][:, 2].min() for V, T, _ in D.values()); off = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, low])
if L: k, off = L['scale'], np.array(L['offset_file_units'])
print(f'{len(D)} parts, {len(dropped)} dropped; body in file units {size.round(4).tolist()}  scale x{k:.4f}  ->  {(size * k).round(1).tolist()} mm (width, length, height)')
if size[0] > size[1] and not L: print('WARNING: wider than long: check --front')
idx = {}; used = set(); os.makedirs(a.out + '/meshes', exist_ok=True)
for n, (V, T, mt) in sorted(D.items()):
    m = trimesh.Trimesh((V - off) * k, T, process=False); m.merge_vertices(digits_vertex=2, merge_tex=True, merge_norm=True); m.update_faces(m.nondegenerate_faces()); m.update_faces(m.unique_faces()); m.remove_unreferenced_vertices()
    if not len(m.faces): continue
    f = re.sub(r'[^A-Za-z0-9_]+', '.', n).strip('.')[:120]; g, i = f, 2
    while g.lower() in used: g = f'{f}_{i}'; i += 1
    used.add(g.lower()); idx[g] = dict(source=n, material=mt, triangles=len(m.faces), lo=m.bounds[0].round(1).tolist(), hi=m.bounds[1].round(1).tolist())
    if not a.list_only: m.export(f'{a.out}/meshes/{g}.obj', include_normals=False)
    print(f'{len(m.faces):8d}  {idx[g]["lo"]} .. {idx[g]["hi"]}  {n}')
json.dump(dict(source=os.path.basename(src), scale=k, offset_file_units=off.tolist(), front=a.front, body_size_mm=(size * k).round(2).tolist(), dropped=dropped, parts=idx), open(a.out + '/index.json', 'w'), indent=1)
