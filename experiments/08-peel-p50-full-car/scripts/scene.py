"""Blender scene of the car from the CAD parts. scene.py build -> .blend ; scene.py render <view,...>"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import bpy,numpy as np,json,glob,os,trimesh,math,pickle
from mathutils import Vector
from step_mat import COL
W=os.environ.get('P50_WORK','work');OUT=os.environ.get('P50_OUT','out')
J={os.path.basename(f)[:-5]:json.load(open(f)) for f in sorted(glob.glob(W+'/parts/*.json'))}
def mat(n):
    if n in bpy.data.materials:return bpy.data.materials[n]
    r,g,b,me,ro,tr=COL[n];m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(r,g,b,1);p.inputs['Metallic'].default_value=me;p.inputs['Roughness'].default_value=ro;p.inputs['Transmission Weight'].default_value=tr;p.inputs['IOR'].default_value=1.45;m.diffuse_color=(r,g,b,1)
    if n=='body paint':p.inputs['Coat Weight'].default_value=.6;p.inputs['Coat Roughness'].default_value=.05
    if tr>.8:m.diffuse_color=(r,g,b,.25)
    return m
def add(name,v,f,mt,col=None,ang=30):
    me=bpy.data.meshes.new(name);me.from_pydata((np.asarray(v)*.001).tolist(),[],np.asarray(f).tolist());me.update();me.materials.append(mt if not isinstance(mt,str) else mat(mt));o=bpy.data.objects.new(name,me);(col or bpy.context.scene.collection).objects.link(o)
    me.shade_smooth();me.set_sharp_from_angle(angle=math.radians(ang));return o
def wipe():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def col(n):
    c=bpy.data.collections.get(n)
    if not c:c=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(c)
    return c
def car(names=None,shift=None):
    O={}
    for n in J:
        if names is not None and n not in names:continue
        m=trimesh.load(f'{W}/parts/{n}.stl');m.merge_vertices(digits_vertex=5);v=m.vertices+(shift(n,m) if shift else 0);O[n]=add(n,v,m.faces,J[n]['mat'],col(J[n]['group']))
    return O
def studio(bg=(.80,.81,.82),floor=(.62,.63,.64),scale=1.):
    s=bpy.context.scene;w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*bg,1);w.node_tree.nodes['Background'].inputs[1].default_value=.45
    m=bpy.data.materials.new('floor');m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*floor,1);p.inputs['Roughness'].default_value=.45
    n=40;a=np.linspace(0,np.pi/2,n);prof=[(-12,0),(3.2*scale,0)]+[(3.2*scale+2.5*np.sin(t),2.5-2.5*np.cos(t)) for t in a]+[(3.2*scale+2.5,9)];V=[];F=[]
    for y,z in prof:V+=[(-14,y,z),(14,y,z)]
    for i in range(len(prof)-1):F.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new('cove');me.from_pydata(V,[],F);me.materials.append(m);me.shade_smooth();o=bpy.data.objects.new('cove',me);s.collection.objects.link(o)
    def area(loc,tgt,size,e,sy=None):
        l=bpy.data.lights.new('a','AREA');l.energy=e;l.size=size;l.shape='RECTANGLE';l.size_y=sy or size;q=bpy.data.objects.new('a',l);s.collection.objects.link(q);q.location=loc;q.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();return q
    return [area((0,-.3,3.6),(0,0,0),2.6,70,3.4),area((-3.4,-1.6,1.8),(0,0,.6),.5,55,3.),area((3.4,-2.4,1.9),(0,0,.6),1.8,60),area((2.5,2.2,2.4),(0,0,.7),1.2,45)],o
def cam(pos,tgt,lens=60,ortho=None):
    s=bpy.context.scene;c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler();c.lens=lens
    if ortho:c.type='ORTHO';c.ortho_scale=ortho
    s.camera=o;return o
def render(f,x=1600,y=1000,spp=48):
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.max_bounces=10;s.cycles.transmission_bounces=10;s.render.resolution_x=x;s.render.resolution_y=y;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast' if 'AgX - Medium High Contrast' in [i.name for i in s.view_settings.bl_rna.properties['look'].enum_items] else 'None';s.view_settings.exposure=.35;s.render.image_settings.file_format='PNG';s.render.filepath=f;bpy.ops.render.render(write_still=True)
def flipcove(cove,ang):cove.rotation_euler[2]=ang
V={ # camera azimuth (deg, 0 = in front of the car, + = car's left), height, distance, target z, lens
'front_left':(38,1.15,4.25,.55,62),'front_right':(-40,1.05,4.25,.55,62),'rear_left':(142,1.2,4.25,.55,62),'rear_right':(-140,1.3,4.25,.55,62),'side_left':(90,.75,4.3,.58,64),'front':(0,.85,4.3,.58,64),'rear':(180,.85,4.3,.58,64)}
def go(view,f,**k):
    az,h,d,tz,le=V[view] if isinstance(view,str) else view;a=math.radians(az);p=(d*math.sin(a),-d*math.cos(a),h);cam(p,(0,0,tz),le);bpy.data.objects['cove'].rotation_euler[2]=a
    for o,l0 in LI:
        q=Vector(l0);c,s_=math.cos(a),math.sin(a);o.location=(c*q.x-s_*q.y,s_*q.x+c*q.y,q.z);o.rotation_euler=(Vector((0,0,.5))-o.location).to_track_quat('-Z','Y').to_euler()
    render(f,**k)
def light(**k):
    global LI;L,_=studio(**k);LI=[(o,tuple(o.location)) for o in L]
if __name__=='__main__':
    a=sys.argv[1];os.makedirs(W+'/r',exist_ok=True);wipe()
    if a=='build':car();bpy.context.scene.unit_settings.length_unit='MILLIMETERS';bpy.ops.wm.save_as_mainfile(filepath=OUT+'/cad/peel_p50_full_car.blend',compress=True)
    elif a=='render':
        car();light();sm=float(sys.argv[3]) if len(sys.argv)>3 else 1
        for v in sys.argv[2].split(','):go(v,f'{W}/r/{v}.png',x=int(1600*sm),y=int(1000*sm),spp=18 if sm==1 else 20)
