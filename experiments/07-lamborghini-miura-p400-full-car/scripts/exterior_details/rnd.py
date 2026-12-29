# shared render helper. rnd(objs, out, cam, target, scale(ortho mm), ...) objs: list of (V,F,color,rough,metal,alpha)
import bpy, numpy as np, math
from mathutils import Vector
S=1001.378
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(name,rgb,rough=.4,metal=0.,alpha=1.):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Alpha'].default_value=alpha; m.diffuse_color=(*rgb,alpha); return m
def add(name,V,F,m,smooth=False,mat4=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]); me.materials.append(m)
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def wire(o,t=.5,rgb=(0,0,0)):
    c=o.copy(); c.data=o.data.copy(); c.data.materials.clear(); c.data.materials.append(mat('w',rgb,1)); bpy.context.scene.collection.objects.link(c)
    md=c.modifiers.new('w','WIREFRAME'); md.thickness=t; md.offset=0; md.use_even_offset=False
def setup(res=(1400,900),samples=24,bg=(.8,.82,.85)):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.max_bounces=4
    s.render.resolution_x,s.render.resolution_y=res; s.view_settings.view_transform='Standard'
    w=bpy.data.worlds.new('w'); w.use_nodes=True; n=[k for k in w.node_tree.nodes if k.type=='BACKGROUND'][0]; n.inputs[0].default_value=(*bg,1); n.inputs[1].default_value=.7; s.world=w
    L=bpy.data.lights.new('s','SUN'); L.energy=2.2; L.angle=.2; lo=bpy.data.objects.new('s',L); lo.rotation_euler=(.6,.35,.4); s.collection.objects.link(lo)
def shot(out,direction,target,width,persp=False):
    s=bpy.context.scene; d=Vector(direction).normalized(); c=bpy.data.cameras.new('c'); c.clip_end=1e5; c.clip_start=1
    if persp: c.lens=50; dist=width*1.4
    else: c.type='ORTHO'; c.ortho_scale=width; dist=6000
    o=bpy.data.objects.new('c',c); s.collection.objects.link(o); o.location=Vector(target)+d*dist
    o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.camera=o; s.render.filepath=out; bpy.ops.render.render(write_still=True)
