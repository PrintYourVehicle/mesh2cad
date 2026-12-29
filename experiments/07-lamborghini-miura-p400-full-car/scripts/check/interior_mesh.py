"""interior cages (.blend) -> evaluated meshes, one npz: X, Tri, part index, names, colours"""
import bpy,numpy as np,sys
bpy.ops.wm.open_mainfile(filepath='interior/Miura_interior_cages.blend');dg=bpy.context.evaluated_depsgraph_get();X=[];T=[];K=[];N=[];C=[];G=[];o=0
for ob in bpy.data.objects:
    if ob.type!='MESH': continue
    for m in ob.modifiers:
        if m.type=='SUBSURF': m.levels=2
dg.update()
for ob in bpy.data.objects:
    if ob.type!='MESH': continue
    e=ob.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();v=np.zeros(len(m.vertices)*3);m.vertices.foreach_get('co',v);v=v.reshape(-1,3);M=np.array(ob.matrix_world);v=v@M[:3,:3].T+M[:3,3];t=np.zeros(len(m.loop_triangles)*3,int);m.loop_triangles.foreach_get('vertices',t)
    X.append(v);T.append(t.reshape(-1,3)+o);o+=len(v);K.append(np.full(len(t)//3,len(N)));N.append(ob.name);G.append(ob.users_collection[0].name if ob.users_collection else '');mt=ob.active_material;c=[.5,.5,.5]
    if mt:
        c=list(mt.diffuse_color)[:3]
        if mt.node_tree:
            for n in mt.node_tree.nodes:
                if n.type=='BSDF_PRINCIPLED': c=list(n.inputs['Base Color'].default_value)[:3]
    C.append(c);e.to_mesh_clear()
X=np.vstack(X);s=1000. if np.ptp(X[:,1])<50 else 1.;np.savez('out/interior.npz',X=X*s,Tri=np.vstack(T),K=np.concatenate(K),names=np.array(N),groups=np.array(G),col=np.array(C));print(len(N),len(X),(X*s).min(0),(X*s).max(0),'scale',s)
