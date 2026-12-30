"""Chassis plans: A3 PDF at true scale plus one DXF per sheet at 1:1. Lines come from hidden-line views of the CAD, dimensions from the same numbers that built it."""
import warnings;warnings.filterwarnings('ignore')
from cad import *
import chassis as C,ezdxf,matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
plt.rcParams.update({'font.family':'DejaVu Sans','pdf.fonttype':42})
INK='#16202b';HID='#9aa7b2';DIM='#b3261e';CEN='#1f6fb2'
WARN='Design by PYV. Have welds, brakes and steering inspected before driving, see the Build Guide, section 12.'
PD=OUT+'/plans';PG=[];TOT=10
class Sheet:
    def __init__(s,n,title,sub):
        s.n=n;s.title=title;s.f=plt.figure(figsize=(420/25.4,297/25.4));s.a=s.f.add_axes([0,0,1,1]);s.a.set_xlim(0,420);s.a.set_ylim(0,297);s.a.axis('off');s.d=ezdxf.new('R2010',setup=True);s.d.units=4;s.m=s.d.modelspace()
        for k,c in(('VISIBLE',7),('HIDDEN',8),('DIM',1),('CENTRE',5),('TEXT',7)):s.d.layers.add(k,color=c)
        s.a.add_patch(plt.Rectangle((8,8),404,281,fill=False,lw=.9,ec=INK));s.a.plot([8,412],[22,22],color=INK,lw=.9);s.T(12,16.9,f'PEEL P50 1:1   {title}',9.5,w='bold');s.T(12,11.4,sub+'   All dimensions in mm.',6.6);s.T(408,16.9,f'Sheet {n} of {TOT}',8,'right');s.T(408,11.4,WARN,6.6,'right',c=DIM);s.dx=0
    def T(s,x,y,t,h=6.5,ha='left',w='normal',c=INK,va='baseline',rot=0,box=False):s.a.text(x,y,t,fontsize=h,ha=ha,va=va,color=c,fontweight=w,rotation=rot,bbox=dict(fc='white',ec='none',pad=.6) if box else None)
    def view(s,ox,oy,sc,name,at=None):s.o=(ox,oy);s.s=sc;s.dx+=0;s.T(*(at or (ox,oy)),name,7.5,w='bold');return s
    def p(s,q):return s.o[0]+q[0]*s.s,s.o[1]+q[1]*s.s
    def D_(s,q):return (q[0]+s.off[0],q[1]+s.off[1])
    off=(0,0)
    def line(s,pts,k='VISIBLE'):
        q=np.array([s.p(x) for x in pts]);st=dict(VISIBLE=(INK,.75,'-'),HIDDEN=(HID,.4,(0,(5,3))),DIM=(DIM,.4,'-'),CENTRE=(CEN,.4,(0,(9,2,2,2))))[k];s.a.plot(q[:,0],q[:,1],color=st[0],lw=st[1],ls=st[2],solid_capstyle='round')
        if len(pts)==2:s.m.add_line(s.D_(pts[0]),s.D_(pts[1]),dxfattribs=dict(layer=k))
        else:s.m.add_lwpolyline([s.D_(x) for x in pts],dxfattribs=dict(layer=k))
    def hlr(s,shape,frm,up,at=(0,0,0),hid=True,as_=None):
        v,h=FTOP if shape is fr and tuple(frm)==(0,0,1) else shape.project_to_viewport(tuple(np.array(at,float)+np.array(frm,float)*8000),up,at)
        for es,k in((h,'HIDDEN'),(v,'VISIBLE')):
            if k=='HIDDEN' and not hid:continue
            for e in es:
                try:n=2 if e.geom_type==GeomType.LINE else 25;s.line([tuple(e@t)[:2] for t in np.linspace(0,1,n)],as_ or k)
                except Exception:pass
    def dim(s,a,b,off,t=None,horiz=None):
        """linear dimension; horiz True/False/None (aligned); off in paper mm"""
        a,b=np.array(a,float),np.array(b,float);A,B=np.array(s.p(a)),np.array(s.p(b))
        if horiz is True:y=(max if off>0 else min)(A[1],B[1])+off;P,Q=np.array([A[0],y]),np.array([B[0],y]);L=abs(a[0]-b[0])
        elif horiz is False:x=(max if off>0 else min)(A[0],B[0])+off;P,Q=np.array([x,A[1]]),np.array([x,B[1]]);L=abs(a[1]-b[1])
        else:u=(B-A)/np.linalg.norm(B-A);n=np.array([-u[1],u[0]])*off;P,Q=A+n,B+n;L=np.linalg.norm(a-b)
        for i,j in((A,P),(B,Q)):
            w=j-i;l=np.linalg.norm(w)
            if l>1.5:s.a.plot([i[0]+w[0]/l*1,j[0]+w[0]/l],[i[1]+w[1]/l*1,j[1]+w[1]/l],color=DIM,lw=.35)
        s.a.annotate('',P,Q,arrowprops=dict(arrowstyle='<|-|>',color=DIM,lw=.45,shrinkA=0,shrinkB=0,mutation_scale=5))
        r=np.degrees(np.arctan2(Q[1]-P[1],Q[0]-P[0]));r=r-180 if r>90 else r+180 if r<=-90 else r;m=(P+Q)/2;tt=t or f'{L:.0f}' if abs(L-round(L))<.06 else t or f'{L:.1f}';short=np.linalg.norm(Q-P)<9
        u=(Q-P)/max(np.linalg.norm(Q-P),1e-6);m=m+(u*(np.linalg.norm(Q-P)/2+5) if short else 0);s.a.text(*m,tt,fontsize=6.2,color=DIM,ha='center',va='center',rotation=r,bbox=dict(fc='white',ec='none',pad=.5))
        inv=lambda q:((q[0]-s.o[0])/s.s+s.off[0],(q[1]-s.o[1])/s.s+s.off[1])
        try:
            d=s.m.add_linear_dim(base=inv(P),p1=s.D_(a),p2=s.D_(b),angle=0 if horiz is True else 90 if horiz is False else float(np.degrees(np.arctan2(b[1]-a[1],b[0]-a[0]))),override=dict(dimtxt=9,dimasz=7,dimexe=3,dimexo=2,dimtad=1),dxfattribs=dict(layer='DIM'));d.render()
        except Exception:pass
    def hole(s,x,y,r,t=None,dx=5,dy=5):
        a=np.linspace(0,2*np.pi,30);X,Y=s.p((x,y));s.a.plot(X+r*s.s*np.cos(a),Y+r*s.s*np.sin(a),color=INK,lw=.6);k=r*1.6;s.line([(x-k,y),(x+k,y)],'CENTRE');s.line([(x,y-k),(x,y+k)],'CENTRE');s.m.add_circle(s.D_((x,y)),r,dxfattribs=dict(layer='VISIBLE'))
        if t:s.note((x,y),t,dx,dy)
    def note(s,p,t,dx=6,dy=6):
        X,Y=s.p(p);s.a.annotate(t,(X,Y),(X+dx,Y+dy),fontsize=6,color=INK,ha='left' if dx>=0 else 'right',va='center',arrowprops=dict(arrowstyle='-|>',color=INK,lw=.4,mutation_scale=5,shrinkA=0,shrinkB=0),bbox=dict(fc='white',ec='none',pad=.4))
    def table(s,x,y,cols,rows,w,h=5.2,fs=6.2):
        X=np.r_[0,np.cumsum(w)]+x
        for i,r in enumerate([cols]+rows):
            yy=y-i*h
            if i==0:s.a.add_patch(plt.Rectangle((x,yy-h*.3),sum(w),h,fc='#e6ecf1',ec='none'))
            for j,c in enumerate(r):s.T(X[j]+1.2,yy+h*.05,str(c),fs,w='bold' if i==0 else 'normal')
            s.a.plot([x,x+sum(w)],[yy-h*.3]*2,color='#c4ced6',lw=.35)
    def end(s):PG.append(s.f);s.d.saveas(f'{PD}/chassis_sheet_{s.n}.dxf')
inv=C.FRP.location.inverse();parts=C.frame();FRL=[inv*q for q in parts];BRL=[inv*q for q in C.brackets()];fr=Compound(children=FRL);br=Compound(children=BRL)
FTOP=fr.project_to_viewport((0,0,8000),(0,1,0),(0,0,0))
allc=lambda ns:Compound(children=[b for n in ns for b in bodies(load(n))])
J={os.path.basename(f)[:-5]:json.load(open(f)) for f in __import__('glob').glob(PARTS+'/*.json')}
def s1():
    S_=Sheet(1,'Rolling chassis, general arrangement','Scale 1:7.5. The frame is a new design for this project, it is not a copy of the original Peel frame.')
    ns=[n for n in J if J[n]['group'] in('chassis','suspension') and 'spring' not in n]+['steering_rack','tie_rod_left','tie_rod_right'];ty=[rev([(76,-36),(92,-40),(117,-37),(127,-20),(127,20),(117,37),(92,40),(76,36),(76,6),(20,6),(20,-6),(76,-6)],c,(1,0,0)) for c in(C.WF,(-C.WF[0],*C.WF[1:]),C.WR)];A=Compound(children=[b for n in ns for b in bodies(load(n))]+ty);k=1/7.5
    S_.view(100,146,k,'Plan (from above)',(20,280));S_.off=(0,0);S_.hlr(A,(0,0,1),(0,1,0),hid=False);w=C.WF[0]
    S_.dim((-w,-480),(w,-480),-42,horiz=True,t=f'track {2*w}');S_.dim((-w,-480),(0,564),-24,horiz=False,t='wheelbase 1044')
    S_.view(280,190,k,'Side (car faces left)',(196,280));S_.off=(1800,0);S_.hlr(A,(1,0,0),(0,0,1),hid=False);S_.line([(-720,0),(760,0)],'CENTRE');S_.dim((-480,0),(564,0),-8,horiz=True);S_.dim((760,0),(760,241.5+.0283*640),6,horiz=False);S_.dim((-700,0),(-700,C.C0-.0283*560),-4,horiz=False)
    S_.view(290,36,k,'Front',(196,97));S_.off=(1800,-900);S_.hlr(A,(0,-1,0),(0,0,1),hid=False);S_.line([(-620,0),(620,0)],'CENTRE')
    for i,t in enumerate(['How the frame sits','Top of the frame is a flat plane tilted 1.62 degrees, nose down.','Height of that plane above the ground, unladen:','z = 241.5 + 0.0283 x y   (y measured from the car datum, + to the rear)','at the front end (y = -560): 225.7      at the rear end (y = 640): 259.6','Build the frame flat on a table, then set it on the wheels at this tilt.','Wheels 3.00-5 (10 x 3 inch), outside diameter 254, width 80.','Front: A arms, 25 mm up and 25 mm down checked. Rear: trailing arm.']):S_.T(196,152-i*6.4,t,7.6 if i==0 else 6,w='bold' if i==0 else 'normal')
    S_.end()
def s2():
    S_=Sheet(2,'Frame, plan','Scale 1:5. Drawn in the plane of the frame. y = 0 is the car datum, 560 behind the front end of the rails.')
    k=1/5;S_.view(116,154,k,'Frame from above, front of the car at the bottom',(20,30));S_.hlr(fr,(0,0,1),(0,1,0));S_.line([(0,-590),(0,625)],'CENTRE')
    for x,y in C.MOUNT:S_.hole(x,y,4.25)
    for x,y in C.SEAT:S_.hole(x,y,4.25)
    ys=[-560]+list(C.CROSS.values())+[640]
    for a,b in zip(ys,ys[1:]):S_.dim((230,a),(230,b),32,horiz=False)
    S_.dim((230,-560),(230,640),42,horiz=False)
    S_.dim((-215,-560),(215,-560),-5,horiz=True,t='430 rail centres');S_.dim((-200,395),(200,395),-7,horiz=True,t='400')
    for y,l in((-200,'-200'),(0,'0')):S_.note((-440,y),f'motor outrigger, y = {l}',3,9)
    S_.dim((-230,-200),(-440,-200),-7,horiz=True);S_.dim((-113,560),(-215,560),-14,horiz=True,t='102');S_.dim((0,-495),(296,-495),7,horiz=True,t='296 tower');S_.dim((-296,-495),(0,-495),7,horiz=True,t='296')
    S_.table(262,270,['Holes in the rails, 8.5 dia, straight through','x','y'],[[f'M8 body mount {i+1}',f'+/-{C.RX}',C.MOUNT[2*i][1]] for i in range(5)]+[['M8 seat, front',f'+/-{C.RX}',-120],['M8 seat, rear',f'+/-{C.RX}',250]],[92,22,20])
    S_.table(262,218,['Cross member','centre y','length','section'],[[n,y,400,'30 x 30 x 2'] for n,y in C.CROSS.items()],[44,30,28,40])
    for i,t in enumerate(['Setting out','1. Clamp both rails to a flat table, 430 apart on centre, ends level.','2. Check both diagonals: they must match within 1.5 mm.','   Nominal diagonal over the rail centre lines: %.1f mm'%np.hypot(430,1200),'3. Tack the cross members with their tops flush with the rail tops.','4. Tack the outriggers, towers and the rear post, check again, then weld.','5. Drill the 8.5 holes before welding, sleeve them with 12 x 1.5 tube','   (length 35) so that the bolts cannot crush the rails.','6. Weld in short runs, swapping corners, to keep the frame flat.','7. Cap the open tube ends and drill a 5 mm drain at each low point.']):S_.T(262,178-i*6.2,t,8 if i==0 else 6.6,w='bold' if i==0 else 'normal')
    S_.end()
def s3():
    S_=Sheet(3,'Frame, side and front, towers','Side 1:5.5, front 1:5, details 1:2, brackets 1:3. Heights are measured up from the frame top plane.')
    S_.view(125,246,1/5.5,'Side',(20,282));S_.hlr(fr,(1,0,0),(0,0,1));S_.dim((-560,-40),(640,-40),-9,horiz=True);S_.dim((640,-40),(640,0),6,horiz=False);S_.dim((-560,0),(-495,0),20,horiz=True,t='65');S_.dim((560,0),(640,0),20,horiz=True)
    S_.view(338,244,1/5,'Front, looking back',(252,282));S_.off=(1800,0);S_.hlr(fr,(0,-1,0),(0,0,1),hid=False);S_.dim((-296,0),(296,0),-20,horiz=True,t='592 tower centres');S_.dim((-334,104),(334,104),6,horiz=True,t='668 damper bolts')
    a=[b for b in FRL if b.bounding_box().min.X>225 and b.bounding_box().max.Y<-470];A=Compound(children=a)
    S_.view(20,120,1/2,'Front damper tower, left (right is a mirror)',(20,205));S_.o=(20-225*.5,130);S_.off=(0,-600);S_.hlr(A,(0,-1,0),(0,0,1));S_.dim((230,-30),(311,-30),-7,horiz=True);S_.dim((311,0),(311,100),52,horiz=False);S_.dim((281,104),(334,104),7,horiz=True,t='53');S_.dim((281,104),(352,104),14,horiz=True);S_.hole(334,87,4.1);S_.note((344,78),'2 clevis plates, 4 mm,\nM8 bolt at 87 above the frame',10,-9)
    a=[b for b in FRL if b.bounding_box().max.X<-50 and b.bounding_box().min.Y>540 and b.bounding_box().min.X>-205];A=Compound(children=a)
    S_.view(170,130,1/2,'Rear damper post, seen from the front',(156,205));S_.o=(262,130);S_.off=(700,-600);S_.hlr(A,(0,-1,0),(0,0,1));S_.dim((-200,-30),(-128,-30),-7,horiz=True);S_.dim((-98,-30),(-98,78),30,horiz=False);S_.dim((-128,82),(-72,82),7,horiz=True,t='56');S_.dim((-128,82),(-58,82),14,horiz=True)
    S_.view(300,130,1/2,'Pivot brackets at cross member A, 1:3',(272,205));S_.s=1/3;S_.o=(338,160);S_.off=(1400,-600);A=Compound(children=[b for b in FRL+BRL if b.bounding_box().max.Y<-470 and b.bounding_box().max.Z<=1 and b.bounding_box().max.X<250 and b.bounding_box().min.X>-250 and abs(b.bounding_box().max.X)<203]);S_.hlr(A,(0,-1,0),(0,0,1))
    S_.dim((-36,-48),(36,-48),-12,horiz=True,t='72 pivot centres');S_.dim((110,-48),(110,0),7,horiz=False,t='48');S_.line([(-60,-48),(120,-48)],'CENTRE')
    for i,t in enumerate(['The damper towers stand inside the front wheel wells of the body, the rear post inside the rear wheel tunnel.','Damper bolts: M8 through the clevis plates, 87 above the frame plane at the front (bolt runs front to back), 64 at the rear (bolt runs left to right).','Rear pivot lugs sit 62 below the frame plane. Front pivot lugs sit 48 below. Bolts: M10 front, M12 rear, grade 8.8, lock nuts.']):S_.T(20,48-i*7,t,7)
    S_.end()
CUT=[('R1','Main rail','40 x 30 x 2.5 box',1200,2),('X1','Cross member A to E','30 x 30 x 2 box',400,5),('O1','Front outrigger','30 x 30 x 2 box',81,2),('T1','Front damper tower','30 x 30 x 2 box',100,2),('T2','Rear damper post','30 x 30 x 2 box',108,1),('O2','Rear post outrigger','30 x 30 x 2 box',72,1),('M1','Motor outrigger','30 x 30 x 2 box',210,2)]
TUB=[('A1','Front arm, straight leg (2)','22 x 2.5 tube'),('A2','Front arm, bent leg (2)','22 x 2.5 tube'),('S1','Trailing arm legs (2)','24 x 2.5 tube'),('B1','Front pivot sleeve (4)','26 x 5 tube, 32 long, for 16 mm bush'),('B2','Rear pivot sleeve (2)','30 x 5 tube, 40 long, for 20 mm bush'),('K1','Kingpin tube (2)','30 x 5 tube, 94 long'),('H1','Rear hub tube (1)','48 x 8 tube, 157 long, bored 37 x 9 deep at each end')]
PL=[('P1','Front damper plate',4,2,[(0,0),(71,0),(71,30),(0,30)],[]),('P2','Rear damper plate',4,1,[(0,0),(70,0),(70,30),(0,30)],[]),('G1','Front clevis plate',4,4,[(0,0),(39,0),(39,-19),(33,-24),(0,-24)],[(23,-13,4.1)]),('G2','Rear side plate',3,2,[(0,0),(40,0),(40,-26),(0,-26)],[]),('L3','Rear damper lug',4,2,[(0,0),(24,0),(24,26),(0,26)],[(12,12,4.1)]),('G3','Corner gusset',3,4,[(0,0),(60,0),(0,60)],[]),
 ('L1','Front pivot lug',4,8,[(0,0),(26,0),(26,33),(0,33)],[(13,13,5.1)]),('L2','Rear pivot lug',5,4,[(0,0),(34,0),(34,41),(0,41)],[(17,17,6.1)]),('B3','Front pivot pad',3,2,[(0,0),(104,0),(104,42),(0,42)],[]),('B4','Rear pivot pad',3,2,[(0,0),(56,0),(56,38),(0,38)],[]),
 ('S2','Steering rack plate',4,1,[(0,0),(45,0),(45,35),(165,35),(165,0),(210,0),(210,141),(0,141)],[(35,53,4.2),(175,53,4.2),(35,126,4.2),(175,126,4.2),(105,56,18.5),(105,71,18.5)]),('M2','Motor plate (blank)',5,1,[(0,0),(153,0),(153,256),(0,256)],[(13,28,4.2),(13,228,4.2),(141,28,4.2),(141,228,4.2)])]
def s4():
    S_=Sheet(4,'Cut list and parts list','Lengths are finished lengths, square cuts unless noted.')
    kg=lambda sec,L:{'4':2*(40+30-5)*2.5,'3':4*28*2}[sec[0]]*L*7.85e-6
    S_.T(16,278,'Frame tubes, S235 or better mild steel',8.5,w='bold');S_.table(16,270,['Mark','Part','Section','Length','Qty','kg'],[[m,p,s,L,q,f'{kg(s,L)*q:.2f}'] for m,p,s,L,q in CUT],[16,54,46,18,12,16])
    t3=sum(L*q for m,p,s,L,q in CUT if s[0]=='3');S_.T(16,226,f'Buy: 2.5 m of 40 x 30 x 2.5 and {np.ceil(t3*1.08/500)*.5:.1f} m of 30 x 30 x 2 (net {t3/1000:.2f} m).',6.8)
    S_.T(16,214,'Suspension tubes, cold drawn seamless or ERW, cut long and fitted to the jig',8.5,w='bold');S_.table(16,206,['Mark','Part','Section'],[list(t) for t in TUB],[16,62,84])
    S_.T(16,158,'Plate parts, 1:1 outlines on sheet 5 and in plates_1to1.dxf',8.5,w='bold');S_.table(16,150,['Mark','Part','Thick','Qty'],[[m,n,t,q] for m,n,t,q,_,_ in PL],[16,62,18,14])
    S_.T(206,278,'Bearings, bolts and running gear',8.5,w='bold')
    S_.table(206,270,['Item','Qty','Where'],[['3.00-5 tyre and tube, with 5 inch split rims',3,'all wheels'],['Wheel bearing 6004-2RS (20 x 42 x 12)',4,'two per front hub'],['Axle bearing 6904-2RS (20 x 37 x 9)',2,'rear hub tube'],['Drum brake 100 mm, cable or hydraulic',3,'all wheels, the car needs brakes on all three'],['Coil damper, 190 between eyes, 8 mm bolts',2,'front, 100 to 150 kg minibike type'],['Coil damper, about 160 between eyes, 8 mm bolts',1,'rear'],['Kart steering rack, 300 body, 90 travel',1,'on plate S2'],['M8 rod ends, one left hand and one right hand thread per rod',4,'tie rods, 175 between centres'],['Bronze bush 12 x 16, 32 long, with 12 x 1 sleeve for M10',4,'front arm pivots'],['Bronze bush 16 x 20, 40 long, with 16 x 2 sleeve for M12',2,'trailing arm pivots'],['Kingpin 20 dia bar, tube reamed to suit, grease nipple',2,'kingpins'],['Axle bar 20 dia, 340 long, keyed',1,'rear axle'],['Sprocket, about 135 outside (54 teeth T8F or 32 teeth 420)',1,'rear axle, right side'],['M10 x 60 grade 8.8 with lock nut',4,'front pivots'],['M12 x 70 grade 8.8 with lock nut',2,'rear pivots'],['M8 x 45 grade 8.8 with lock nut',6,'dampers, lower eye (upper eyes the same)'],['M8 x 60 grade 8.8 with large washers',14,'10 body mounts, 4 seat'],['M8 body mount rubber, 4 thick',10,'between floor and rails']],[92,12,92],5.2)
    S_.T(206,172,'Weights and a rough strength figure',8.5,w='bold')
    v=J['chassis_frame']['vol_cm3']+J['chassis_brackets']['vol_cm3'];sv=sum(J[n]['vol_cm3'] for n in('front_arm_left','front_arm_right','front_knuckle_left','front_knuckle_right','rear_swing_arm'))
    for i,t in enumerate([f'Frame and brackets from the CAD volume: {v*7.85e-3:.1f} kg.  Arms, knuckles and trailing arm: {sv*7.85e-3:.1f} kg.','Hand check of the two rails only: 150 kg in the middle of the span, taken 2.5 times for bumps,','gives about 136 MPa in the 40 x 30 x 2.5 tube. Mild steel S235 yields at 235 MPa.','That is a bending check on paper. It does not cover welds, fatigue, twisting, braking loads or a crash.','Arms, knuckles, kingpins and steering have had no strength check at all.','Safety notes and the pre-drive checks are in the Build Guide, section 12.']):S_.T(206,164-i*6,t,6.8,c=INK if i<3 else DIM)
    S_.T(206,120,'Motor',8.5,w='bold')
    for i,t in enumerate(['Choose your own motor, see the Build Guide, section 9. Plate M2 (153 x 256, bolted to outriggers M1) is a blank for it, reached from the engine bay','on the right-hand side. The chain runs back to the sprocket on the rear axle, sprocket centre line at x = -280.','Hang the motor under the plate, shaft centre 180 above the ground.','Clear space above the plate inside the engine bay: about 125 high, for the controller. The original used a 49 cc engine.']):S_.T(206,112-i*6,t,6.8)
    S_.end()
def s5():
    S_=Sheet(5,'Plate parts, full size','Scale 1:1 when printed on A3 at 100 percent. Check with the 100 mm bar. M2 is shown at 1:2, use the DXF for it.')
    S_.a.plot([300,400],[30,30],color=INK,lw=2);S_.T(350,32,'100 mm check bar',6.5,'center')
    pos=dict(P1=(20,248),P2=(105,248),G1=(190,276),G2=(248,276),G3=(236,100),L1=(95,196),L2=(140,192),L3=(362,206),B3=(185,198),B4=(320,244),S2=(20,30),M2=(320,60));dd=ezdxf.new('R2010');dd.units=4;ms=dd.modelspace();dd.layers.add('CUT',color=1);dd.layers.add('NOTE',color=5);ox=0
    for m,n,t,q,pts,hs in PL:
        x,y=pos[m];k=.5 if m=='M2' else 1;S_.o=(x,y);S_.s=k;S_.off=(x*3,y*3);S_.line(pts+[pts[0]]);P=np.array(pts)
        for a,b,r in hs:S_.hole(a,b,r)
        if m=='M2':
            for a in(45,105):
                for b in(58,128,198):S_.line([(a-18,b-4.25),(a+18,b-4.25),(a+18,b+4.25),(a-18,b+4.25),(a-18,b-4.25)])
        S_.T(x+(P[:,0].max())*k/2,y+P[:,1].max()*k+3.5,f'{m}  {n}, {t} mm, {q} off',6.6,'center',w='bold')
        S_.T(x+P[:,0].max()*k/2,y+P[:,1].min()*k-4.5,f'{np.ptp(P[:,0]):.0f} x {np.ptp(P[:,1]):.0f}'+(f', hole {2*hs[0][2]:.1f}' if hs else ''),6,'center',c=DIM)
        for i in range(q):
            ms.add_lwpolyline([(a+ox,b-P[:,1].min()) for a,b in pts],close=True,dxfattribs=dict(layer='CUT'));ms.add_text(m,height=5,dxfattribs=dict(layer='NOTE')).set_placement((ox+3,-9))
            for a,b,r in hs:ms.add_circle((a+ox,b-P[:,1].min()),r,dxfattribs=dict(layer='CUT'))
            if m=='M2':
                for a in(45,105):
                    for b in(58,128,198):ms.add_lwpolyline([(ox+a-18,b-4.25),(ox+a+18,b-4.25),(ox+a+18,b+4.25),(ox+a-18,b+4.25)],close=True,dxfattribs=dict(layer='CUT'))
            ox+=np.ptp(P[:,0])+8
    S_.T(20,176-12,'',1);dd.saveas(PD+'/plates_1to1.dxf');S_.end()
def pt(p):return f'{p[0]:.1f}',f'{p[1]:.1f}',f'{p[2]:.1f}'
def s6():
    S_=Sheet(6,'Front suspension, left side','From above 1:2.5, from the front 1:3. Right side is a mirror. Car coordinates: x from the centre line, y rearwards, z up from the ground, unladen.')
    A=allc(['front_arm_left','front_knuckle_left']);S_.view(20,130,1/2.5,'From above',(20,281));S_.o=(20,254);S_.hlr(A,(0,0,1),(0,1,0),at=(0,0,0))
    a=C.pivotF(1,'A');c=C.pivotF(1,'C');S_.dim((a[0],a[1]),(c[0],c[1]),-8,horiz=False);S_.dim((0,-480),(a[0],a[1]),-20,horiz=True);S_.dim((0,-480),(486,-480),-28,horiz=True);S_.dim((0,-480),(360,-480),-36+0,horiz=True,t='360 kingpin')
    S_.view(20,130,1/2.5,'From the front',(232,281));S_.s=1/3;S_.o=(228,196);S_.off=(900,0);S_.hlr(A,(0,-1,0),(0,0,1),at=(0,0,0));S_.line([(0,0),(500,0)],'CENTRE');S_.dim((486,0),(486,127),5,horiz=False);S_.dim((322,0),(322,140),-4,horiz=False);S_.note(C.KPT(1)[::2],'kingpin leans in 2.5 degrees',-14,12)
    ax=lambda *q:pt(q);S_.T(232,170,'Hard points, left side',8.5,w='bold')
    S_.table(232,162,['Point','x','y','z'],[['Arm pivot, front, bracket A',*pt(a)],['Arm pivot, rear, bracket C',*pt(c)],['Kingpin, bottom','362.8','-480.0','74.0'],['Kingpin, top','357.3','-480.0','202.0'],['Wheel centre','449.0','-480.0','127.0'],['Damper, lower eye','322.0','-494.0','140.0'],['Damper, upper eye',*pt(C.P(334,-495,87))],['Tie rod, outer ball','360.0','-397.0','167.0'],['Tie rod, inner ball (rack end)','206.0','-455.0','178.0'],['Rack centre','0.0','-455.0','178.0'],['Steering wheel centre','0.0',*[f'{v:.1f}' for v in __import__('interior').WC[1:]]]],[70,28,28,28])
    for i,t in enumerate(['Tie rod height is set so that the wheel steers little as it moves up and down.','Clearance checked in the CAD at 30 degrees of lock each way with the wheel level, 25 up and 25 down.','At about 80 up the arm touches the frame, so fit a rubber bump stop at 35 to 40.','Weld the arm in a jig that holds all four points. Ream the bushes after welding.']):S_.T(232,88-i*6.4,t,7)
    S_.end()
def s7():
    S_=Sheet(7,'Rear suspension and axle','From above 1:3, from the left 1:3.6. Single rear wheel on the centre line, trailing arm, chain drive on the right.')
    A=allc(['rear_swing_arm','rear_axle','rear_sprocket']);S_.view(0,0,1/3,'From above',(20,281));S_.o=(120,58);S_.hlr(A,(0,0,1),(0,1,0));S_.line([(0,-40),(0,620)],'CENTRE');p=C.P(215,-5,-62);S_.dim((-215,p[1]),(215,p[1]),-14,horiz=True,t='430 pivot centres');S_.dim((235,p[1]),(235,564),8,horiz=False,t=f'{564-p[1]:.0f}');S_.dim((-280,564),(0,564),16,horiz=True,t='280 chain line');S_.dim((0,564),(38,564),26,horiz=True)
    S_.view(0,0,1/3,'From the left',(208,281));S_.s=1/3.6;S_.o=(216,220);S_.off=(900,0);S_.hlr(A,(1,0,0),(0,0,1));S_.line([(-30,0),(640,0)],'CENTRE');S_.dim((p[1],0),(p[1],p[2]),-3,horiz=False);S_.dim((564,0),(564,127),20,horiz=False)
    t=C.P(-72,560,64);S_.T(214,190,'Hard points',8.5,w='bold');S_.table(214,182,['Point','x','y','z'],[['Arm pivot (left, right is a mirror)',*pt(p)],['Axle and wheel centre','0.0','564.0','127.0'],['Damper, lower eye','-72.0','579.0','160.0'],['Damper, upper eye',*pt(t)],['Sprocket centre','-280.0','564.0','127.0']],[74,28,28,28])
    for i,t in enumerate(['The hub tube carries two 6904-2RS bearings, the axle turns in them. The brake plate bolts to the 92 mm flange.','The wheel hub is keyed to the axle and held by an M16 nut.','Leg bend points (left leg, centre line): (200, 40), (-52, 330, z 163), (-58, 430, z 148).','Leg bend points (right leg, centre line): (-205, 60), (-90, 345, z 162), (-86, 430, z 148).','The tie plate at y = 420 joins both legs. Weld it on both sides.']):S_.T(214,136-i*6.4,t,6.8)
    S_.end()
def s8():
    S_=Sheet(8,'Knuckle, steering plate and column','Knuckle 1:2, column 1:5.')
    K=load('front_knuckle_left');k=1/2;c=(420,-480,0)
    S_.view(0,0,k,'Left knuckle from the front',(20,281));S_.o=(24-345*k,165);S_.hlr(K,(0,-1,0),(0,0,1));S_.dim((391,74),(391,202),50,horiz=False);S_.dim((404,137),(486,137),14,horiz=True,t='82 stub, 20 dia');S_.dim((347,202),(391,202),6,horiz=True)
    S_.view(0,0,k,'From above',(150,281));S_.o=(155-345*k,455);S_.off=(300,0);S_.hlr(K,(0,0,1),(0,1,0));S_.dim((350,-386),(391,-386),6,horiz=True);S_.dim((391,-480),(391,-397),14,horiz=False)
    S_.view(0,0,k,'From inside the car',(290,281));S_.o=(290-500*k*0+60-0,165);S_.o=(300-480*k*1.0+20,165);S_.off=(900,0);S_.hlr(K,(-1,0,0),(0,0,1),at=(0,0,0));B=[];S_.off=(1300,0)
    A=allc(['steering_column','steering_rack','steering_rack_bar','steering_column_brace','steering_wheel','steering_column_bush']);S_.view(0,0,.2,'Steering from the left',(20,150));S_.o=(130,2);S_.hlr(A,(1,0,0),(0,0,1),hid=False)
    import interior as I
    S_.dim((-455,178),(I.WC[1],I.WC[2]),-14,t=f'{np.linalg.norm(I.WC-I.B0):.0f} to wheel centre')
    for i,t in enumerate(['Knuckle: 12 mm upright, 16 and 14 mm eyes, 20 mm stub axle pressed in and welded from behind, 92 mm brake flange.','Kingpin: 20 mm bar with an 8 mm grease drilling, held by an M8 bolt through both eyes.','Column: 18 mm bar or 20 x 2 tube, 35.7 degrees back from vertical. One bush at the brace, one in the rack housing.','Brace: 4 mm plate, bolts under the scuttle with four M6 screws and wide washers.','The wheel must be fixed with a cross bolt or a splined boss. Glue or a grub screw alone is not safe.','A printed steering wheel is fine for a display car only. For driving, use a steel or aluminium wheel, 350 to 360 mm.']):S_.T(190,112-i*7,t,7,c=DIM if i==4 or i==5 else INK)
    S_.end()
def s9():
    S_=Sheet(9,'Body on frame','Scale 1:7. Bolt pattern through the floor, and where the body openings fall over the frame.')
    B=load('body_lower_moulding');k=1/7.;S_.view(0,0,k,'Frame (red) under the body outline, from above',(20,281));S_.o=(118,150)
    m=trimesh.load(PARTS+'/body_lower_moulding.stl')
    for z,c in((300,INK),):
        s=m.section(plane_origin=(0,0,z),plane_normal=(0,0,1))
        for d in s.discrete:S_.line([tuple(q[:2]) for q in d[::2]]+[tuple(d[-1][:2])],'VISIBLE' if z==300 else 'HIDDEN')
    S_.hlr(fr,(0,0,1),(0,1,0),hid=False,as_='DIM')
    for i,(x,y) in enumerate(C.MOUNT):S_.hole(x,y,4.5)
    for i,(x,y) in enumerate(C.SEAT):S_.hole(x,y,4.5)
    S_.table(236,270,['Body holes, 9 dia','x','y'],[[f'mount {i+1}','+/-215',C.MOUNT[2*i][1]] for i in range(5)]+[['seat front','+/-215',-120],['seat rear','+/-215',250],['steering shaft, 38 dia','0','through the front of the floor']],[62,30,60])
    for i,t in enumerate(['Order','1. Finish and test the rolling chassis without the body. Every bolt is easy to reach now.','2. Stick 4 mm rubber on the rails at each mount.','3. Lower the lower moulding over the towers. The towers go up inside the front wells,','   the rear post goes up inside the rear tunnel, the motor outriggers pass','   through the two slots in the engine bay wall.','4. Mark the holes from below, drill 9 mm, bolt with 30 mm washers inside.','5. Add the upper moulding, belt strip and door after the lower moulding is bolted down.','','The body is not a stressed part here. It carries its own weight, the glass and the door.']):S_.T(236,206-i*6.6,t,8 if i==0 else 6.8,w='bold' if i==0 else 'normal')
    S_.end()
def s10():
    S_=Sheet(10,'Pedal hoop','Views 1:3. Carries the pedals and takes the foot force into the frame.')
    H=allc(['pedal_hoop','pedal_shaft_and_hangers']);h=load('pedal_hoop');k=1/3
    S_.view(0,0,k,'From the front',(20,281));S_.o=(110,115);S_.hlr(h,(0,-1,0),(0,0,1));S_.dim((-227.5,445.5),(227.5,445.5),10,horiz=True);S_.dim((-215,236),(215,236),-12,horiz=True,t='430 rail centres')
    S_.view(0,0,k,'From the left, pedal hangers in place',(215,281));S_.o=(420,115);S_.off=(700,0);S_.hlr(H,(1,0,0),(0,0,1));S_.dim((-558,236),(-312,236),-12,horiz=True);S_.dim((-540,236),(-330,236),-24,horiz=True,t='210 bolts');S_.dim((-312,238),(-312,445.5),16,horiz=False,t='about 208')
    S_.view(0,0,k,'From above',(20,166));S_.o=(110,264);S_.off=(0,900);S_.hlr(h,(0,0,1),(0,1,0));S_.dim((-227.5,-480),(-227.5,-455),12,horiz=False)
    S_.table(215,150,['Piece','Size','Off'],[['cross bar','25 x 25 x 2 tube, 455 long','1'],['upright','25 x 25 x 2 tube, about 178 long, foot end cut 1.8 deg','2'],['foot','40 x 6 flat, 246 long, two 9 mm holes 210 apart','2'],['gusset, back','4 mm plate, 70 x 70 triangle','2'],['gusset, front','4 mm plate, 45 x 70 triangle','2']],[38,120,14])
    for i,t in enumerate(['The feet stand on the floor of the lower moulding and share the two front M8 body bolts of each rail (mounts 1 and 2).','Put 2 mm rubber under each foot. The floor rises 6.6 mm from the front bolt to the rear bolt, so cut the uprights to suit.','Weld the five pedal hangers to the back of the cross bar with the 10 mm shaft in place, so that they stay in line.','Without the body, put 10 mm packing on the rail under each foot, so that the brakes can be tested on the bare chassis.','Hand calculation: 1,200 N pushing at the cross bar gives about 80 MPa in the uprights.']):S_.T(215,86-i*6.4,t,6.6,c=DIM if i==4 else INK)
    S_.end()
if __name__=='__main__':
    os.makedirs(PD,exist_ok=True)
    for f in(s1,s2,s3,s4,s5,s6,s7,s8,s9,s10):t=time.time();f();print(f.__name__,round(time.time()-t,1),flush=True)
    with PdfPages(PD+'/peel_p50_chassis_plans_A3.pdf') as pdf:
        for i,f in enumerate(PG):pdf.savefig(f);f.savefig(f'{W}/plan{i+1}.png',dpi=110)
