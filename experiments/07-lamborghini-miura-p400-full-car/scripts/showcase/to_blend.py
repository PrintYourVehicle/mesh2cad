"""One .blend: the master skin cage, the plain-grid sheet cages, the trim curves drawn on the skin, and each finished panel as a mesh with exact normals."""
import bpy,json,sys,numpy as np,secnurbs as Q,glob,os
OUT=sys.argv[1];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;u=sc.unit_settings;u.system='METRIC';u.scale_length=.001;u.length_unit='MILLIMETERS'
def coll(n): c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
CG,TC,PN=coll('SubD cages'),coll('Trim curves on the skin'),coll('Finished panels (mesh of the NURBS)')
def cage(n,c,mirror=False):
    P=np.array(c['P'],float);F=c['F']
    if mirror: P=P*[-1,1,1];F=[q[::-1] for q in F]
    me=bpy.data.meshes.new(n);me.from_pydata(P.tolist(),[],F);me.validate();me.update();key={tuple(sorted(e.vertices)):e.index for e in me.edges};v=np.zeros(len(me.edges))
    for e in c['crease']:
        k=tuple(sorted(e))
        if k in key: v[key[k]]=1.
    me.attributes.new('crease_edge','FLOAT','EDGE').data.foreach_set('value',v);w=np.zeros(len(me.vertices));w[c['corners']]=1.;me.attributes.new('crease_vert','FLOAT','POINT').data.foreach_set('value',w);me.shade_smooth()
    ob=bpy.data.objects.new(n,me);CG.objects.link(ob);md=ob.modifiers.new('Subdivision','SUBSURF');md.subdivision_type='CATMULL_CLARK';md.levels=2;md.render_levels=3;md.boundary_smooth='ALL';md.use_creases=True;md.use_limit_surface=True;md.quality=6;ob.show_wire=True;print(n,len(P),'points',len(F),'quads')
s=json.load(open('out/skin8.json'));cage('master skin (whole outer body)',s)
for n in ('cabin_main','door_frame','sill_left','rear_frame','rear_face','tail_panel'):
    c=Q.load(n);cage(n.replace('door_frame','door_frame_left'),c)
    if n in('door_frame','sill_left'): cage(n.replace('_left','')+'_right',c,True)
for f in sorted(glob.glob('curves/*.json')):
    n=os.path.basename(f)[:-5]
    if n in('splits','hl_inner_own') or n.endswith(('_raw','_first')): continue
    d=json.load(open(f));P=np.array(d['pts'])
    for sfx,m in (('',1),('_mirror',-1)):
        cu=bpy.data.curves.new(n+sfx,'CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');sp.points.add(len(P)-1);sp.points.foreach_set('co',np.c_[P*[m,1,1],np.ones(len(P))].ravel());sp.use_cyclic_u=bool(d['closed']);TC.objects.link(bpy.data.objects.new(n+sfx,cu))
for n in ('front_clam','cabin','rear_clam','tail_panel','door_left','door_right','sill_left','sill_right'):
    d=np.load(f'out/panels/{n}.npz');me=bpy.data.meshes.new(n);me.from_pydata(d['X'].tolist(),[],d['Tri'].tolist());me.update();me.shade_smooth();me.normals_split_custom_set(d['N'].reshape(-1,3).tolist()) if len(me.loops)==len(d['Tri'])*3 else None;ob=bpy.data.objects.new(n+'_panel',me);PN.objects.link(ob)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT),compress=True);print('saved')
