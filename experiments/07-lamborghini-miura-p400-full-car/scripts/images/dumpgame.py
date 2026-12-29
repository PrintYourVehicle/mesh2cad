"""Game interior meshes (decals dropped as in the rebuild), scaled to mm."""
import bpy,re,sys,os,pickle,numpy as np
D=re.compile(r'stitch_|symbols|_TEXT\b|int_symbols|label_a|emblem',re.I);K=re.compile(r'screw|CenterStackStructure_label.*gauge_001|blkplastic_ridges')
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1],use_scripts=False);r={}
for o in bpy.data.objects:
    if o.type!='MESH' or (D.search(o.name) and not K.search(o.name)): continue
    o.data.calc_loop_triangles();r[o.name]=(np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])*1001.3778027865945,np.array([t.vertices[:] for t in o.data.loop_triangles]))
pickle.dump(r,open(os.path.expanduser('~/w/gint.pkl'),'wb'));print(len(r),sum(len(v[1]) for v in r.values()))
for k,(v,f) in r.items(): print(k,len(f),v.min(0).round().astype(int).tolist(),v.max(0).round().astype(int).tolist())
