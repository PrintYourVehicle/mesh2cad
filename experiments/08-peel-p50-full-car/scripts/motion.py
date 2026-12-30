"""Wheels at steering lock and at full bump and droop, against everything that does not move with them."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from clash import *
import trimesh.transformations as TT, glob
R=loadall();V=lambda *a:np.array(a,float)
def T(m,a):return m.transform(a[:3].tolist())
def rep(tag,mv,still):
    out=[]
    for a in mv:
        A=np.array(mv[a].bounding_box())
        for b in still:
            i=mv[a]^R[b];v=i.volume()
            if v>60 and 2*v/i.surface_area()>.25:out.append((round(v),a,b,round(2*v/i.surface_area(),1),np.round(i.bounding_box()).tolist()))
    print(tag,'clear' if not out else '');[print('   ',o) for o in sorted(out,reverse=True)[:8]]
FL=[n for n in R if n.startswith('wheel_front_left')]+['front_knuckle_left'];ARM=['front_arm_left'];still=[n for n in R if n.startswith(('body','belt','chassis','motor','steering_rack','bumper','front_damper_left','front_spring_left','front_arm_left','door_outer'))]
fr=[n for n in still if not n.startswith(('front_','steering'))]
def bump(d):
    a=V(36,-41,192);b=V(36,-495,180);ax=(b-a)/np.linalg.norm(b-a);return TT.rotation_matrix(np.arcsin(d/413.)*(-1),ax,a)
for d in map(float,(sys.argv[1:] or ["0","25","-25"])):
    B=bump(d);z=(B@np.r_[449,-480,127,1])[2]-127;tag='wheel moves %+.0f mm'%z
    for ang in(-30,-22,0,22,30):
        S=TT.rotation_matrix(np.radians(ang),V(357.3,-480,202)-V(362.8,-480,74),V(360,-480,138));mv={n:T(R[n],B@S) for n in FL}
        if ang==0:mv.update({n:T(R[n],B) for n in ARM})
        rep(f'front left, {tag}, steer {ang:+d}',mv,fr if d else still if ang else fr)
RR=[n for n in R if n.startswith('wheel_rear')]+['rear_swing_arm','rear_axle','rear_sprocket'];st=[n for n in R if n.startswith(('body','belt','chassis','motor','bumper','seat','floor'))]
for d in(25,-25):
    B=TT.rotation_matrix(np.arcsin(d/569.),(1,0,0),V(0,-5,180));rep('rear %+d'%d,{n:T(R[n],B) for n in RR},st)
