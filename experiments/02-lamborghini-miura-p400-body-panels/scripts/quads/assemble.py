# Build the two deliverable .blend files from the per-part quad meshes.
#   1) clean quad panels (mm, real size), each panel its own object + colour, sharp edges marked, smooth shading
#   2) the same panels as closed 3 mm shells (all quads), grown inward so the outer surface stays true
import bpy, bmesh, numpy as np, json, sys, os
OUT = sys.argv[1]; MODE = sys.argv[2]           # MODE: quads | shell
PARTS = [('front_clam', 'Front clam (bonnet + front wings)', (0.85, 0.12, 0.10)),
         ('cabin', 'Cabin (roof, pillars, window frames)', (0.95, 0.78, 0.08)),
         ('rear_clam', 'Rear clam (engine cover + rear wings)', (0.12, 0.32, 0.90)),
         ('tail_panel', 'Tail panel', (0.55, 0.18, 0.80)),
         ('door_L', 'Door left', (0.10, 0.68, 0.22)),
         ('door_R', 'Door right', (0.95, 0.48, 0.05)),
         ('sill_L', 'Sill cover left', (0.05, 0.72, 0.85)),
         ('sill_R', 'Sill cover right', (0.90, 0.20, 0.58))]
def load_part(key):
    src = {'door_R': 'door_L', 'sill_L': 'sill_covers', 'sill_R': 'sill_covers'}.get(key, key)
    if MODE == 'skin':
        import trimesh
        m = trimesh.load(f'skin_{src}.obj', process=False)
        if src in ('door_L', 'sill_covers'):
            m = trimesh.Trimesh(m.vertices, m.faces[(m.vertices[m.faces][:, :, 0] > 0).all(1)], process=False)
        P = m.vertices.copy(); Q = m.faces.copy()
    else:
        f = f'shell_{src}.npz' if MODE == 'shell' else f'cage_{src}.npz'
        d = np.load(f); P = d['P0'].copy(); Q = d['Q'].copy()
    if key in ('door_R', 'sill_R'): P[:, 0] *= -1; Q = Q[:, ::-1]
    return P, Q
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
col = bpy.data.collections.new('Miura P400 body panels' + (' (3 mm)' if MODE == 'shell' else '')); sc.collection.children.link(col)
report = {}
for key, label, rgb in PARTS:
    P, Q = load_part(key)
    me = bpy.data.meshes.new(key); me.from_pydata(P.tolist(), [], Q.tolist()); me.validate(); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    for e in bm.edges:                                  # sharp where the panel really folds (keeps smooth shading honest)
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > np.radians(35): e.smooth = False
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    mat = bpy.data.materials.new(label); mat.diffuse_color = (*rgb, 1); mat.use_nodes = True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*rgb, 1); mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.35
    me.materials.append(mat)
    ob = bpy.data.objects.new(label, me); col.objects.link(ob)
    report[label] = dict(vertices=len(P), quads=len(Q))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(report, open(OUT.replace('.blend', '.json'), 'w'), indent=1); print(json.dumps(report))
