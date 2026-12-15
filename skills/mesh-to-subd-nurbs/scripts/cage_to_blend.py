#!/usr/bin/env python3
"""Write a SubD cage (cage.json) as a .blend that Blender and SolidCraft (Surface > Forms > Import Blender Forms) read:
one mesh object, Catmull-Clark Subdivision modifier with boundary smooth = All and creases on, crease_edge / crease_vert
attributes, scene units in millimetres. SolidCraft needs ALL faces to be quads.  usage: cage_to_blend.py cage.json out.blend"""
# SolidCraft "Import Blender Forms" cage: one mesh object, Catmull-Clark Subdivision modifier (boundary smooth = All,
# creases on), crease_edge = 1 on the character lines, crease_vert = 1 on the outline's real corners, mm units.
import bpy, json, sys, numpy as np
c = json.load(open(sys.argv[1])); OUT = sys.argv[2]
P, F, CR, CO = c['P'], c['F'], c['crease'], c['corners']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001; sc.unit_settings.length_unit = 'MILLIMETERS'
NAME = c.get('name', 'SubD cage'); me = bpy.data.meshes.new(NAME); me.from_pydata(P, [], F); me.validate(); me.update()
key = {tuple(sorted(e.vertices)): e.index for e in me.edges}
ce = me.attributes.new('crease_edge', 'FLOAT', 'EDGE'); vals = np.zeros(len(me.edges))
# crease value per edge: Blender/SolidCraft sharpness = value^2 * 10, so value = sqrt(sharpness / 10); fully sharp = 1
CS = c.get('crease_s', [10.0] * len(CR))
for (a, b), s_ in zip(CR, CS): vals[key[tuple(sorted((a, b)))]] = min(1.0, (min(s_, 10.0) / 10.0) ** 0.5)
ce.data.foreach_set('value', vals)
cv = me.attributes.new('crease_vert', 'FLOAT', 'POINT'); vv = np.zeros(len(me.vertices)); vv[CO] = 1.0; cv.data.foreach_set('value', vv)
me.shade_smooth()
ob = bpy.data.objects.new(NAME, me); sc.collection.objects.link(ob)
md = ob.modifiers.new('Subdivision', 'SUBSURF'); md.subdivision_type = 'CATMULL_CLARK'; md.levels = 2; md.render_levels = 3
md.boundary_smooth = 'ALL'; md.use_creases = True; md.use_limit_surface = True; md.quality = 6
# show the cage wire over the surface, like the Forms editor
ob.show_wire = True
for a in bpy.context.screen.areas if bpy.context.screen else []: pass
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
print('saved', OUT, len(me.vertices), 'points', len(me.polygons), 'faces', {k: sum(len(p.vertices) == k for p in me.polygons) for k in (3, 4)}, 'creased edges', int((vals > 0).sum()), 'semi-sharp', int(((vals > 0) & (vals < 1)).sum()), 'corners', len(CO))
