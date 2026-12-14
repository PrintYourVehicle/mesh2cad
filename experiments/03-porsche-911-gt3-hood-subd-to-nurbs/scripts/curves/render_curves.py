# Render a mesh with extracted curves overlaid (tubes coloured by kind). args: mesh.obj curves.json out.png "views"
import bpy, sys, json, mathutils, numpy as np, os
mesh, cj, out, views = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(';')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('W', 900)), int(os.environ.get('H', 600))
bpy.ops.wm.obj_import(filepath=mesh, forward_axis='Y', up_axis='Z'); o = bpy.context.selected_objects[0]
o.rotation_euler = (0, 0, 0)
for p in o.data.polygons: p.use_smooth = True
m = bpy.data.materials.new('s'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.72, .70, .64, 1)
m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .5; o.data.materials.append(m)
col = {'boundary': (0.05, 0.2, 0.35, 1), 'sharp': (0.85, 0.1, 0.05, 1), 'crease': (0.95, 0.5, 0.05, 1), 'soft': (0.05, 0.45, 0.95, 1)}
mats = {}
for k, c in col.items():
    mm = bpy.data.materials.new(k); mm.use_nodes = True; mm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = c; mats[k] = mm
for cv in json.load(open(cj)):
    cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = float(os.environ.get('TUBE', '1.6'))
    sp = cu.splines.new('POLY'); P = cv['pts']; sp.points.add(len(P) - 1)
    for i, p in enumerate(P): sp.points[i].co = (*p, 1)
    sp.use_cyclic_u = cv['closed']; cu.materials.append(mats[cv['kind']])
    ob = bpy.data.objects.new('c', cu); sc.collection.objects.link(ob)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.9, .91, .93, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3; sc.collection.objects.link(sun); sun.rotation_euler = (0.4, 0.3, 0.6)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 1e6
from PIL import Image
ims = []
for i, v in enumerate(views):
    x, y, z, tx, ty, tz, lens, ux, uy, uz = map(float, v.split(','))
    e = mathutils.Vector((x, y, z)); t = mathutils.Vector((tx, ty, tz)); cam.location = e; cam.data.lens = lens
    f = (t - e).normalized(); up = mathutils.Vector((ux, uy, uz)); r = f.cross(up).normalized(); u = r.cross(f)
    M = mathutils.Matrix((r, u, -f)).transposed(); cam.rotation_euler = M.to_euler()
    sc.render.filepath = f'/tmp/_rc{i}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(f'/tmp/_rc{i}.png').convert('RGB'))
W, H = ims[0].size; o_ = Image.new('RGB', (W * min(2, len(ims)), H * ((len(ims) + 1) // 2)), 'white')
for i, im in enumerate(ims): o_.paste(im, ((i % 2) * W, (i // 2) * H))
o_.save(out)
