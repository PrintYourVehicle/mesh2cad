import bpy, json, sys, numpy as np, mathutils, cv2
def scene_reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'
    sc.display.shading.color_type = 'MATERIAL'; sc.render.resolution_x, sc.render.resolution_y = 1000, 700
    sc.world = bpy.data.worlds.new('w'); return sc
def add_obj(path, rgb, smooth):
    bpy.ops.wm.obj_import(filepath=path, forward_axis='Y', up_axis='Z'); o = bpy.context.selected_objects[0]; o.rotation_euler = (0, 0, 0)
    for p in o.data.polygons: p.use_smooth = smooth
    mt = bpy.data.materials.new('m'); mt.diffuse_color = (*rgb, 1); o.data.materials.append(mt)
def add_lines(path, rgb, r, pts=False):
    L = json.load(open(path)); cu = bpy.data.curves.new('l', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r
    for seg in L:
        sp = cu.splines.new('POLY'); sp.points.add(len(seg) - 1)
        for i, p in enumerate(seg): sp.points[i].co = (*p, 1)
    o = bpy.data.objects.new('l', cu); bpy.context.scene.collection.objects.link(o)
    mt = bpy.data.materials.new('lm'); mt.diffuse_color = (*rgb, 1); cu.materials.append(mt)
def shoot(sc, eye, tg, lens, out):
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    eye = mathutils.Vector(eye); tg = mathutils.Vector(tg); co.location = eye; co.rotation_euler = (tg - eye).to_track_quat('-Z', 'Y').to_euler()
    cam.lens = lens; cam.clip_start = 1; cam.clip_end = 20000; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
views = [((-1700, 1900, 3300), (0, 560, 1450), 34), ((-750, 1000, 2500), (-250, 500, 1980), 42)]
rows = []
for k, (eye, tg, lens) in enumerate(views):
    sc = scene_reset(); add_obj('/tmp/cage.obj', (0.62, 0.63, 0.65), False); add_lines('/tmp/cage_lines.json', (0.05, 0.05, 0.05), 1.6 if k == 0 else 0.9)
    add_lines('/tmp/cage_creases.json', (0.85, 0.15, 0.6), 2.6 if k == 0 else 1.5); shoot(sc, eye, tg, lens, f'/tmp/pa{k}.png')
    sc = scene_reset(); add_obj('/tmp/limit.obj', (0.74, 0.72, 0.68), True); add_lines('/tmp/patch_lines.json', (0.05, 0.05, 0.05), 1.0 if k == 0 else 0.6)
    shoot(sc, eye, tg, lens, f'/tmp/pb{k}.png')
    a, b = cv2.imread(f'/tmp/pa{k}.png'), cv2.imread(f'/tmp/pb{k}.png')
    for im, t in ((a, 'SubD cage: ' + __import__('os').environ.get('NQ', '126') + ' quads (magenta = creased lines)'), (b, 'NURBS: ' + __import__('os').environ.get('NQ', '126') + ' B-spline patches')): cv2.putText(im, t, (20, 40), 0, 1.0, (240, 240, 240), 2)
    rows.append(np.hstack([a, b]))
cv2.imwrite(sys.argv[1], np.vstack(rows))
