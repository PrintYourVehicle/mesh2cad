"""Whole car in one .blend: the eight outer panels, the lights/vents/windows parts and the interior; and the pictures of it (Cycles).
usage: fullcar.py exterior_details.blend interior_cages.blend out.blend [render view ...]"""
import bpy,sys,os,numpy as np,math
from mathutils import Vector
EXT,INT,OUT=sys.argv[1:4];views=sys.argv[4:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(EXT));sc=bpy.context.scene
top={c.name:c for c in sc.collection.children}
ext=bpy.data.collections.new('Lights, vents, windows, trim');sc.collection.children.link(ext)
for c in list(top.values()): sc.collection.children.unlink(c);ext.children.link(c)
with bpy.data.libraries.load(os.path.abspath(INT)) as (a,b): b.collections=list(a.collections)
inn=bpy.data.collections.new('Interior (SubD cages)');sc.collection.children.link(inn);kids={k for c in b.collections for k in c.children}
for c in b.collections:
    if c not in kids: inn.children.link(c)
for o in inn.all_objects:
    for m in o.modifiers:
        if m.type=='SUBSURF': m.levels=1;m.render_levels=2
def paint(name,rgb):
    """car paint outside, plain dark primer on the inside"""
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;p=next(x for x in n if x.type=='BSDF_PRINCIPLED');o=next(x for x in n if x.type=='OUTPUT_MATERIAL')
    p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=.32;p.inputs['Coat Weight'].default_value=1.;p.inputs['Coat Roughness'].default_value=.03
    q=n.new('ShaderNodeBsdfDiffuse');q.inputs[0].default_value=(.02,.02,.02,1);g=n.new('ShaderNodeNewGeometry');x=n.new('ShaderNodeMixShader');l.new(g.outputs['Backfacing'],x.inputs[0]);l.new(p.outputs[0],x.inputs[1]);l.new(q.outputs[0],x.inputs[2]);l.new(x.outputs[0],o.inputs[0]);return m
body=bpy.data.collections.new('Outer panels (mesh of the NURBS)');sc.collection.children.link(body);PM=paint('body paint',(.78,.10,.003))
for n in ('front_clam','cabin','rear_clam','tail_panel','door_left','door_right','sill_left','sill_right'):
    d=np.load(f'out/panels/{n}.npz');me=bpy.data.meshes.new(n);me.from_pydata(d['X'].tolist(),[],d['Tri'].tolist());me.materials.append(PM);me.shade_smooth();me.normals_split_custom_set(d['N'].reshape(-1,3).tolist());body.objects.link(bpy.data.objects.new(n,me))
if OUT!='-': bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT),compress=True);print('saved',len(list(sc.collection.all_objects)),'objects')
V=dict(front=((4600,-5200,1500),(60,-60,470),55,(1800,950)),rear=((-4300,5300,1900),(0,150,470),55,(1800,950)),side=((9000,-250,900),(0,0,470),52,(1800,760)),nose=((1500,-4300,900),(150,-1700,330),60,(1600,900)),light=((1500,-3300,1150),(600,-1830,430),75,(1500,950)),cockpit=((-420,1250,1650),(40,-120,440),30,(1600,900)),tail=((1000,4700,1100),(0,1900,420),60,(1600,900)),top=((1200,-3600,4200),(0,-100,450),42,(1600,1000)))
if views:
    sc.render.engine='CYCLES';sc.cycles.samples=int(os.environ.get('SPP',48));sc.cycles.use_denoising=True;sc.cycles.max_bounces=8;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.45;sc.render.threads_mode='AUTO'
    w=bpy.data.worlds.new('studio');w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links;bg=next(k for k in n if k.type=='BACKGROUND');t=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeSeparateXYZ');r=n.new('ShaderNodeValToRGB');l.new(t.outputs['Generated'],s.inputs[0]);l.new(s.outputs[2],r.inputs[0]);r.color_ramp.elements[0].color=(.32,.33,.35,1);r.color_ramp.elements[1].color=(.75,.79,.85,1);l.new(r.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.75;sc.world=w
    def area(loc,size,power,tgt=(0,0,400)):
        L=bpy.data.lights.new('a','AREA');L.shape='RECTANGLE';L.size,L.size_y=size;L.energy=power;o=bpy.data.objects.new('a',L);o.location=loc;o.rotation_euler=(Vector(loc)-Vector(tgt)).to_track_quat('Z','Y').to_euler();sc.collection.objects.link(o)
    k=float(os.environ.get('LIGHT',1));area((0,0,4200),(1500,5500),4.5e7*k);area((5200,-2500,2300),(800,4500),2.2e7*k);area((-5200,2500,2300),(800,4500),2.2e7*k)
    f=bpy.data.meshes.new('floor');f.from_pydata([(-4e4,-4e4,-140),(4e4,-4e4,-140),(4e4,4e4,-140),(-4e4,4e4,-140)],[],[(0,1,2,3)]);fm=bpy.data.materials.new('floor');fm.use_nodes=True;fb=next(x for x in fm.node_tree.nodes if x.type=='BSDF_PRINCIPLED');fb.inputs['Base Color'].default_value=(.35,.36,.38,1);fb.inputs['Roughness'].default_value=.45;f.materials.append(fm);sc.collection.objects.link(bpy.data.objects.new('floor',f))
    WN=[c for c in ext.children if not c.hide_render];TOP=[o for o in inn.all_objects if any(k in o.name.lower() for k in ('headliner','roof','visor','header','mirror')) and 'headrest' not in o.name.lower()]
    for v in views:
        body.hide_render=v=='cockpit'                       # the cockpit is shown without the body and glass
        for c in WN+TOP: c.hide_render=v=='cockpit'
        loc,tgt,lens,res=V[v];c=bpy.data.cameras.new(v);c.lens=lens;c.clip_start=10;c.clip_end=1e5;o=bpy.data.objects.new(v,c);o.location=loc;o.rotation_euler=(Vector(loc)-Vector(tgt)).to_track_quat('Z','Y').to_euler();sc.collection.objects.link(o);sc.camera=o
        q=float(os.environ.get('RES',1));sc.render.resolution_x,sc.render.resolution_y=int(res[0]*q),int(res[1]*q);sc.render.filepath=os.path.abspath(f'img/car_{v}.png');bpy.ops.render.render(write_still=True);print('rendered',v,flush=True)
