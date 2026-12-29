"""Full game .blend -> cache/src.pkl {'object material': (V in mm, F)}.   python3 dump_source.py <Lamborghini_Miura_P400_full_model.blend>"""
import bpy, sys, os, pickle, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1], use_scripts=False); D = {}
for o in bpy.data.objects:
    if o.type == 'MESH': D[o.name.replace('_LODS0','').replace('|AndOthers','')] = (np.array([o.matrix_world@v.co for v in o.data.vertices])*1001.378, [tuple(p.vertices) for p in o.data.polygons])
c = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cache'); os.makedirs(c, exist_ok=True); pickle.dump(D, open(c+'/src.pkl', 'wb')); print(len(D), 'objects')
