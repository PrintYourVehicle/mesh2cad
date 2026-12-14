# QA of a saved .blend exactly as saved: face sizes, non-manifold edges, crossing (self-intersecting) faces
import bpy, bmesh, sys, numpy as np
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    ng = sum(len(f.verts) != 4 for f in bm.faces)
    nm = sum(not e.is_manifold and not e.is_boundary for e in bm.edges)
    t = BVHTree.FromBMesh(bm); pairs = t.overlap(t)
    bad = set()
    for a, b in pairs:
        if a == b: continue
        if set(v.index for v in bm.faces[a].verts) & set(v.index for v in bm.faces[b].verts): continue
        bad.add(a); bad.add(b)
    print(f'{o.name:42s} faces {len(bm.faces):6d}  non-quads {ng}  non-manifold {nm}  crossing faces {len(bad)} ({100*len(bad)/len(bm.faces):.2f}%)  smooth {all(p.use_smooth for p in o.data.polygons)}')
