"""Clean the interior out of the source .blend: drop decals, scale to experiment 06, one OBJ per game object+material.
usage: extract_src.py interior.blend outdir"""
import bpy,sys,re,json,numpy as np,trimesh
SCALE=1001.3778027865945     # experiment 02 qa/extract.json (4360 mm / model length)
DROP=re.compile(r'stitch_|symbols|_TEXT\b|int_symbols|label_a|emblem',re.I)   # printed/stitched decals
KEEP=re.compile(r'screw|CenterStackStructure_label.*gauge_001|blkplastic_ridges')
src,out=sys.argv[-2:]
bpy.ops.wm.open_mainfile(filepath=src,use_scripts=False)
idx={};dropped=[]
for o in bpy.data.objects:
    if o.type!='MESH':continue
    if DROP.search(o.name) and not KEEP.search(o.name): dropped.append(o.name);continue
    V=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])*SCALE
    o.data.calc_loop_triangles(); F=np.array([t.vertices[:] for t in o.data.loop_triangles])
    m=trimesh.Trimesh(V,F,process=False); m.merge_vertices(digits_vertex=2,merge_tex=True,merge_norm=True)
    m.update_faces(m.nondegenerate_faces());m.update_faces(m.unique_faces());m.remove_unreferenced_vertices()
    k=re.sub(r'_LODS0?|\|AndOthers','',o.name);k=re.sub(r'\|.*','',k);k=re.sub(r'[^A-Za-z0-9_]+','.',k).strip('.')
    m.export(f'{out}/{k}.obj',include_normals=False); idx[k]=dict(source=o.name,tris=len(m.faces),pieces=len(m.split(only_watertight=False)),lo=m.bounds[0].round(1).tolist(),hi=m.bounds[1].round(1).tolist())
json.dump(dict(scale=SCALE,parts=idx,dropped_decals=dropped),open(f'{out}/index.json','w'),indent=1)
print(len(idx),'kept',len(dropped),'dropped');[print(k,v['tris'],v['pieces'],v['lo'],v['hi']) for k,v in sorted(idx.items())];print('DROPPED',dropped)
