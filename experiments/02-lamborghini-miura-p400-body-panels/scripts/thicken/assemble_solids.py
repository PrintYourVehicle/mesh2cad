# 3 mm print solids -> one .blend (each panel / print section its own coloured object, mm units, true size)
import bpy, sys, json, os, numpy as np
OUT = sys.argv[1]
P = [('fc_frontL', 'Front clam - front left section', (0.85, 0.12, 0.10)), ('fc_frontR', 'Front clam - front right section', (0.95, 0.35, 0.30)),
     ('fc_rearL', 'Front clam - rear left section', (0.70, 0.08, 0.08)), ('fc_rearR', 'Front clam - rear right section', (0.98, 0.50, 0.45)),
     ('cab_L', 'Cabin - left half', (0.95, 0.78, 0.08)), ('cab_R', 'Cabin - right half', (0.98, 0.90, 0.45)), ('rear_clam', 'Rear clam (engine cover + rear wings)', (0.12, 0.32, 0.90)),
     ('tail_panel', 'Tail panel', (0.55, 0.18, 0.80)), ('door_L', 'Door left', (0.10, 0.68, 0.22)), ('door_R', 'Door right', (0.95, 0.48, 0.05)),
     ('sill_L', 'Sill cover left', (0.05, 0.72, 0.85)), ('sill_R', 'Sill cover right', (0.90, 0.20, 0.58))]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
col = bpy.data.collections.new('Miura P400 body panels - 3 mm print solids'); sc.collection.children.link(col)
rep = {}
for key, label, rgb in P:
    bpy.ops.wm.stl_import(filepath=os.path.abspath(f'solid_{key}.stl'))
    o = bpy.context.selected_objects[0]; o.name = o.data.name = label
    for c in o.users_collection: c.objects.unlink(o)
    col.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
    o.data.shade_flat() if hasattr(o.data, 'shade_flat') else None
    bpy.ops.object.shade_auto_smooth(angle=np.radians(35)) if hasattr(bpy.ops.object, 'shade_auto_smooth') else None
    mat = bpy.data.materials.new(label); mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True; mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*rgb, 1)
    o.data.materials.append(mat); o.select_set(False)
    rep[label] = dict(triangles=len(o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print(json.dumps(rep))
