"""out/final.pkl -> one .blend in mm: a collection per group, one shaded mesh per part with its material. Optional groups are hidden."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *; import rnd, bpy
rnd.reset(); s=bpy.context.scene; s.unit_settings.scale_length=.001; s.unit_settings.length_unit='MILLIMETERS'
D=pickle.load(open(f'{OUT}/final.pkl','rb')); ms={k:rnd.mat(k,*v) for k,v in MATS.items()}; n=0
for g,R in D.items():
    c=bpy.data.collections.new(g); s.collection.children.link(c)
    for k,(V,T,m) in R.items():
        o=rnd.add(k,V,T,ms[m],True); o.data.set_sharp_from_angle(angle=.5); s.collection.objects.unlink(o); c.objects.link(o); n+=1
    if g in('race_kit','roof_vent_cutters'): c.hide_viewport=c.hide_render=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=True); print(n,'parts')
