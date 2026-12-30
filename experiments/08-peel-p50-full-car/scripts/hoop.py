"""Steel hoop that carries the pedals. It bolts to the frame through the floor, on the two front body mounts of each rail."""
from cad import *
Y0,ZT=-467.5,445.5;SL=(240.6-234.)/210;FT=6
def zf(y):return 234.+(y+540)*SL+2.3                     # underside of the foot, 2 mm rubber below it
def tri(a,b,c,x,t=4):return extrude(Plane.YZ.offset(x-t/2)*make_face(Polyline(a,b,c,close=True)),amount=t)
def hoop():
    bar=box(-227.5,227.5,Y0-12.5,Y0+12.5,ZT-25,ZT)-box(-228,228,Y0-10.5,Y0+10.5,ZT-23,ZT-2);s=bar
    for x in(-215,215):
        up=box(x-12.5,x+12.5,Y0-12.5,Y0+12.5,200,ZT-25)-box(x-10.5,x+10.5,Y0-10.5,Y0+10.5,199,ZT-24)
        ft=extrude(Plane.YZ.offset(x-20)*make_face(Polyline((-558,zf(-558)),(-312,zf(-312)),(-312,zf(-312)+FT),(-558,zf(-558)+FT),close=True)),amount=40)
        cut=extrude(Plane.YZ.offset(x-30)*make_face(Polyline((-600,zf(-600)+FT),(-300,zf(-300)+FT),(-300,100),(-600,100),close=True)),amount=60)
        ft=ft-cyl((x,-540,200),(x,-540,300),4.5)-cyl((x,-330,200),(x,-330,300),4.5)
        a,b=Y0-12.5,Y0+12.5;t=lambda y:zf(y)+FT-.3
        s=s+(up-cut)+ft+tri((a+.3,t(a)),(a-45,t(a-45)),(a+.3,t(a)+70),x)+tri((b-.3,t(b)),(b+70,t(b+70)),(b-.3,t(b)+70),x)
    return s
if __name__=='__main__':
    s=hoop();print(len(s.solids()),s.is_valid);save('pedal_hoop',s if len(s.solids())>1 else big(s),'controls','frame paint','metal',note='25x25x2 tube, 40x6 feet, 4 mm gussets, welded; bolts through the floor to the rails on the two front mounts of each side')
    m=load('floor_mat')
    for x in(-215,215):m=m-box(x-22,x+22,-345,-308,200,300)
    J=json.load(open(PARTS+'/floor_mat.json'));print('mat',len(m.solids()));save('floor_mat',big(m),J['group'],J['mat'],J['how'],note=J['note'])
