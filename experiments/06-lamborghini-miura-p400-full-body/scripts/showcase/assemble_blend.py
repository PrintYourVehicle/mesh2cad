#!/usr/bin/env python3
"""All panels' fitted SubD cages in ONE .blend: one mesh object per panel, each set up exactly like cage_to_blend.py
(Catmull-Clark modifier, boundary smooth = All, creases on, crease_edge / crease_vert attributes, mm units), so Blender
shows the assembled car and SolidCraft can import every Form.  usage: assemble_blend.py out.blend name1 name2 ..."""
import sys, json, numpy as np, bpy
OUT = sys.argv[1]; names = sys.argv[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
for n in names:
    c = json.load(open(f'/home/claude/v9/out/{n}_fit.json')); P, F, CR, CO = c['P'], c['F'], c['crease'], c['corners']
    me = bpy.data.meshes.new(n); me.from_pydata(P, [], F); me.validate(); me.update()
    key = {tuple(sorted(e.vertices)): e.index for e in me.edges}
    ce = me.attributes.new('crease_edge', 'FLOAT', 'EDGE'); vals = np.zeros(len(me.edges))
    for (a, b), s_ in zip(CR, c.get('crease_s', [10.0] * len(CR))): vals[key[tuple(sorted((a, b)))]] = min(1.0, (min(s_, 10.0) / 10.0) ** 0.5)
    ce.data.foreach_set('value', vals)
    cv = me.attributes.new('crease_vert', 'FLOAT', 'POINT'); vv = np.zeros(len(me.vertices)); vv[CO] = 1.0; cv.data.foreach_set('value', vv)
    me.shade_smooth(); ob = bpy.data.objects.new(n, me); sc.collection.objects.link(ob)
    md = ob.modifiers.new('Subdivision', 'SUBSURF'); md.subdivision_type = 'CATMULL_CLARK'; md.levels = 2; md.render_levels = 3
    md.boundary_smooth = 'ALL'; md.use_creases = True; md.use_limit_surface = True; md.quality = 6; ob.show_wire = True
    print(n, len(P), 'points', len(F), 'quads')
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False); print('saved', OUT)
