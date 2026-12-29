"""Cycles renders of the read-back STEP.  usage: hero.py view out.png"""
import bpy,sys,pickle,numpy as np
from mathutils import Vector
v,out=sys.argv[-2:];A=pickle.load(open('/root/work/asm.pkl','rb'));B=pickle.load(open('/root/work/cache/body.pkl','rb'))
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.render.threads_mode='FIXED';S.render.threads=3;S.render.resolution_x=1200;S.render.resolution_y=760;S.view_settings.view_transform='AgX';S.view_settings.exposure=.9
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
def mat(c,metal=0,rough=.55,alpha=1):
    m=bpy.data.materials.new('m');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*[x**2.2 for x in c],1);b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;b.inputs['Alpha'].default_value=alpha;return m
def add(n,V,F,m,sm=True):
    me=bpy.data.meshes.new(n);V=np.asarray(V)/1000;F=np.asarray(F);me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype('f').ravel());me.loops.add(F.size);me.loops.foreach_set('vertex_index',F.astype('i').ravel());me.polygons.add(len(F));me.polygons.foreach_set('loop_start',np.arange(0,F.size,3,dtype='i'));me.update(calc_edges=True);me.validate();me.materials.append(m);o=bpy.data.objects.new(n,me);S.collection.objects.link(o)
    if sm:me.shade_smooth()
hide={'driver':('headliner','visor','overhead','windscreen','mirror','switch bez','switch gu','switches'),'cut':('windscreen seal',),'car':()}[v]
mats={}
for p in A:
    n=p['name']
    if any(h in n for h in hide) and 'console' not in n[:7]:continue
    if v=='cut' and 'right' in n and p['group']=='doors':continue
    if v=='driver' and p['group']=='seats' and False:continue
    k=tuple(np.round(p['col'] or (.5,.5,.5),3));bright=min(k)>.55 and max(k)-min(k)<.1
    # weld per-face nodes for smooth shading inside faces only (each face has its own nodes: no fake smoothing over seams)
    if k not in mats:mats[k]=mat([x if i else x for i,x in enumerate(k)],1. if bright else 0,.22 if bright else .5)
    add(n,p['V'],p['F'],mats[k])
body=dict(car=('front_clam','cabin','rear_clam','tail_panel','sill_left','sill_right','door_right'),cut=(),driver=())[v]
orange=mat((.93,.42,.08),0,.25)
for n in body:
    X,T=B[n];add(n,X,T,orange)
def light(loc,e,size,to=(0,0,.4)):
    L=bpy.data.lights.new('l','AREA');L.energy=e;L.size=size;o=bpy.data.objects.new('l',L);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o)
light((3,-2,3.5),160,2.5);light((-3,2,3),90,3);light((0,0,4),80,3)
if v!='car':light((0,1.2,1.6),14,.8,(0,-.4,.4))
g=bpy.data.meshes.new('g');g.from_pydata([(-20,-20,-.09),(20,-20,-.09),(20,20,-.09),(-20,20,-.09)],[],[(0,1,2,3)]);g.materials.append(mat((.35,.36,.38),0,.7));S.collection.objects.link(bpy.data.objects.new('g',g))
loc,to,lens=dict(driver=((-.02,.62,.95),(.12,-.5,.5),19),cut=((-2.5,-.55,1.55),(0,.02,.45),45),car=((3.3,-1.9,1.75),(.1,-.05,.42),42))[v]
c=bpy.data.cameras.new('c');c.lens=lens;c.clip_start=.02;o=bpy.data.objects.new('c',c);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o);S.camera=o
S.render.filepath=out;bpy.ops.render.render(write_still=True)
