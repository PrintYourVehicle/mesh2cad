# .blend -> pickle of world-space triangle meshes (raw units), welded per object
import bpy,sys,pickle,numpy as np
f,out=sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=f,load_ui=False,use_scripts=False)
D={}
for o in bpy.data.objects:
    if o.type!='MESH' or not len(o.data.vertices): continue
    me=o.data; me.calc_loop_triangles()
    v=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    t=np.empty(len(me.loop_triangles)*3,dtype=np.int32);me.loop_triangles.foreach_get('vertices',t)
    M=np.array(o.matrix_world); D[o.name]=(v@M[:3,:3].T+M[:3,3],t.reshape(-1,3))
pickle.dump(D,open(out,'wb')); print(len(D))
