# usage: python3 render_parts.py file.blend out_prefix "<name substrings to colour, comma-separated or ALLPAINT>" [hide_others]
import bpy, sys, math, mathutils, colorsys
src, pre, sel = sys.argv[1], sys.argv[2], sys.argv[3]; hide = len(sys.argv) > 4 and sys.argv[4] == '1'
bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.render.resolution_x, sc.render.resolution_y = 1000, 640
for o in list(sc.objects):
    if o.type not in ('MESH',): o.hide_render = True
names = [o.name for o in sc.objects if o.type == 'MESH']
targets = [n for n in names if ('carpaint' in n)] if sel == 'ALLPAINT' else [n for n in names if any(s in n for s in sel.split(','))]
grey = bpy.data.materials.new('grey'); grey.use_nodes = True; grey.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.25, .25, .27, 1)
for o in sc.objects:
    if o.type != 'MESH': continue
    if o.name in targets:
        k = targets.index(o.name); r, g, b = colorsys.hsv_to_rgb((k * 0.618) % 1, .75, .95)
        m = bpy.data.materials.new('c%d' % k); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (r, g, b, 1)
        o.data.materials.clear(); o.data.materials.append(m)
        print(f'colour {k}: ({r:.2f},{g:.2f},{b:.2f}) {o.name}')
    else:
        if hide: o.hide_render = True
        else: o.data.materials.clear(); o.data.materials.append(grey)
    for p in o.data.polygons: p.use_smooth = True
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
w.node_tree.nodes['Background'].inputs[0].default_value = (.8, .82, .85, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3; sc.collection.objects.link(sun); sun.rotation_euler = (0.6, 0.2, 0.8)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 35; cam.data.clip_end = 1e6
S = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
for name, eye in [('fl', (-3.2, -4.2, 2.0)), ('rr', (3.2, 4.2, 2.2)), ('side', (-6.0, 0.0, 0.9)), ('top', (0.0, 0.01, 7.5))]:
    e = mathutils.Vector(eye) * S; t = mathutils.Vector((0, 0, 0.45)) * S
    cam.location = e; cam.rotation_euler = (t - e).to_track_quat('-Z', 'Y' if name != 'top' else 'Y').to_euler()
    sc.render.filepath = f'{pre}_{name}.png'; bpy.ops.render.render(write_still=True)
