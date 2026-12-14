# Orthographic + one perspective view of mesh files, identical cameras for every file so they compare 1:1.
# usage: python3 view.py out.png file1 [file2 ...]   env: SUB (subdivide quads), WIRE (wire thickness), ZEBRA=1, SIDE=-x to look from -x
import bpy, sys, os, mathutils, numpy as np, subprocess
out, files = sys.argv[1], sys.argv[2:]
def load_all():
    objs = []
    for f in files:
        if f.endswith('.obj'): bpy.ops.wm.obj_import(filepath=f, forward_axis='Y', up_axis='Z')
        else: bpy.ops.wm.ply_import(filepath=f, forward_axis='Y', up_axis='Z')
        objs.append(bpy.context.selected_objects[0])
    return objs
bpy.ops.wm.read_factory_settings(use_empty=True); objs = load_all()
P = np.vstack([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in objs]); lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; ext = hi - lo
sx = -1 if os.environ.get('SIDE') == '-x' else 1
views = [('side', (sx, 0, 0), 'Z', max(ext[1], ext[2] * 1.45)), ('top', (0, 0, 1), 'Y', max(ext[1], ext[0] * 1.45)),
         ('front', (0, -1, 0), 'Z', max(ext[0], ext[2] * 1.45)), ('persp', (sx * 0.9, -1.0, 0.8), 'Z', None)]
imgs = []
for fi, f in enumerate(files):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if f.endswith('.obj'): bpy.ops.wm.obj_import(filepath=f, forward_axis='Y', up_axis='Z')
    else: bpy.ops.wm.ply_import(filepath=f, forward_axis='Y', up_axis='Z')
    o = bpy.context.selected_objects[0]; sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 10; sc.render.resolution_x, sc.render.resolution_y = 620, 430
    m = bpy.data.materials.new('m'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.85, .55, .4, 1) if fi == 0 else (.45, .6, .85, 1); bs.inputs['Roughness'].default_value = .3
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.7, .72, .75, 1)
    if os.environ.get('ZEBRA'):
        nt = w.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 7; wv.bands_direction = 'Z'
        rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = .48; rp.color_ramp.elements[1].position = .52
        nt.links.new(tc.outputs['Generated'], wv.inputs['Vector']); nt.links.new(wv.outputs['Fac'], rp.inputs['Fac']); nt.links.new(rp.outputs['Color'], bg.inputs['Color'])
        lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader'); dk = nt.nodes.new('ShaderNodeBackground'); dk.inputs[0].default_value = (.1, .1, .12, 1)
        nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(dk.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['World Output'].inputs['Surface'])
        bs.inputs['Metallic'].default_value = 1; bs.inputs['Roughness'].default_value = .03; bs.inputs['Base Color'].default_value = (1, 1, 1, 1)
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth = True
    if os.environ.get('SUB') and fi > 0:
        md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = int(os.environ['SUB']); md.boundary_smooth = 'PRESERVE_CORNERS'
    if os.environ.get('WIRE') and fi > 0:
        o2 = o.copy(); o2.data = o.data.copy(); sc.collection.objects.link(o2); o2.modifiers.clear()
        if os.environ.get('SUB'):   # draw cage edges on the subdivided surface is hard; draw the cage itself slightly lifted
            pass
        wm = o2.modifiers.new('w', 'WIREFRAME'); wm.thickness = float(os.environ['WIRE']); wm.use_replace = True
        k_ = bpy.data.materials.new('k'); k_.use_nodes = True; k_.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02, .02, .08, 1)
        o2.data.materials.clear(); o2.data.materials.append(k_)
    if not os.environ.get('ZEBRA'):
        sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3.5; sc.collection.objects.link(sun); sun.rotation_euler = (0.5, 0.3, 1.0)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 1e7
    for vn, d, up, scale in views:
        d = mathutils.Vector(d).normalized(); R = float(np.linalg.norm(ext))
        cam.location = mathutils.Vector(c) + d * R * 2.2
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y' if vn == 'top' else 'Z').to_euler()
        if scale: cam.data.type = 'ORTHO'; cam.data.ortho_scale = scale * 1.12
        else: cam.data.type = 'PERSP'; cam.data.lens = 50
        fn = f'/tmp/_v{fi}_{vn}.png'; sc.render.filepath = fn; bpy.ops.render.render(write_still=True)
from PIL import Image
W, H = 620, 430
o = Image.new('RGB', (W * 4, H * len(files)))
for fi in range(len(files)):
    for j, (vn, *_ ) in enumerate(views): o.paste(Image.open(f'/tmp/_v{fi}_{vn}.png').convert('RGB'), (j * W, fi * H))
o.save(out)
