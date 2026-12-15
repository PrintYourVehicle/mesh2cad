import bpy, json, sys, numpy as np, mathutils
out = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.wm.obj_import(filepath='/tmp/limit.obj', forward_axis='Y', up_axis='Z'); o = bpy.context.selected_objects[0]
o.rotation_euler = (0, 0, 0)
for p in o.data.polygons: p.use_smooth = True
mat = bpy.data.materials.new('s'); mat.diffuse_color = (0.62, 0.64, 0.66, 1); o.data.materials.append(mat)
lines = json.load(open('/tmp/patch_lines.json'))
cu = bpy.data.curves.new('edges', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
for L in lines:
    sp = cu.splines.new('POLY'); sp.points.add(len(L) - 1)
    for i, p in enumerate(L): sp.points[i].co = (*p, 1)
eo = bpy.data.objects.new('edges', cu); sc.collection.objects.link(eo)
em = bpy.data.materials.new('e'); em.diffuse_color = (0.05, 0.05, 0.08, 1); cu.materials.append(em)
sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'MATERIAL'
sc.display.shading.show_specular_highlight = True
sc.render.resolution_x, sc.render.resolution_y = 1100, 750; sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); sc.world = w
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
import os
views = [v.split(',') for v in sys.argv[3].split(';')]
imgs = []
for k, v in enumerate(views):
    eye = mathutils.Vector(map(float, v[0:3])); tg = mathutils.Vector(map(float, v[3:6])); cam.lens = float(v[6]); up = v[7] if len(v) > 7 else 'Y'
    co.location = eye; co.rotation_euler = (tg - eye).to_track_quat('-Z', up).to_euler()
    cam.clip_start = 1; cam.clip_end = 20000
    sc.render.filepath = f'/tmp/rf_{k}.png'; bpy.ops.render.render(write_still=True); imgs.append(sc.render.filepath)
import cv2
I = [cv2.imread(p) for p in imgs]
rows = [np.hstack(I[i:i + 2]) if i + 1 < len(I) else np.hstack([I[i], np.full_like(I[i], 255)]) for i in range(0, len(I), 2)]
cv2.imwrite(out, np.vstack(rows))
