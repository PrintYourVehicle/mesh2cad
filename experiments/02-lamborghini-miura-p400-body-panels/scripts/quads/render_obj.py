# Render mesh files (OBJ/PLY/blend objects) from 4 auto-framed views. args: out.png file1 [file2 ...]  (env SUB=levels for quad cages)
import bpy, sys, os, math, mathutils, numpy as np, colorsys
out = sys.argv[1]; files = sys.argv[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.render.resolution_x, sc.render.resolution_y = 640, 440
objs = []
for k, f in enumerate(files):
    if f.endswith('.obj'): bpy.ops.wm.obj_import(filepath=f, forward_axis='Y', up_axis='Z')
    else: bpy.ops.wm.ply_import(filepath=f, forward_axis='Y', up_axis='Z')
    o = bpy.context.selected_objects[0]; objs.append(o)
    r, g, b = colorsys.hsv_to_rgb((k * 0.618 + 0.05) % 1, .6, .9)
    m = bpy.data.materials.new('m%d' % k); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (r, g, b, 1); bs.inputs['Roughness'].default_value = .35
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = os.environ.get('FLAT') is None
    if os.environ.get('SUB'):
        md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = int(os.environ['SUB'])
    if os.environ.get('WIRE'):
        o2 = o.copy(); o2.data = o.data.copy(); sc.collection.objects.link(o2); o2.modifiers.clear()
        w = o2.modifiers.new('w', 'WIREFRAME'); w.thickness = float(os.environ['WIRE']); w.use_replace = True
        k_ = bpy.data.materials.new('k'); k_.use_nodes = True; k_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02, .02, .05, 1)
        o2.data.materials.clear(); o2.data.materials.append(k_)
P = np.vstack([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in objs]); c = (P.min(0) + P.max(0)) / 2; R = np.linalg.norm(P.max(0) - P.min(0)) / 2
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .77, .8, 1)
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3; sc.collection.objects.link(sun); sun.rotation_euler = (0.7, 0.2, 0.9)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 40; cam.data.clip_end = 1e7
import os as _os
nb = np.zeros(3)
for o in objs:
    for p in o.data.polygons: nb += np.array(p.normal) * p.area
nb = nb / (np.linalg.norm(nb) + 1e-9)
if _os.environ.get('VIEWS'): views = [tuple(map(float, v.split(','))) for v in _os.environ['VIEWS'].split(';')]
else:
    up = np.array([0, 0, 1.0]); fw = np.array([0, -1.0, 0])
    views = [tuple(nb + 0.6 * up + 0.6 * fw), tuple(nb + 0.6 * up - 0.6 * fw), tuple(nb + 0.05 * up), (0, 0.001, 1.8)]
ims = []
for i, d in enumerate(views):
    d = mathutils.Vector(d).normalized(); e = mathutils.Vector(c) + d * R * float(_os.environ.get('DIST', '2.4'))
    cam.location = e; cam.rotation_euler = (mathutils.Vector(c) - e).to_track_quat('-Z', 'Y' if i == 3 else 'Z').to_euler()
    sc.render.filepath = f'/tmp/_r{i}.png'; bpy.ops.render.render(write_still=True); ims.append(f'/tmp/_r{i}.png')
from PIL import Image
o = Image.new('RGB', (1280, 880)); [o.paste(Image.open(p).convert('RGB'), ((i % 2) * 640, (i // 2) * 440)) for i, p in enumerate(ims)]; o.save(out)
