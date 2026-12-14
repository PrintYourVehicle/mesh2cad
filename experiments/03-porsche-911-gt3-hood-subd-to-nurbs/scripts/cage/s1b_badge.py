# Remove the emblem pocket (an undercut recess for the badge, not body shape): delete its walls and floor and
# close the opening with a quad grid fill (Blender's Grid Fill) that follows the surrounding surface.
import bpy, bmesh, json, numpy as np
d = json.load(open('quads_match.json')); P = np.array(d['P']); F = d['F']
me = bpy.data.meshes.new('c'); me.from_pydata(P.tolist(), [], F); me.update()
ob = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bm = bmesh.from_edit_mesh(me)
from scipy.spatial import ConvexHull, Delaunay
c = json.load(open('cage_20_0.0001_5.0.json'))
rimv = sorted(set(v for e in c['crease'] for v in e if abs(P[v][0]) < 60 and P[v][2] > 1990))
H = P[rimv][:, [0, 2]]; hull = ConvexHull(H); cen = H.mean(0)
poly = H[hull.vertices]; poly = cen + (poly - cen) * float(__import__("os").environ.get("MARGIN","1.01"))          # 1 % margin: rim vertices count as inside
tri = Delaunay(poly)
inside = lambda co: tri.find_simplex([co.x, co.z]) >= 0
pocket = [f for f in bm.faces if all(inside(v.co) for v in f.verts)]
print('pocket faces', len(pocket))
bmesh.ops.delete(bm, geom=pocket, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bmesh.update_edit_mesh(me)
bpy.ops.mesh.select_all(action='DESELECT')
for e in bm.edges:
    c = (e.verts[0].co + e.verts[1].co) / 2
    if e.is_boundary and abs(c.x) < 40 and 2010 < c.z < 2100: e.select = True
bmesh.update_edit_mesh(me)
n = sum(e.select for e in bm.edges); print('hole loop edges', n)
import sys
SPAN, OFF = int(sys.argv[-2]), int(sys.argv[-1])
bpy.ops.mesh.fill_grid(span=SPAN, offset=OFF, use_interp_simple=False)
bpy.ops.object.mode_set(mode='OBJECT')
from scipy.spatial import cKDTree
Pn = np.array([list(v.co) for v in me.vertices]); M = Pn.copy(); M[:, 0] = 2 * 0.206359 - M[:, 0]
print('SYM', SPAN, OFF, round(float(cKDTree(Pn).query(M)[0].max()), 3))
F2 = [list(p.vertices) for p in me.polygons]; P2 = [list(v.co) for v in me.vertices]
print('faces', len(F2), {k: sum(len(f) == k for f in F2) for k in (3, 4, 5)})
json.dump(dict(P=P2, F=F2), open('quads_nobadge.json', 'w'))
