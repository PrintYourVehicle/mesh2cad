"""Chassis designed for this experiment (it is NOT in the game model): a flat welded ladder frame that sits under the floor, tilted 1.62 deg nose down.
Everything is drawn in the frame's own plane (u=x, v=y, w=height above the frame top) and then placed in the car."""
from cad import *
SL=.0283;AN=float(np.degrees(np.arctan(SL)));C0=241.5            # frame top plane: z = C0 + SL*y
FRP=Plane(origin=(0,0,C0),x_dir=(1,0,0),z_dir=Vector(0,-SL,1).normalized())
F=lambda s:FRP.location*s
def P(u,v,w):q=FRP.from_local_coords(Vector(u,v,w));return (q.X,q.Y,q.Z)
RX=215;RH=40;RW=30;RT=2.5;XT=2.0
def shs(a,b,wx,h,t,up=0):
    """box tube along x or y, top face at height up"""
    (x0,y0),(x1,y1)=a,b;L=float(np.hypot(x1-x0,y1-y0));alongx=abs(x1-x0)>abs(y1-y0);o=(L,wx,h) if alongx else (wx,L,h);i=(L+2,wx-2*t,h-2*t) if alongx else (wx-2*t,L+2,h-2*t)
    return Pos((x0+x1)/2,(y0+y1)/2,up-h/2)*(Box(*o)-Box(*i))
def plate(pts,t,up,holes=()):
    s=extrude(Pos(0,0,up-t)*Face(Wire.make_polygon([Vector(*map(float,p)) for p in pts],close=True)),amount=t)
    for x,y,r in holes:s=s-Pos(x,y,up-t/2)*Cylinder(r,t+2)
    return s
CROSS={'A':-495,'B':-382,'C':-41,'D':180,'E':395}
MOUNT=[(sx*RX,y) for y in(-540,-330,60,330,615) for sx in(-1,1)]          # body mounts M8
SEAT=[(-RX,-120),(RX,-120),(-RX,250),(RX,250)]
members=[]                                                                # (mark, qty, section, cut length, note)
def frame():
    b=[]
    for sx in(-1,1):
        r=shs((sx*RX,-560),(sx*RX,640),RW,RH,RT)
        for x,y in MOUNT+SEAT:
            if x*sx>0:r=r-Pos(x,y,-20)*Cylinder(4.25,60)
        b.append(r)
    for k,y in CROSS.items():b.append(shs((-200,y),(200,y),30,30,XT))
    for sx in(-1,1):
        b.append(shs((sx*230,CROSS['A']),(sx*311,CROSS['A']),30,30,XT))                    # outrigger under the front well
        b.append(Pos(sx*296,CROSS['A'],50)*(Box(30,30,100)-Box(26,26,102)))              # damper tower
        b.append(box(min(sx*281,sx*352),max(sx*281,sx*352),-510,-480,100,104))
        b+=[extrude(Plane.XZ.offset(e)*Face(Wire.make_polygon([Vector(sx*311,100,0),Vector(sx*350,100,0),Vector(sx*350,81,0),Vector(sx*344,76,0),Vector(sx*311,76,0)],close=True)),amount=4,dir=(0,-1,0))-cyl((sx*334,-470,87),(sx*334,-520,87),4.1) for e in(495+10.5,495-14.5)]
    # rear damper post
    b.append(shs((-200,560),(-128,560),30,30,XT));b.append(Pos(-113,560,24)*(Box(30,30,108)-Box(26,26,110)))
    b.append(box(-128,-58,545,575,78,82));b+=[box(-98,-58,545,548,52,78),box(-98,-58,572,575,52,78)]+[box(x-2,x+2,548,572,52,78)-cyl((x-5,560,64),(x+5,560,64),4.1) for x in(-84,-60)]
    # gussets in the corners of cross members A and E
    for y,s in((CROSS['A'],1),(CROSS['E'],-1)):
        for sx in(-1,1):b.append(plate([(sx*200,y+s*15),(sx*140,y+s*15),(sx*200,y+s*75)],3,-27))
    # motor outriggers
    for y in(-200,0):b.append(shs((-230,y),(-440,y),30,30,XT))
    return [F(s) for s in b]
def lug(x,y,w0,w1,wd,t,hole,axis):
    """plate lug with a cross hole; axis 'x' or 'y' is the direction of the bolt"""
    p=Box(t,wd,w1-w0) if axis=='x' else Box(wd,t,w1-w0);s=Pos(x,y,(w0+w1)/2)*p;r=Rot(0,90,0) if axis=='x' else Rot(90,0,0);return s-Pos(x,y,w0+wd/2)*r*Cylinder(hole,t+4)
PW=-48                       # height of the pivots below the frame top
def brackets():
    b=[]
    for y in(CROSS['A'],CROSS['C']):
        for sx in(-1,1):
            for d in(-19,19):b.append(lug(sx*36,y+d,PW-13,-28,26,4,5.1,'y'))
        b.append(box(-52,52,y-21,y+21,-33,-30))
    for sx in(-1,1):
        for d in(-24,24):b.append(lug(sx*RX+d,-5,PW-31,-38,34,5,6.1,'x'))
        b.append(box(sx*RX-28,sx*RX+28,-24,14,-43,-40))
    b.append(plate([(-105,-508),(105,-508),(105,-367),(-105,-367)],4,-30,[(-70,-455,4.2),(70,-455,4.2),(0,-452,18.5),(0,-437,18.5),(-70,-382,4.2),(70,-382,4.2)]) - box(-60,60,-520,-473,-40,-25))
    return [F(s) for s in b]
def motor_plate():
    s=box(-450,-297,-228,28,0,5)
    for y in(-170,-100,-30):
        for x in(-405,-345):s=s-(Pos(x,y,2.5)*(SlotOverall(46,9).face() if 0 else Box(1,1,1))) if 0 else s-(Pos(x,y,2.5)*Box(36,8.5,8))
    for x in(-437,-309):
        for y in(-200,0):s=s-Pos(x,y,2.5)*Cylinder(4.2,10)
    return F(s)
# ------------ running gear, hard points in car coordinates ------------
TR,TWID=127,80;WF=(449,-480,TR);WR=(0,564,TR)
def pivotF(sx,k):return P(sx*36,CROSS[k],PW)
KPB=lambda sx:(sx*384,-480,104);KPT=lambda sx:(sx*376,-480,176)
def front_arm(sx):
    o=(sx*352,-480,112);s=None
    for k in('A','C'):
        p=pivotF(sx,k);v=np.array(o)-p;q=np.array(p)+v*(13/np.linalg.norm(v));q0=np.array(p)+[sx*11,0,-1.6];t=cyl(q,o,11,8.5) if k=='A' else tube([q0,(sx*112,p[1],p[2]-12),o],11,8.5,45);s=t if s is None else s+t;d=np.array(P(0,1,0))-P(0,0,0);s=s+cyl(np.array(p)-d*16,np.array(p)+d*16,13)
    s=s+cyl((sx*350,-480,86),(sx*356,-480,196),0.1) if 0 else s
    s=s+cyl((sx*362,-480,92),(sx*358,-480,186),15)                                   # kingpin tube
    s=s+box(min(sx*309,sx*349),max(sx*309,sx*349),-509,-479,117,148.5)-box(min(sx*300,sx*333.6),max(sx*300,sx*333.6),-503.8,-484.2,129.6,170)                 # damper foot
    s=s-cyl((sx*322,-520,140),(sx*322,-470,140),4.1)-cyl((sx*362.2,-480,88),(sx*357.8,-480,190),10)
    for k in('A','C'):p=pivotF(sx,k);d=np.array(P(0,1,0))-P(0,0,0);s=s-cyl(np.array(p)-d*18,np.array(p)+d*18,8)
    return big(s)
def knuckle(sx):
    s=cyl((sx*362.8,-480,74),(sx*357.3,-480,202),10)-cyl((sx*362.8,-480,60),(sx*357.3,-480,210),4.1)
    a=box(min(sx*352,sx*384),max(sx*352,sx*384),-496,-464,74,90)+box(min(sx*347,sx*384),max(sx*347,sx*384),-496,-464,188,202)+box(min(sx*379,sx*391),max(sx*379,sx*391),-500,-460,74,202)
    a=a-cyl((sx*362.8,-480,60),(sx*357.3,-480,215),4.1);s=s+a
    s=s+cyl((sx*389,-480,TR),(sx*486,-480,TR),10)                                    # stub axle
    s=s+cyl((sx*389,-480,TR),(sx*404,-480,TR),46)                                    # brake back plate seat
    s=s+box(min(sx*379,sx*391),max(sx*379,sx*391),-470,-386,147,156.5)+(box(min(sx*350,sx*391),max(sx*350,sx*391),-408,-386,147,156.5)-cyl((sx*360,-397,130),(sx*360,-397,170),4.1))   # steering arm
    return big(s)
def coil(a,b,R,r,n):
    a,b=np.array(a,float),np.array(b,float);L=float(np.linalg.norm(b-a));h=Helix(pitch=L/n,height=L,radius=R);pl=Plane(origin=h@0,z_dir=h%0);s=sweep(pl*Circle(r),path=h)
    v=Vector(*(b-a));return Plane(origin=Vector(*a),z_dir=v.normalized()).location*s
def damper(a,b,axis,Ro=18):
    a,b=np.array(a,float),np.array(b,float);u=(b-a)/np.linalg.norm(b-a);L=np.linalg.norm(b-a);ax=np.array(axis,float);s=cyl(a+u*8,a+u*(.62*L),11)+cyl(a+u*(.5*L),b-u*8,5)+cyl(a+u*14,a+u*17,Ro)+cyl(b-u*17,b-u*14,Ro)
    for e in(a,b):s=s+cyl(e-ax*9,e+ax*9,10)-cyl(e-ax*12,e+ax*12,4.1)
    return s,coil(a+u*18.8,b-u*18.8,Ro-4,1.7,7)
def swing_arm():
    A=[np.array(P(sx*RX,-5,PW-14)) for sx in(1,-1)];s=None;m=(-72,430,150);
    L=tube([A[0]+[0,14,0],(200,40,A[0][2]-6),(-52,330,163),(-58,430,148),(-58,556,TR)],12,9.5,40);R=tube([A[1]+[0,14,0],(-205,60,A[1][2]-8),(-90,345,162),(-86,430,148),(-86,556,TR)],12,9.5,40)
    s=L+R
    for p in A:s=s+cyl(p-[20,0,0],p+[20,0,0],15)
    s=s+cyl((-205,564,TR),(-48,564,TR),24)+cyl((-52,564,TR),(-45,564,TR),46)+box(-100,-46,415,425,136,162)                 # hub tube, cross tie
    s=s+(box(-87,-57,566,593,TR+8,TR+41)-box(-81.8,-62.2,555,600,TR+22,TR+60))-cyl((-95,579,TR+33),(-50,579,TR+33),4.1)        # damper foot
    for p in A:s=s-cyl(p-[24,0,0],p+[24,0,0],10)
    s=s-cyl((-210,564,TR),(-40,564,TR),16)-cyl((-206,564,TR),(-196,564,TR),18.5)-cyl((-54,564,TR),(-44,564,TR),18.5);return big(s)
def wheel(c,side,front=True):
    """built round the origin with the axle along +x = outside, then placed"""
    X=(1,0,0);o=(0,0,0);pr=[(66,-38),(75,-38),(75,-33),(65,-30),(63.5,-10),(63.5,10),(65,30),(75,33),(75,38),(66,38),(62,31),(60.5,10),(60.5,-10),(62,-31)]
    rim_o=rev([(75,38),(75,33.5),(65,30),(63.5,12),(63.5,0),(30,0),(30,4),(60.5,4),(60.5,14),(62,31),(70,38)],o,X)
    rim_i=rev([(75,-38),(75,-33.5),(65,-30),(63.5,-12),(63.5,0),(30,0),(30,-4),(60.5,-4),(60.5,-14),(62,-31),(70,-38)],o,X)
    ty=rev([(75.3,33),(75.3,36.5),(86,39.5),(104,40),(117,37),(124,28),(126.6,12),(127,0),(126.6,-12),(124,-28),(117,-37),(104,-40),(86,-39.5),(75.3,-36.5),(75.3,-33),(65.4,-30),(65.4,-26),(84,-34),(104,-34.5),(114,-31),(118,-20),(119,0),(118,20),(114,31),(104,34.5),(84,34),(65.4,26),(65.4,30)],o,X)
    for h in(-18,-6,6,18):ty=ty-rev([(123,h-1.6),(130,h-1.6),(130,h+1.6),(123,h+1.6)],o,X)
    n=8;hub=rev([(21,-34),(29.5,-34),(29.5,-4.3),(52,-4.3),(52,-12),(33,-14),(33,-37),(10.2,-37),(10.2,-34)],o,X) if 0 else rev([(0.0,0),(1,0),(1,1),(0,1)],o,X)
    hub=rev([(16,-40),(29.5,-40),(29.5,6),(26,30),(16,30)],o,X)+rev([(29,-12),(56,-12),(56,-4.4),(29,-4.4)],o,X);hub=hub-rev([(0.1,-41),(21,-41),(21,-28),(0.1,-28)],o,X)-rev([(0.1,31),(21,31),(21,18),(0.1,18)],o,X)
    cap=rev([(30,4.4),(33,4.4),(33,22),(29,34),(20,40),(8,42.5),(0,43),(0,40.5),(8,40),(18.5,37.6),(27,32),(30,21)],o,X);nuts=[]
    for i in range(n):
        a=2*np.pi*i/n+.2;y,z=46*np.cos(a),46*np.sin(a)
        for q in('o','i','h'):
            c_=cyl((-18,y,z),(14,y,z),3.2);rim_o=rim_o-c_ if q=='o' else rim_o;rim_i=rim_i-c_ if q=='i' else rim_i;hub=hub-c_ if q=='h' else hub
        nuts.append(cyl((-22,y,z),(12,y,z),3)+Plane(origin=(4.4,y,z),z_dir=X).location*extrude(RegularPolygon(5.8,6),amount=5)+Plane(origin=(-20.6,y,z),z_dir=X).location*extrude(RegularPolygon(5.8,6),amount=4))
    a=.2+np.pi/8;y,z=52*np.cos(a),52*np.sin(a);valve=cyl((.4,y,z),(26,y,z),3.5)+cyl((26,y,z),(31,y,z),4.5)
    rim_o=rim_o-cyl((-10,y,z),(10,y,z),4.6);parts=dict(tyre=ty,rim_outer=rim_o,rim_inner=rim_i,hub=hub,hubcap=cap,bolts=Compound(children=nuts),valve=valve)
    drum=rev([(30,-12.2),(56,-12.2),(56,-38),(51,-38),(51,-16.2),(30,-16.2)],o,X)
    for i in range(n):a=2*np.pi*i/n+.2;drum=drum-cyl((-18,46*np.cos(a),46*np.sin(a)),(-10,46*np.cos(a),46*np.sin(a)),3.2)
    sh=rev([(43,-36),(50.4,-36),(50.4,-23),(43,-23)],o,X);sh=sh-box(-40,-10,-5,5,-60,60);bp=rev([(10.5,-44),(56,-44),(58,-40),(53,-41.5),(10.5,-41.5)],o,X)+box(-50,-41.5,48,66,-6,6)
    parts['brake_drum']=drum;parts['brake_shoes_plate']=Compound(children=bodies(sh)+bodies(bp))
    L=Location(tuple(map(float,c)));R=Rot(0,0,180) if side<0 else Rot(0,0,0)
    return {k:L*(R*v) for k,v in parts.items()}
if __name__=='__main__':
    which=sys.argv[1:]
    if 'frame' in which:
        save('chassis_frame',Compound(children=frame()),'chassis','frame paint','metal',note='welded: 40x30x2.5 rails, 30x30x2 cross members');save('chassis_brackets',Compound(children=brackets()),'chassis','frame paint','metal',note='4 and 5 mm plate, welded on');save('motor_plate',motor_plate(),'chassis','frame paint','metal',note='blank with slots: drill for your own motor')
    if 'front' in which:
        for sx,n in((1,'left'),(-1,'right')):
            save(f'front_arm_{n}',front_arm(sx),'suspension','frame paint','metal',note='22x2.5 tube, bushes 16 mm');save(f'front_knuckle_{n}',knuckle(sx),'suspension','bare steel','metal',note='20 mm stub axle')
            top=P(sx*334,-495,87);d,c=damper((sx*322,-494,140),top,(0,1,0));save(f'front_damper_{n}',d,'suspension','dark metal','buy',buy='minibike coil damper, 190 mm between eyes, 8 mm bolts');save(f'front_spring_{n}',c,'suspension','spring red','buy',buy='comes with the damper')
    if 'rear' in which:
        save('rear_swing_arm',swing_arm(),'suspension','frame paint','metal',note='24x2.5 tube');top=P(-72,560,64);d,c=damper((-72,579,TR+33),(-72,560,top[2]),(1,0,0));save('rear_damper',d,'suspension','dark metal','buy',buy='minibike coil damper, about 160 mm between eyes');save('rear_spring',c,'suspension','spring red','buy',buy='comes with the damper')
        ax=cyl((-300,564,TR),(38,564,TR),10);sp=rev([(18,-3),(66,-3),(66,3),(18,3)],(-280,564,TR),(1,0,0))
        for i in range(36):a=2*np.pi*i/36;sp=sp-cyl((-286,564+68*np.cos(a),TR+68*np.sin(a)),(-274,564+68*np.cos(a),TR+68*np.sin(a)),3.4)
        save('rear_axle',ax,'suspension','bare steel','metal',note='20 mm bright bar with keyway');save('rear_sprocket',sp,'suspension','bare steel','buy',buy='sprocket, about 135 mm outside: 54 teeth T8F (electric) or 32 teeth 420 (petrol)')
        cb=rev([(18,-6),(22,-6),(22,6),(18,6)],(-280,564,TR),(1,0,0))
    if 'wheels' in which:
        for n,c,s in(('front_left',WF,1),('front_right',(-WF[0],WF[1],WF[2]),-1),('rear',WR,1)):
            for k,v in wheel(c,s).items():
                save(f'wheel_{n}_{k}',v,'wheels',dict(tyre='tyre',rim_outer='rim paint',rim_inner='rim paint',hub='bare steel',hubcap='chrome',bolts='bare steel',valve='rubber',brake_drum='dark metal',brake_shoes_plate='dark metal')[k],dict(tyre='buy',rim_outer='metal',rim_inner='metal',hub='metal',hubcap='print',bolts='buy',valve='buy',brake_drum='buy',brake_shoes_plate='buy')[k],buy=dict(tyre='3.00-5 (10 x 3 inch) pneumatic tyre and tube',bolts='M6 x 25, grade 8.8, 8 per wheel',valve='part of the tube',brake_drum='100 mm minibike / pocket-bike drum brake, cable operated',brake_shoes_plate='comes with the drum brake').get(k,''))
