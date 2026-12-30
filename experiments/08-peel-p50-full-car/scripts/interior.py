"""Seat, steering, pedals, levers, shelf. Shapes follow the game model; the game's own extras (roll cage, gauges, wiring, plates) are left out."""
from cad import *
import chassis as CH
D=np.array([0,376.,523.]);D/=np.linalg.norm(D);B0=np.array([0,-455.,178.]);WC=B0+D*(np.linalg.norm([376,523])+62)      # column line, wheel centre
def seat():
    fr=None
    for x in(-164,229):
        t=tube([(x,300,272),(x,-168,260),(x,-168,372),(x,12,368),(x,303,303),(x,470,838)],8,6.5,44);fr=t if fr is None else fr+t
    for a in((-168,316),(480-13,836),(-60,263.5)):fr=fr+cyl((-164,a[0],a[1]),(229,a[0],a[1]),7)
    for x in(-164,229):fr=fr+cyl((x,296,265),(x,296,308),7)
    for y in(-120,250):
        z={-120:244.5,250:259.1}[y];fr=fr+(box(-233,240,y-18,y+18,z,z+5)+0 if 0 else box(-233,240,y-18,y+18,z,z+5+ (260+(y+168)*.0256-z-5)*0))
        for x in(-164,229):zt=260+(y+168)*.0256;fr=fr+box(x-6,x+6,y-14,y+14,z,zt)
        for x in(-215,215):fr=fr-Pos(x,y,z)*Cylinder(4.5,40)
    save('seat_frame',big(fr),'interior','frame paint','metal',note='16x1.5 tube, bent and welded; bolts through the floor into the rails')
    base=[(-133,380),(-133,392),(-126,397),(-105,400),(0,396),(60,387),(140,370),(220,352),(286,336),(286,314),(220,331),(140,349),(60,367),(0,376.5),(-105,381)]
    back=[(311,322),(320,404),(340,480),(372,586),(400,672),(426,752),(450,826),(462,866),(468,875),(474,872),(474,858),(462,826),(438,750),(411,668),(384,582),(356,488),(334,404),(322,322)]
    def cushion(p,seams,nm):
        s=extrude(SIDE.offset(-184)*Face(Wire.make_polygon([Vector(float(a),float(b),0) for a,b in p],close=True)),amount=433,dir=(1,0,0));s=fil(s,s.edges().filter_by(lambda e:abs((e%.5).X)<.1),5)
        for (y,z) in seams:s=s-cyl((-190,y,z),(255,y,z),3.4)
        for x in(-164,229):s=s-tube([(x,300,272),(x,-168,260),(x,-168,372),(x,12,368),(x,303,303),(x,470,838)],8.4,0,44)
        s=s-cyl((-172,467,836),(237,467,836),7.4)-cyl((-172,316,263.5),(237,316,263.5),1);save(nm,big(s),'interior','red vinyl','soft',note='foam 12-20 mm on 6 mm plywood, vinyl cover with stitched pleats; can also be printed')
    cushion(base,[(-60,400),(20,395.5),(100,380),(180,362)],'seat_base_cushion');cushion(back,[(330,440),(352,515),(378,602),(405,687),(431,767)],'seat_back_cushion')
def steering():
    c=WC;t=rev([(168+13*np.cos(a),13*np.sin(a)) for a in np.linspace(0,2*np.pi,24,endpoint=False)],c,D);pl=Plane(origin=Vector(*c),x_dir=(1,0,0),z_dir=Vector(*D));q=lambda u,v,w:tuple(pl.from_local_coords(Vector(u,v,w)))
    hub=rev([(0,-34),(24,-34),(28,-20),(28,-8),(20,2),(0,2)],q(0,0,0),D);w=t+hub
    for a in(90,210,330):
        a=np.radians(a);k=lambda r,h:q(r*np.cos(a),r*np.sin(a),h);w=w+tube([k(16,-18),k(90,-12),k(166,-1)],7,bend=60)
    w=w-rev([(0,-40),(9,-40),(9,-6),(0,-6)],c,D);save('steering_wheel',big(w),'interior','cream','print',note='print in PETG round a 10 mm steel ring, or buy a 360 mm wheel');save('steering_wheel_cap',rev([(0,2.2),(19,2.2),(18,6),(10,9),(0,10)],c,D),'interior','black plastic')
    top=c+(-D)*8;save('steering_column',cyl(B0+D*16,top,8.9),'steering','bare steel','metal',note='18 mm bar or 20x2 tube, one weld-free length with splined or cross-bolted ends');u=B0+D*430
    a=B0+D*150;z1=float(a[2])
    p=np.array([[-105,-405],[105,-405],[24,-150],[-24,-150]]);br=extrude(Pos(0,0,640)*Face(Wire.make_polygon([Vector(float(i),float(j),0) for i,j in p],close=True)),amount=4);yc=lambda z:B0[1]+(z-B0[2])*D[1]/D[2]
    m=B0+D*((642-178)/D[2]);tb=cyl(m-D*34,m+D*34,15);br=br+tb+box(-105,105,-409,-403,612,644);br=(br&skin(6.5)) if 0 else br&skin(4);br=br-cyl(m-D*40,m+D*40,11);save('steering_column_brace',big(br,.3),'steering','frame paint','metal',note='4 mm plate and tube; bolts to the scuttle, with a bronze bush');save('steering_column_bush',cyl(m-D*32,m+D*32,10.9,9.05),'steering','brass','buy',buy='18/22 mm bush')
    rk=cyl((-150,-455,178),(150,-455,178),15)+cyl(B0-D*17,B0+D*32,17)+box(-86,-54,-485 if 0 else -473,-437,178,193.8)+box(54,86,-473,-437,178,193.8)
    rk=rk-cyl((-151,-455,178),(151,-455,178),8)-cyl(B0-D*5,B0+D*40,9.2);save('steering_rack',big(rk),'steering','dark metal','buy',buy='go-kart / buggy rack, 300 mm body, about 90 mm travel');save('steering_rack_bar',cyl((-196,-455,178),(196,-455,178),7.9),'steering','bare steel','buy',buy='part of the rack')
    for sx,n in((1,'left'),(-1,'right')):
        bo=[(8.2,0)]
        for i in range(6):z=6+i*7.5;bo+=[(20-i*.7,z+2),(13.5,z+5.7)]
        bo+=[(8.2,50),(8.2,47)] if 0 else [(9.6,51)];inn=[(r-1.6 if r>9.7 else r,z) for r,z in bo[1:-1]][::-1]
        prof=[(15.2,0),(16.8,0)]+bo[1:-1]+[(9.8,51),(8.2,51)]+inn;save(f'steering_boot_{n}',rev(prof,(sx*151,-455,178),(sx,0,0)),'steering','rubber','print',note='print in TPU or buy with the rack')
        a,b=np.array([sx*206,-455,178.]),np.array([sx*360,-397,167.]);v=(b-a)/np.linalg.norm(b-a);r=cyl(a,b-v*4,6)+ball(a,10)+ball(b,10)+cyl(b-[0,0,11],b+[0,0,12],4) if 0 else cyl(a,b,6)+ball(a,10)+ball(b,10)
        r=r+cyl(b,b-[0,0,22],4);save(f'tie_rod_{n}',r,'steering','bare steel','buy',buy='M8 rod ends on 12 mm bar, 170 mm between centres, left- and right-hand thread')
def shelf():
    z=446;s=skin(6.5)&box(-520,520,-660,-372,z,z+4);l=skin(6.5)&box(-520,520,-376,-372,z,z+58);s=s+l
    s=s-(cut_door());s=s-box(-150,150,-377,-371,z+30,z+80);s=s-cyl((365,-700,452),(365,-560,452),17)-cyl((-365,-700,452),(-365,-560,452),17);save('parcel_shelf',big(s),'interior','trim card','sheet',note='4 mm plywood or ABS')
def cut_door():
    from body import cut_dr;return cut_dr(-14)
def pedals():
    z0=433
    for n,x in(('throttle',-177),('brake',-81),('clutch',120)):
        s=tube([(x,-440,z0),(x,-452,395),(x,-418,344)],5.5,bend=26)+cyl((x-14,-440,z0),(x+14,-440,z0),9);pl=Plane(origin=(x,-411,341),x_dir=(1,0,0),z_dir=Vector(0,.78,.62));pad=extrude(pl*RectangleRounded(44,40,7),amount=7);pad=fil(pad,pad.edges().group_by(Axis.Z)[-1],1.5)
        for k in(-12,-4,4,12):pad=pad-pl.location*Pos(0,k,7)*Box(36,2.4,2.4)
        s=s+pad-cyl((x-20,-440,z0),(x+20,-440,z0),5);save(f'pedal_{n}',big(s),'controls','black metal','metal',note='11 mm bar, welded; the pad can be printed in TPU')
    s=cyl((-205,-440,z0),(146,-440,z0),4.95)
    for x in(-200,-142,-46,84,142):s=s+box(x-2,x+2,-455,-425,422,445.5)
    save('pedal_shaft_and_hangers',big(s),'controls','frame paint','metal',note='10 mm bar in 4 mm hangers, hangers welded to the front hoop (pedal_hoop)')
def levers():
    m=B0+D*300;k=np.array([151,-218,653.]);a=m+np.array([18,0,0]);s=tube([a,(80,a[1]-4,a[2]+18),(120,-232,640),k],4.5,bend=30)+cyl(m-D*14,m+D*14,18)-cyl(m-D*20,m+D*20,9.1);save('gear_lever',big(s),'controls','chrome','metal',note='clamps to the column; on an electric build it is the forward / reverse switch');save('gear_knob',ball(k,17)-cyl(np.array([120,-232,640.]),k+(k-[120,-232,640])*.12,4.65),'controls','red knob')
    p0,p1=np.array([274,300,300.]),np.array([274,150,318.]);h=tube([(274,318,296),(274,150,322),(274,62,322)],8,bend=80)+cyl((264,318,296),(284,318,296),14)-cyl((260,318,296),(290,318,296),5);save('handbrake_lever',big(h),'controls','black metal','metal',note='works the rear brake cable');save('handbrake_grip',cyl((274,58,322),(274,140,322),13,8.1)+cyl((274,54,322),(274,58,322),13),'controls','black plastic',note='TPU')
    q=extrude(SIDE.offset(254)*Face(Wire.make_polygon([Vector(*v) for v in((262,267),(345,270),(345,300),(318,322),(290,316))],close=True)),amount=5);
    for i in range(8):q=q-cyl((250,300+4*i,318.5+ .2*i),(262,300+4*i,318.5+.2*i),1.4) if 0 else q
    q=q+box(254,284,262,345,264,268.5);q=q-cyl((250,318,296),(262,318,296),5)-cyl((272,275,260),(272,275,272),3)-cyl((272,335,260),(272,335,272),3);save('handbrake_quadrant',big(q),'controls','bare steel','metal',note='5 mm plate')
    sw=box(-140,-50,-408,-372,506,530) if 0 else box(-139,-51,-371.6,-346,452,500);sw=fil(sw,sw.edges().filter_by(Axis.Y),5)-box(-135,-55,-372,-350,456,496)
    for x in(-120,-95,-70):sw=sw-cyl((x,-352,478),(x,-340,478),6)
    save('switch_box',big(sw),'controls','black plastic',note='lights, wiper or horn, main switch');t=[]
    for x in(-120,-95,-70):t+=[cyl((x,-362,478),(x,-343,478),5.6)+cyl((x,-343,478),(x,-332,482),2.4)+ball((x,-332,482),3.2)]
    save('toggle_switches',Compound(children=[big(i) for i in t]),'controls','chrome','buy',buy='12 mm toggle switches, 12 V 10 A, three off')
def soft():
    F_=lambda x,y:float(np.interp(y,[-640,-560,0,600,700],[229,232,242,270,276])+4)
    m=[(-190,-355),(190,-355),(190,405),(-190,405)];z=lambda y:F_(0,y)
    pts=[];s=(skin(4)-skin(6.5))&box(-262,262,-340,405,200,300);s=s-extrude(Pos(0,0,100)*Face(Wire.make_polygon([Vector(*map(float,p)) for p in[(-176,-366),(176,-366),(176,-283),(59,-109),(-59,-109),(-176,-283)]],close=True)),amount=300)
    for x,y in CH.SEAT+CH.MOUNT:s=s-Pos(x,y,250)*Cylinder(16,100)
    for y in(-120,250):s=s-box(-240,245,y-20,y+20,200,300)
    s=s-box(-300,-255,-300,120,200,400);s=Pos(0,0,.25)*s;save('floor_mat',Compound(children=[b for b in bodies(s) if b.bounding_box().diagonal>120]),'interior','black rubber','soft',note='2.5 mm ribbed rubber mat')
if __name__=='__main__':
    for a in sys.argv[1:]:globals()[a]()
