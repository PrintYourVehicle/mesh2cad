# Untessellation: undo the CAD->STL triangulation by deleting each quad's "bisect" diagonal.
# Blender's tris->quads joins neighbouring triangles whose union is a good planar quad.
import bpy, bmesh, sys, numpy as np, json
FT, ST = float(sys.argv[1]), float(sys.argv[2])
import trimesh
m = trimesh.load('hood_skin.obj', process=False)
me = bpy.data.meshes.new('h'); me.from_pydata(m.vertices.tolist(), [], m.faces.tolist()); me.update()
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.join_triangles(bm, faces=bm.faces[:], angle_face_threshold=np.radians(FT), angle_shape_threshold=np.radians(ST),
                         cmp_seam=False, cmp_sharp=False, cmp_uvs=False, cmp_vcols=False, cmp_materials=False)
bm.verts.ensure_lookup_table()
F = [[v.index for v in f.verts] for f in bm.faces]
P = [list(v.co) for v in bm.verts]
n = {k: sum(len(f) == k for f in F) for k in (3, 4)}
print('faces', len(F), n)
json.dump(dict(P=P, F=F), open(f'quads_{int(FT)}_{int(ST)}.json', 'w'))
