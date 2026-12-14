# Render a deliverable .blend exactly as saved (plus optional wire overlay) from car-level views.
import bpy, sys, os, mathutils, numpy as np
src, out = sys.argv[1], sys.argv[2]; views = sys.argv[3].split(';') if len(sys.argv) > 3 else None
bpy.ops.wm.open_mainfile(filepath=src); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('SPP', '16')); sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get('W', '1100')), int(os.environ.get('H', '700'))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.82, .84, .87, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.0; sc.collection.objects.link(sun); sun.rotation_euler = (0.6, 0.15, 0.9)
if os.environ.get('WIRE'):
    k = bpy.data.materials.new('k'); k.use_nodes = True; k.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.03, .03, .06, 1)
    for o in list(sc.objects):
        if o.type != 'MESH': continue
        o2 = o.copy(); o2.data = o.data.copy(); sc.collection.objects.link(o2); o2.modifiers.clear()
        wm = o2.modifiers.new('w', 'WIREFRAME'); wm.thickness = float(os.environ['WIRE']); wm.use_replace = True; wm.use_even_offset = False
        o2.data.materials.clear(); o2.data.materials.append(k)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 1e6
default = ['-3400,-4600,2300,0,-150,450,40', '3600,4300,2500,0,200,400,40', '-6500,0,600,0,0,450,40', '0,1,9500,0,0,0,40']
for i, v in enumerate(views or default):
    x, y, z, tx, ty, tz, lens = map(float, v.split(','))
    e = mathutils.Vector((x, y, z)); t = mathutils.Vector((tx, ty, tz))
    cam.location = e; cam.rotation_euler = (t - e).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    sc.render.filepath = f'/tmp/_car{i}.png'; bpy.ops.render.render(write_still=True)
from PIL import Image
n = len(views or default); W, H = sc.render.resolution_x, sc.render.resolution_y; cols = 2 if n > 1 else 1; rows = (n + 1) // 2
o = Image.new('RGB', (W * cols, H * rows), 'white')
for i in range(n): o.paste(Image.open(f'/tmp/_car{i}.png').convert('RGB'), ((i % cols) * W, (i // cols) * H))
o.save(out)
