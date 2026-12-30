"""Pictures of tools, motors and electrics for the build guide, modelled here from simple shapes. args: names|all [samples]"""
import bpy,math,sys,os,numpy as np
from mathutils import Vector,Matrix
W='work';R=W+'/g';pi=math.pi
C=dict(blue=(.02,.17,.42),dark=(.03,.033,.04),grey=(.32,.34,.37),steel=(.62,.64,.67),red=(.62,.04,.03),orange=(.9,.25,.02),yellow=(.9,.55,.03),white=(.8,.81,.82),black=(.012,.012,.014),wood=(.55,.33,.15),brass=(.78,.55,.2),screen=(.35,.55,.42),car=(.30,.62,.78),glass=(.02,.07,.05),green=(.05,.33,.13),copper=(.8,.35,.16))
ME=dict(steel=(1,.28),brass=(1,.3),copper=(1,.3))
def mat(n):
    if n in bpy.data.materials:return bpy.data.materials[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*C[n],1);a,b=ME.get(n,(0,.38));p.inputs['Metallic'].default_value=a;p.inputs['Roughness'].default_value=.06 if n=='glass' else b;return m
def fin(o,c,bev=0,seg=4,ang=30):
    o.data.materials.append(mat(c));o.data.shade_smooth()
    if bev:m=o.modifiers.new('b','BEVEL');m.width=bev;m.segments=seg;m.limit_method='ANGLE';m.angle_limit=math.radians(35);m.harden_normals=False
    m=o.modifiers.new('e','NODES') if 0 else None;o.data.set_sharp_from_angle(angle=math.radians(ang));return o
def new(v,f,c,**k):
    me=bpy.data.meshes.new('m');me.from_pydata([tuple(map(float,q)) for q in v],[],[tuple(map(int,q)) for q in f]);me.update();o=bpy.data.objects.new('o',me);bpy.context.scene.collection.objects.link(o);return fin(o,c,**k)
def M(at=(0,0,0),rot=(0,0,0)):
    from mathutils import Euler;return Matrix.Translation(at)@Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
def box(at,s,c,b=None,rot=(0,0,0),taper=1.):
    x,y,z=[q/2 for q in s];v=[(sx*x*(taper if sz>0 else 1),sy*y*(taper if sz>0 else 1),sz*z) for sz in(-1,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))];f=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]
    o=new(v,f,c,bev=min(s)*.12 if b is None else b);o.matrix_world=M(at,rot);return o
def lathe(p,at,rot,c,n=64,b=0):
    """profile (r,z) turned round z"""
    p=[(max(r,1e-5),z) for r,z in p];v=[(r*math.cos(2*pi*i/n),r*math.sin(2*pi*i/n),z) for r,z in p for i in range(n)];f=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(p)-1) for i in range(n)]
    f+=[tuple(range(n))[::-1],tuple((len(p)-1)*n+i for i in range(n))];o=new(v,f,c,bev=b,ang=28);o.matrix_world=M(at,rot);return o
def cyl(a,b,r,c,bev=None,r2=None):
    a,b=Vector(a),Vector(b);L=(b-a).length;o=lathe([(r,0),(r2 or r,L)],(0,0,0),(0,0,0),c,b=min(r,L)*.1 if bev is None else bev);o.matrix_world=Matrix.Translation(a)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4();return o
def tube(pts,r,c,smooth=True):
    cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=6;cu.use_fill_caps=True;s=cu.splines.new('BEZIER' if smooth else 'POLY')
    if smooth:
        s.bezier_points.add(len(pts)-1)
        for q,p in zip(s.bezier_points,pts):q.co=p;q.handle_left_type=q.handle_right_type='AUTO'
    else:
        s.points.add(len(pts)-1)
        for q,p in zip(s.points,pts):q.co=(*p,1)
    s.resolution_u=24;cu.materials.append(mat(c));o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);return o
def poly(p,t,c,at=(0,0,0),rot=(0,0,0),b=0):
    n=len(p);v=[(x,y,-t/2) for x,y in p]+[(x,y,t/2) for x,y in p];o=new(v,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],c,bev=b);o.matrix_world=M(at,rot);return o
def arc(r,a,b,n=24,c=(0,0)):return [(c[0]+r*math.cos(math.radians(t)),c[1]+r*math.sin(math.radians(t))) for t in np.linspace(a,b,n)]
def ell(at,s,c,cut=None,rot=(0,0,0),n=96):
    v=[];f=[]
    for i in range(n+1):
        for j in range(n):t=pi*i/n;u=2*pi*j/n;v.append((s[0]*math.sin(t)*math.cos(u),s[1]*math.sin(t)*math.sin(u),s[2]*math.cos(t)))
    for i in range(n):
        for j in range(n):
            q=(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n)
            if cut is None or all(cut(Vector(v[k])) for k in q):f.append(q)
    o=new(v,f,c,ang=60);o.matrix_world=M(at,rot);return o
def gear(r,n,t,at,rot,c='steel'):
    p=[]
    for i in range(n):
        for a,k in((0,.93),(.3,1.),(.5,1.),(.8,.93)):u=2*pi*(i+a)/n;p.append((r*k*math.cos(u),r*k*math.sin(u)))
    return poly(p,t,c,at,rot)
# ---- workshop tools (units: decimetres, roughly) ----
def welder():
    box((0,0,1.6),(1.7,3.6,2.9),'blue',.18);box((0,-1.83,1.6),(1.5,.08,2.6),'dark',.1);box((0,-1.89,2.45),(.9,.06,.42),'screen',.04)
    for x in(-.42,.42):cyl((x,-1.86,1.7),(x,-2.08,1.7),.2,'grey')
    for x in(-.45,.1,.5):cyl((x,-1.86,.75),(x,-2.02,.75),.15,'brass' if x>0 else 'black')
    tube([(0,-1.3,3.0),(0,-1.2,3.45),(0,0,3.6),(0,1.2,3.45),(0,1.3,3.0)],.11,'black')
    for i in range(6):box((.87,-.8+i*.32,1.2),(.03,.12,1.3),'dark',.01)
    tube([(-.45,-2.0,.75),(-.5,-3.0,.5),(-1.6,-3.6,.14),(-2.9,-3.0,.14),(-3.2,-2.0,.2)],.09,'black');tube([(-3.2,-2.05,.2),(-3.25,-1.5,.32),(-3.1,-.95,.55)],.17,'orange');cyl((-3.1,-.95,.55),(-2.95,-.45,.6),.12,'copper');tube([(.5,-2.0,.75),(.7,-3.0,.3),(1.8,-3.4,.12),(2.6,-2.7,.14)],.08,'black');box((2.75,-2.4,.2),(.3,.9,.3),'red',.08,(0,0,-15))
def grinder():
    lathe([(.42,0),(.46,.2),(.40,1.6),(.44,2.4),(.38,2.7)],(0,0,.75),(0,90,0),'blue',b=.04);box((-.35,0,.75),(.85,.8,.75),'grey',.16);cyl((-.4,0,.5),(-.4,0,.12),.2,'steel');lathe([(1.0,0),(1.0,.04)],(-.4,0,.12),(0,0,0),'dark');lathe([(.3,0),(.3,.06)],(-.4,0,.08),(0,0,0),'steel')
    poly(arc(1.12,-80,100)+arc(.35,100,-80),.05,'steel',(-.4,0,.3),b=.01);cyl((-.4,.4,.75),(-.4,1.75,.95),.17,'black');tube([(2.7,0,.75),(3.2,0,.6),(3.6,.5,.15),(4.2,1.2,.1)],.07,'black');box((1.1,0,1.17),(.6,.2,.12),'red',.04)
def drillpress():
    box((0,0,.15),(2.2,3.2,.3),'grey',.06);cyl((0,1.0,.3),(0,1.0,6.2),.28,'steel');box((0,-.35,2.2),(1.9,1.8,.16),'grey',.05);box((0,.6,2.15),(.6,1.0,.35),'grey');box((0,0,5.3),(1.3,2.8,1.3),'blue',.16);cyl((0,1.1,5.95),(0,1.1,6.25),.5,'dark');cyl((0,1.75,4.6),(0,1.75,5.9),.48,'dark')
    cyl((0,-.6,4.65),(0,-.6,4.2),.22,'steel');lathe([(.12,0),(.26,.18),(.26,.5)],(0,-.6,3.7),(0,0,0),'dark');cyl((0,-.6,3.7),(0,-.6,2.9),.06,'steel');cyl((.6,-.3,5.0),(.95,-.3,5.0),.2,'steel')
    for a in(30,150,270):q=(.9,-.3+1.1*math.cos(math.radians(a)),5.0+1.1*math.sin(math.radians(a)));cyl((.9,-.3,5.0),q,.05,'steel');ell(q,(.14,.14,.14),'black')
    box((0,-1.42,5.35),(.8,.06,.5),'white',.03)
def cordless():
    lathe([(.36,0),(.42,.2),(.42,1.3),(.34,1.5)],(-.9,0,2.6),(0,90,0),'orange',b=.05);lathe([(.32,0),(.3,.35),(.2,.6),(.1,.7)],(.6,0,2.6),(0,90,0),'dark');cyl((1.2,0,2.6),(2.1,0,2.6),.05,'steel');box((-.35,0,1.45),(.62,.5,1.9),'dark',.18,(0,8,0));box((-.45,0,.4),(1.25,.75,.55),'orange',.12);box((-.45,0,.08),(1.2,.72,.25),'black',.08);box((.05,0,2.0),(.18,.22,.4),'red',.06)
def hacksaw():
    tube([(-2.0,0,.25),(-2.0,0,1.5),(-1.8,0,1.7),(1.6,0,1.7),(1.8,0,1.5),(1.8,0,.9)],.09,'red',False);box((-.1,0,.25),(3.9,.03,.18),'steel',0);p=[(-.25,0),(.25,0),(.45,.6),(.3,1.2),(-.2,1.15),(-.35,.6)];poly(p,.28,'black',(2.15,0,.15),(90,0,0),.09);cyl((-2.2,0,.25),(-1.95,0,.25),.08,'steel')
def bender():
    lathe([(1.0,0),(1.0,.12),(.85,.22),(1.0,.32),(1.0,.44)],(0,0,.2),(0,0,0),'grey');cyl((0,0,.1),(0,0,.95),.2,'steel');tube([(0,-.8,.42),(3.8,-1.3,.42)],.12,'blue',False);tube([(-.3,.9,.8),(-3.6,2.0,.8)],.12,'blue',False);cyl((2.6,-1.14,.42),(3.9,-1.31,.42),.17,'black');cyl((-2.6,1.67,.8),(-3.7,2.03,.8),.17,'black');tube([(-3.2,-.97,.42),(-.4,-.97,.42)]+[(.97*math.sin(math.radians(a)),-.97*math.cos(math.radians(a)),.42) for a in range(0,75,12)]+[(1.4,1.1,.42),(2.1,3.0,.42)],.13,'steel',False);box((-.55,-1.25,.42),(.7,.35,.35),'dark')
def clamps():
    for y,s in((0,1.),(1.3,.8)):
        box((0,y,1.9*s),(.28,.1,3.8*s),'steel',.02);box((.65,y,3.65*s),(1.5,.24,.35),'red',.06);box((.65,y,1.5*s),(1.5,.24,.35),'red',.06);cyl((1.2,y,.55*s),(1.2,y,2.6*s),.09,'steel');cyl((1.2,y,2.6*s),(1.2,y,2.72*s),.2,'dark');cyl((1.2,y,0),(1.2,y,.95*s),.2,'wood');cyl((1.2,y,3.48*s),(1.2,y,3.36*s),.2,'dark')
def files():
    for i,(w,t,c) in enumerate(((.42,.1,'blue'),(.26,.26,'red'),(.3,.14,'yellow'))):
        y=i*.8;box((0,y,.2),(3.4,w,t),'steel',.01);lathe([(.1,0),(.2,.2),(.17,.6),(.23,1.1),(.12,1.35)],(1.7,y,.2),(0,90,0),c)
        for k in range(24):box((-1.55+k*.13,y,.2+t/2),(.02,w*1.25,.015),'grey',0,(0,0,28)) if w>.3 else None
def measure():
    poly([(0,0),(2.6,0),(2.6,.36),(0,.36)],.04,'steel',(-.2,-.2,.12));box((-.35,.75,.2),(.42,2.3,.32),'dark',.03);box((.1,1.0,.85),(.0001+.9,.9,1.),'yellow',.2) if 0 else None
    lathe([(.75,0),(.8,.1),(.8,.5),(.75,.6)],(1.5,1.7,.1),(0,0,0),'yellow',b=.03);lathe([(.5,0),(.5,.03)],(1.5,1.7,.7),(0,0,0),'dark');box((2.0,1.15,.38),(1.1,.45,.5),'yellow',.06);box((3.4,.95,.2),(2.6,.36,.02),'white',0)
    for k in range(20):box((2.35+k*.12,.82,.215),(.015,.1 if k%5 else .2,.005),'black',0)
def caliper():
    box((.4,0,.1),(4.4,.34,.08),'steel',.01);poly([(-1.8,.17),(-1.8,-1.15),(-1.65,-1.2),(-1.35,-.3),(-1.35,.17)],.08,'steel',(0,0,.1));poly([(-1.8,.17),(-1.7,.65),(-1.62,.17)],.06,'steel',(0,0,.1));poly([(-.95,-.17),(-.95,-1.15),(-1.1,-1.2),(-1.2,-.4),(-1.2,-.17)][::-1],.08,'steel',(0,0,.12));poly([(-1.2,.17),(-1.1,.65),(-1.02,.17)],.06,'steel',(0,0,.12));box((-.3,0,.17),(1.8,.62,.2),'dark',.05);box((-.3,.05,.28),(1.1,.3,.03),'screen',.02);cyl((.35,-.42,.05),(.35,-.42,.25),.14,'steel')
    box((2.2,1.3,.35),(1.3,.5,.7),'dark',.08);box((2.2,1.04,.42),(.8,.02,.3),'screen',.01);box((2.2,1.3,.02),(1.3,.5,.06),'steel',.01)
def torque():
    cyl((-2.6,0,.3),(2.0,0,.3),.12,'steel');lathe([(.2,0),(.24,.1),(.2,.7),(.24,1.3),(.2,1.45)],(-3.4,0,.3),(0,90,0),'black');box((2.2,0,.3),(.75,.5,.36),'steel',.14);cyl((2.25,0,.1),(2.25,0,-.0),.14,'steel');cyl((-1.9,0,.3),(-1.6,0,.3),.15,'red')
    for i,r in enumerate((.2,.25,.3,.36)):o=lathe([(r*.65,.5),(r*.65,.12),(r*.9,.0),(r,.0),(r,.5)],(-.9+i*.85,-1.1,0),(0,0,0),'steel')
def spanners():
    for i,s in enumerate((1.,.85,.7)):
        y=i*.9;box((0,y,.12),(3.*s,.24*s,.1),'steel',.03);o=lathe([(.24*s,0),(.4*s,0),(.4*s,.16),(.24*s,.16),(.24*s,0)],(1.7*s,y,.04),(0,0,0),'steel');p=arc(.44*s,50,310)+[(.02,-.2*s),(-.1*s,-.0),(.02,.2*s)];poly(p,.16,'steel',(-1.75*s,y,.12),(0,0,180))
def helmet():
    ell((0,0,1.3),(1.05,1.25,1.5),'blue',lambda v:v.y<.45 and v.z>-1.25);box((0,-1.17,1.6),(1.35,.28,.85),'dark',.08,(-8,0,0));box((0,-1.33,1.62),(1.1,.05,.55),'glass',.02,(-8,0,0));lathe([(1.0,0),(1.05,0),(1.05,.25),(1.0,.25)],(0,.25,2.0),(12,0,0),'black');cyl((1.02,.25,1.9),(1.2,.25,1.9),.18,'black');cyl((-1.02,.25,1.9),(-1.2,.25,1.9),.18,'black')
def respirator():
    ell((0,0,1.2),(.85,.95,.95),'grey',lambda v:v.y<.25);lathe([(.32,0),(.32,.18),(.26,.24)],(0,-.85,1.0),(90,0,0),'dark')
    for s in(-1,1):lathe([(.5,0),(.55,.05),(.55,.35),(.45,.42)],(s*.72,-.55,1.05),(90,0,s*38),'dark',b=.02);lathe([(.44,0),(.44,.04)],(s*1.0,-.88,1.05),(90,0,s*38),'red');tube([(s*.8,.1,1.5),(s*1.0,.9,1.9),(s*.5,1.7,2.0),(0,1.9,2.0)],.05,'black')
def ears():
    tube([(-1.0,0,1.0),(-1.05,0,2.0),(-.6,0,2.75),(0,0,2.95),(.6,0,2.75),(1.05,0,2.0),(1.0,0,1.0)],.1,'black')
    for s in(-1,1):ell((s*1.0,0,.95),(.34,.6,.75),'yellow');ell((s*.78,0,.95),(.2,.52,.66),'black')
    for s in(-1,1):box((s*.55,-1.6,.45),(.85,.08,.55),'glass',.04)
    tube([(-1.0,-1.6,.7),(0,-1.65,.74),(1.0,-1.6,.7)],.05,'black');[tube([(s*1.0,-1.6,.65),(s*1.05,-1.0,.62),(s*1.0,-.45,.35)],.05,'black') for s in(-1,1)]
def printer():
    box((0,0,.25),(3.4,3.4,.45),'dark',.08);box((0,0,.72),(2.4,2.4,.08),'black',.02);box((0,0,.6),(2.2,2.2,.1),'grey',.02)
    for s in(-1,1):box((s*1.55,.35,2.2),(.24,.24,3.9),'dark',.03)
    box((0,.35,4.1),(3.35,.24,.24),'dark',.03);box((0,.2,2.3),(3.1,.2,.24),'grey',.03);box((.3,-.05,2.2),(.55,.45,.7),'blue',.06);lathe([(.03,0),(.12,.2),(.12,.35)],(.3,-.1,1.62),(0,0,0),'brass');box((0,-1.72,.3),(.9,.06,.3),'screen',.03)
    p=[];[p.append((1.0*math.sin(t),1.3*math.cos(t)-1.3)) for t in np.linspace(-.9,.9,30)];q=p+[(x*.93,y-.09) for x,y in p[::-1]];o=poly(q,.86,'car',(0,0,1.2));lathe([(.75,0),(.75,.08),(.3,.08),(.3,.55),(.75,.55),(.75,.63)],(-.31,.45,5.05),(0,90,0),'dark');lathe([(.62,0),(.62,.45)],(-.22,.45,5.05),(0,90,0),'car')
def jigsaw():
    box((0,0,1.0),(2.4,.75,.9),'blue',.2);tube([(-.9,0,1.3),(-.85,0,2.0),(0,0,2.2),(.8,0,1.95),(.95,0,1.3)],.22,'dark');box((.1,0,.32),(2.6,1.2,.08),'steel',.02);box((1.0,0,.6),(.35,.3,.6),'grey',.05);box((1.0,0,-.15),(.16,.03,1.2),'steel',0);box((.4,0,-.05),(3.4,2.4,.24),'wood',.01) if 0 else None;tube([(-1.2,0,1.1),(-1.8,0,1.0),(-2.4,.5,.3),(-3.0,1.2,.2)],.07,'black')
def sanding():
    box((0,0,.3),(3.8,.75,.36),'blue',.08);box((0,0,.07),(3.8,.75,.08),'orange',.01);box((0,0,.62),(2.4,.34,.4),'blue',.14);
    for i,c in enumerate(('orange','copper','grey')):box((-.6+i*.5,-1.3-.15*i,.03+i*.03),(1.3,1.0,.03),c if c!='copper' else 'wood',0,(0,0,8*i))
def resin():
    lathe([(.62,0),(.75,1.5),(.72,1.5),(.6,.06),(0,.06)],(0,0,0),(0,0,0),'white');lathe([(.6,0),(.69,.95),(0,.95)],(0,0,.06),(0,0,0),'yellow');cyl((.1,.1,.4),(.75,.5,2.4),.05,'wood')
    cyl((1.5,-.8,.3),(3.0,-.8,.3),.28,'white');tube([(3.0,-.8,.3),(3.25,-.8,.3),(3.25,-.4,.4),(2.3,-.0,.45),(2.3,.5,.5)],.05,'steel',False);cyl((2.3,.4,.5),(2.3,1.7,.62),.14,'red');box((-1.7,-.6,.14),(.9,.7,.16),'black',.02);box((-1.7,-.12,.15),(.92,.35,.2),'steel',.02);cyl((-1.7,.05,.15),(-1.7,1.3,.2),.13,'wood')
    lathe([(.35,0),(.95,0),(.95,1.0),(.35,1.0),(.35,0)],(-1.6,2.6,.95),(0,90,0),'white')
def electric():
    box((-.9,0,.25),(1.0,1.9,.4),'yellow',.1);box((-.9,0,.46),(.86,1.7,.06),'dark',.03);box((-.9,.5,.5),(.65,.45,.04),'screen',.01);lathe([(.24,0),(.24,.1)],(-.9,-.15,.48),(0,0,0),'grey');tube([(-1.1,-.95,.3),(-1.3,-1.8,.1),(-.3,-2.2,.1),(.6,-1.7,.1)],.05,'red');tube([(-.7,-.95,.3),(-.6,-1.6,.1),(.3,-1.6,.1),(1.0,-1.2,.1)],.05,'black');cyl((.6,-1.7,.1),(1.3,-1.4,.1),.08,'red');cyl((1.0,-1.2,.1),(1.6,-.8,.1),.08,'black')
    for s in(-1,1):tube([(1.2+s*.05,.4,.2),(1.2+s*.22,1.0,.2),(1.2+s*.3,2.2,.2)],.12,'red');poly([(0,0),(.16,0),(.1,.75),(0,.8)] if s>0 else [(-.16,0),(0,0),(0,.8),(-.1,.75)],.12,'steel',(1.2,-.45,.2))
    cyl((1.2,.3,.05),(1.2,.3,.38),.13,'steel')
def stands():
    for x,s in((-1.1,1),(1.1,1)):
        for a in range(4):t=math.radians(45+90*a);tube([(x+1.0*math.cos(t),1.0*math.sin(t),.06),(x+.25*math.cos(t),.25*math.sin(t),1.9)],.1,'red',False)
        box((x,0,1.9),(.55,.55,.25),'red',.05);box((x,0,2.4),(.26,.26,1.3),'steel',.03);box((x,0,3.1),(.9,.32,.16),'steel',.04);[box((x+q*.4,0,3.25),(.12,.32,.25),'steel',.03) for q in(-1,1)]
        for a in range(4):
            t,u=math.radians(45+90*a),math.radians(135+90*a);tube([(x+.8*math.cos(t),.8*math.sin(t),.55),(x+.8*math.cos(u),.8*math.sin(u),.55)],.05,'red',False)
# ---- motors and electrics ----
def bldc():
    lathe([(.98,0),(1.05,.05),(1.05,.25),(.98,.3),(.98,2.3),(1.05,2.35),(1.05,2.6),(.9,2.7)],(-1.35,0,1.15),(0,90,0),'dark',b=.02)
    for a in range(0,360,15):t=math.radians(a);box((0,1.0*math.cos(t),1.15+1.0*math.sin(t)),(1.9,.05,.14),'grey',.01,(a-90,0,0)) 
    cyl((1.3,0,1.15),(1.75,0,1.15),.12,'steel');gear(.32,9,.12,(1.65,0,1.15),(0,90,0));[box((x,y,.1),(.35,.5,.16),'steel',.03) for x in(-.7,.7) for y in(-.75,.75)];box((0,0,.2),(1.9,1.4,.08),'steel',.02)
    for i,c in enumerate(('yellow','green','blue')):tube([(-1.2,.6,1.5+i*.14),(-1.9,.9,1.4+i*.1),(-2.4,1.2,.4),(-2.6+i*.2,2.3,.3)],.055,c)
    box((-2.4,2.9,.35),(1.7,1.1,.55),'grey',.05);[box((-2.4+q*.16,2.9,.68),(.05,1.1,.16),'grey',.01) for q in range(-5,6)]
def battery():
    box((0,0,1.0),(3.2,1.5,1.9),'dark',.12);box((0,-.77,1.0),(2.2,.03,1.0),'blue',.02);box((0,0,1.98),(3.0,1.3,.08),'grey',.03);tube([(-.8,0,2.0),(-.75,0,2.35),(.75,0,2.35),(.8,0,2.0)],.09,'black');tube([(1.3,.2,2.0),(1.5,.2,2.5),(2.2,-.2,2.2),(2.5,-.8,.6)],.08,'red');tube([(1.3,-.2,2.0),(1.4,-.3,2.4),(2.0,-.6,2.1),(2.2,-1.1,.6)],.08,'black');box((2.35,-1.0,.4),(.5,.35,.4),'yellow',.04)
def engine():
    box((0,0,1.0),(1.7,1.6,1.3),'grey',.15);box((0,0,.2),(2.0,2.0,.22),'grey',.04)
    ro=(0,-28,0);[box((-.55-.11*k*1.0,0,1.75+.2*k*.9),(1.25,1.35,.07),'grey',.01,ro) for k in range(6)];box((-1.25,0,2.95),(1.0,1.2,.45),'dark',.08,ro)
    lathe([(1.05,0),(1.15,.1),(1.15,.7),(.9,.95),(.5,1.0)],(0,.75,1.3),(-90,0,0),'red',b=.03);lathe([(.5,0),(.5,.08)],(0,1.72,1.3),(-90,0,0),'black')
    box((.75,.05,2.85),(1.7,2.0,.85),'black',.24);cyl((.9,.2,3.25),(.9,.2,3.45),.25,'dark');box((-1.6,-.6,2.1),(.7,.9,.8),'steel',.12);box((.9,-1.0,1.95),(.9,.55,.7),'dark',.08)
    cyl((0,-.8,1.0),(0,-1.6,1.0),.14,'steel');lathe([(.48,0),(.5,.05),(.5,.4),(.45,.45)],(0,-1.15,1.0),(90,0,0),'steel');gear(.3,12,.12,(0,-1.0,1.0),(90,0,0))
def pitbike():
    lathe([(.95,0),(1.0,.08),(1.0,.5),(.85,.6)],(0,-.45,1.1),(90,0,0),'grey',b=.02);lathe([(.95,0),(1.0,.08),(1.0,.5),(.85,.6)],(0,.45,1.1),(-90,0,0),'grey',b=.02);box((.1,0,1.1),(2.6,1.1,1.5),'steel',.3);lathe([(.62,0),(.68,.05),(.6,.5)],(1.25,-.4,1.0),(90,0,0),'grey');gear(.38,14,.1,(1.5,.75,1.1),(90,0,0));cyl((1.5,.4,1.1),(1.5,.85,1.1),.12,'steel')
    for k in range(8):box((-1.25-.15*k,0,1.45),(.07,1.35,1.35),'steel',.02)
    box((-2.65,0,1.45),(.55,1.25,1.25),'grey',.12);cyl((-2.65,-.62,1.45),(-2.65,-.78,1.45),.42,'steel');tube([(-2.5,0,2.0),(-2.3,0,2.5),(-1.7,0,2.75)],.16,'steel');box((-1.35,0,2.8),(.55,.5,.6),'dark',.08);cyl((-1.05,0,2.8),(-.4,0,2.8),.35,'red');tube([(-2.7,0,.85),(-2.8,.2,.3),(-2.2,.7,.1),(-.8,.9,.1)],.13,'steel');cyl((.2,0,1.85),(1.3,0,1.95),.3,'dark')
def hubmotor():
    n=48;P=[];
    for i in range(33):t=2*pi*i/32;P.append((2.05+.48*math.cos(t),.62*math.sin(t)))
    lathe(P,(0,0,2.55),(90,0,0),'black',96)
    for z in(-.3,-.1,.1,.3):lathe([(2.50,z-.03),(2.56,z-.03),(2.56,z+.03),(2.50,z+.03),(2.50,z-.03)],(0,0,2.55),(90,0,0),'black',96)
    lathe([(1.7,-.5),(1.75,-.45),(1.75,.45),(1.7,.5)],(0,0,2.55),(90,0,0),'grey',96);lathe([(1.45,0),(1.4,.12),(.5,.2),(.4,.3)],(0,-.45,2.55),(90,0,0),'steel',96);cyl((0,-1.3,2.55),(0,1.3,2.55),.14,'steel');[cyl((1.15*math.cos(a),-.55,2.55+1.15*math.sin(a)),(1.15*math.cos(a),-.68,2.55+1.15*math.sin(a)),.09,'dark') for a in np.linspace(0,2*pi,9)[:-1]];tube([(0,-1.0,2.5),(.3,-1.3,2.0),(1.2,-1.6,.6),(2.4,-1.8,.1)],.08,'orange')
def chainkit():
    gear(1.32,44,.1,(0,0,1.5),(90,0,0));gear(.34,11,.1,(-3.2,0,1.5),(90,0,0));n=46;r1,r2=1.36,.38;L=[]
    L+=[(1.0*r1*math.cos(t),1.5+r1*math.sin(t)) for t in np.linspace(1.88,-1.88,26)];L+=[(-3.2+r2*math.cos(t),1.5+r2*math.sin(t)) for t in np.linspace(-1.88-.0,-4.4,10)]
    P=[];L.append(L[0])
    for a,b in zip(L[:-1],L[1:]):
        d=math.dist(a,b);[P.append((a[0]+(b[0]-a[0])*i/max(1,round(d/.05)),a[1]+(b[1]-a[1])*i/max(1,round(d/.05)))) for i in range(max(1,round(d/.05)))]
    Q=[P[0]]
    for p in P:
        if math.dist(p,Q[-1])>=.2:Q.append(p)
    for i,(a,b) in enumerate(zip(Q[:-1],Q[1:])):
        an=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
        for s in(-1,1):box(((a[0]+b[0])/2,s*(.09 if i%2 else .13),(a[1]+b[1])/2),(.27,.035,.15),'steel',.012,(0,-an,0))
        cyl((a[0],-.15,a[1]),(a[0],.15,a[1]),.05,'dark',0)
def safety():
    cyl((-1.1,0,.1),(-1.1,0,.7),.55,'yellow');lathe([(.35,0),(.6,.3),(.6,.5),(.45,.6)],(-1.1,0,.7),(0,0,0),'red',b=.03);box((1.0,0,.35),(1.7,1.1,.55),'dark',.06);[box((.45+i*.28,0,.68),(.14,.55,.2),c,.02) for i,c in enumerate(('red','orange','blue','yellow','white'))]
    box((3.0,0,.3),(.7,1.3,.4),'grey',.04);cyl((3.0,-.35,.5),(3.0,-.35,.8),.13,'brass');cyl((3.0,.35,.5),(3.0,.35,.8),.13,'brass')
T='welder grinder drillpress cordless hacksaw bender clamps files measure caliper torque spanners helmet respirator ears printer jigsaw sanding resin electric stands bldc battery engine pitbike hubmotor chainkit safety'.split()
AZ=dict(files=(25,42),measure=(20,42),caliper=(15,50),spanners=(20,48),torque=(20,40),bender=(20,42),electric=(20,48),hacksaw=(20,12),chainkit=(18,10),grinder=(25,30),sanding=(25,32),engine=(-38,22),bldc=(35,26),pitbike=(-150,18),hubmotor=(28,12))
def shoot(n,spp,x=880,y=660):
    bpy.ops.wm.read_factory_settings(use_empty=True);globals()[n]();s=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();P=[]
    for o in s.collection.objects:
        e=o.evaluated_get(dg);m=e.to_mesh();P+=[tuple(e.matrix_world@v.co) for v in m.vertices]
    P=np.array(P);z0=P[:,2].min();az,el=AZ.get(n,(32,20));a,b=math.radians(az),math.radians(el);d=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)));q=d.to_track_quat('Z','Y');r,u=np.array(q@Vector((1,0,0))),np.array(q@Vector((0,1,0)));U,V=P@r,P@u;cu,cv=(U.max()+U.min())/2,(V.max()+V.min())/2;sc=max(U.max()-U.min(),(V.max()-V.min())*x/y)*1.16
    k=np.array(d)*30+r*cu+u*cv;c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=sc;c.clip_end=200;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);o.location=k;o.rotation_euler=q.to_euler();s.camera=o
    me=bpy.data.meshes.new('f');me.from_pydata([(-99,-99,z0),(99,-99,z0),(99,99,z0),(-99,99,z0)],[],[(0,1,2,3)]);f=bpy.data.objects.new('f',me);f.is_shadow_catcher=True;s.collection.objects.link(f)
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.75
    ctr=Vector(P.mean(0));
    for an,h,e,z in((-55,1.0,1.,.9),(60,.7,.55,.5),(170,1.2,.6,.6)):
        l=bpy.data.lights.new('l','AREA');l.size=sc*z;l.energy=26*sc*sc*e;lo=bpy.data.objects.new('l',l);s.collection.objects.link(lo);t=math.radians(an+az-90) ;lo.location=ctr+Vector((math.cos(t)*sc*1.2,math.sin(t)*sc*1.2,sc*h));lo.rotation_euler=(ctr-lo.location).to_track_quat('-Z','Y').to_euler()
    s.render.engine='CYCLES';s.cycles.samples=spp;s.cycles.use_denoising=True;s.render.film_transparent=True;s.render.resolution_x=x;s.render.resolution_y=y;s.view_settings.view_transform='Standard';s.view_settings.exposure=-.38;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';os.makedirs(R,exist_ok=True);s.render.filepath=f'{R}/tool_{n}.png';bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    L=T if sys.argv[1]=='all' else sys.argv[1].split(',')
    for n in L:
        try:shoot(n,int(sys.argv[2]) if len(sys.argv)>2 else 24);print('ok',n,flush=True)
        except Exception as e:print('FAIL',n,repr(e)[:200],flush=True)
