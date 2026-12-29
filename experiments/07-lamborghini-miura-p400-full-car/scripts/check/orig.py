import bpy,numpy as np,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1])
V=[];T=[];O=[];n=0;N=[]
for o in bpy.data.objects:
    if o.type!='MESH':continue
    m=o.data;m.calc_loop_triangles();v=np.array([o.matrix_world@x.co for x in m.vertices]);t=np.array([x.vertices for x in m.loop_triangles])
    if not len(t):continue
    mi=np.array([x.material_index for x in m.loop_triangles]);mats=[s.name if s else '' for s in m.materials] or ['']
    N.append((o.name,mats,v.min(0).round(3).tolist(),v.max(0).round(3).tolist(),len(t)));V.append(v);T.append(t+n);O+=[f'{o.name}|{mats[min(i,len(mats)-1)]}' for i in mi];n+=len(v)
np.savez('out/orig.npz',V=np.vstack(V),T=np.vstack(T),O=np.array(O))
for x in N[:40]:print(x)
