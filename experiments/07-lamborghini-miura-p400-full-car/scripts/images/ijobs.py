"""Interior images.  usage: ijobs.py scale spp prefix[,prefix...]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rl import *
import rl
Q=float(sys.argv[1]);SPP=int(sys.argv[2]);PRE=tuple(sys.argv[3].split(','));t0=time.time()
sc=setup(SPP);HD=(1920,1200);W=(1600,1000)
PM=paint('PM',ORANGE);car=fullcar(PM);ch={c.name:c for c in car.children_recursive};INT=ch['Interior (SubD cages)'];PAN=ch['Outer panels (mesh of the NURBS)'];EXT=ch['Lights, vents, windows, trim']
IO=[o for o in INT.all_objects if o.type=='MESH'];GRP={o.name:c.name for c in INT.children for o in c.all_objects}
for o in IO:
    for m in o.modifiers:
        if m.type=='SUBSURF': m.render_levels=3 if len(o.data.polygons)<900 else 2;m.levels=m.render_levels
ORIG={(o.name,i):s.material for o in IO for i,s in enumerate(o.material_slots)}
ST={k:studio(k) for k in('light','dark')}
fill=col('fill')
def lamp(loc,tgt,sx,sy,W_,spread=170):
    L=bpy.data.lights.new('f','AREA');L.shape='RECTANGLE';L.size,L.size_y=sx,sy;L.energy=W_;L.spread=math.radians(spread);o=bpy.data.objects.new('f',L);o.location=loc;o.rotation_euler=(Vector(loc)-Vector(tgt)).to_track_quat('Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=False;fill.objects.link(o)
lamp((0,250,845),(0,-250,400),900,300,1.6e6);lamp((0,-420,900),(0,200,400),900,250,1.2e6)
ZB=zebra('zebra',22);pale=paint('pale',(.50,.55,.62),.6,0,two=False);blue=emis('blue',(.03,.20,.75));pk=emis('pink',PINK);line=emis('line',(.20,.36,.55))
need=any(p.startswith('ic') for p in PRE)
C={}
if need:
    GI=pickle.load(open(H+'gint.pkl','rb'));C['tri']=col('tri');w=wire('wire',(.62,.63,.64),(.02,.02,.025),max(1.,1.3*Q/.6))
    # flat grey on both sides: the game parts are open sheets
    GT={}
    for n,(x,f) in GI.items():
        if 'glass' not in n.lower(): GT[n]=mesh('g_'+n,x,f,C['tri'],w,smooth=False)
    C['cage']=col('cage');C['patch']=col('patch');CG={};PT={};dep=bpy.context.evaluated_depsgraph_get();worst=0
    for o in IO:
        me=o.data;P=np.array([v.co[:] for v in me.vertices]);F=[list(p.vertices) for p in me.polygons];E=np.array([e.vertices[:] for e in me.edges]);cr=np.zeros(len(E));a=me.attributes.get('crease_edge')
        if a: a.data.foreach_get('value',cr)
        off=np.array(o.matrix_world.translation)*0;CG[o.name]=[mesh('c_'+o.name,P,F,C['cage'],pale,smooth=False),tubes('ce_'+o.name,[P[e] for e in E[cr<=0]],.55,C['cage'],blue)]
        if (cr>0).any(): CG[o.name].append(tubes('ck_'+o.name,[P[e] for e in E[cr>0]],1.0,C['cage'],pk))
        # the same edges on the smooth surface: subdivided points come as corners, then edge points, edge by edge
        ev=o.evaluated_get(dep).data;X=np.zeros(len(ev.vertices)*3,'f');ev.vertices.foreach_get('co',X);X=X.reshape(-1,3);k=2**next(m.levels for m in o.modifiers if m.type=='SUBSURF')-1;nv=len(P);L=[]
        for i,(u,v) in enumerate(E): p=X[nv+i*k:nv+(i+1)*k];L.append(np.vstack([X[u],p,X[v]]) if np.linalg.norm(p[0]-X[u])<=np.linalg.norm(p[0]-X[v]) else np.vstack([X[v],p,X[u]]))
        lens=np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1);seg=np.array([np.linalg.norm(np.diff(l,axis=0),axis=1).sum() for l in L]);worst=max(worst,float((seg/np.maximum(lens,1)).max()))
        PT[o.name]=[tubes('p_'+o.name,L,.36,C['patch'],line)]
    print('patch line length / cage edge, worst',round(worst,2))
print('built',round(time.time()-t0,1),flush=True)
ROOF=('headliner','sun visor','overhead','mirror','rearview','switches','switch bezels','switch guard','a pillar trim','windscreen seal')
def is_(n,keys): return any(k in n for k in keys if not(keys is ROOF and n.startswith('stack')))
def left(n): return 'left' in n
BODY0=[o for c in(PAN,EXT) for o in c.all_objects]+[o for o in ch.get('wheels_stock_P400',PAN).all_objects]
def go(name,view,st='light',body=True,hide=lambda n:False,stage='car',mat_=None,res=HD,f=True,boom=None,ex=0.,fit=0):
    """body: True, False or a test of names to hide; hide: interior names to hide"""
    if not name.startswith(PRE): return
    if Q>=1 and os.path.exists(H+'fr/'+name+'.png') and os.environ.get('SKIP'): return
    for k,(c,wd) in ST.items():
        c.hide_render=k!=st
        if k==st: sc.world=wd
    fill.hide_render=not f
    for o in BODY0: o.hide_render=(body is False) or (callable(body) and body(o.name)) or ('glass' in o.name and body is not True)
    INT.hide_render=stage not in('car','nurbs')
    for k,s in(('tri','tri'),('cage','cage'),('patch','nurbs')):
        if k in C: C[k].hide_render=stage!=s
    for o in IO:
        h=bool(hide(o.name));o.hide_render=h;d=Vector(boom(o) if boom else (0,0,0));o.delta_location=d
        for i,s in enumerate(o.material_slots): s.material=mat_ or ORIG[o.name,i]
        if need:
            for x in CG[o.name]+PT[o.name]: x.hide_render=h;x.delta_location=d
    if need:
        for n,x in GT.items(): x.hide_render=bool(hide('GAME '+n))
    e,t,l=view
    if fit: e,t=autofit(e,t,l,res,[o for o in IO if not o.hide_render],fit)
    sc.view_settings.exposure=ex;shoot(name,e,t,l,res,Q)
def autofit(e,t,l,res,obs,m):
    d=(Vector(e)-Vector(t)).normalized();q=d.to_track_quat('Z','Y');r,u=q@Vector((1,0,0)),q@Vector((0,1,0));P=np.array([[*(o.delta_location+Vector(c))] for o in obs for c in o.bound_box]);x,y,z=P@np.array(r),P@np.array(u),P@np.array(d);tx=36/2/l;ty=tx*res[1]/res[0];cx,cy=(x.min()+x.max())/2,(y.min()+y.max())/2
    for _ in range(40):                                  # centre the projected box, then back off until all of it is in the frame
        D=max((z+np.abs(x-cx)/tx*m).max(),(z+np.abs(y-cy)/ty*m).max());X_,Y_=(x-cx)/(D-z),(y-cy)/(D-z);k=D-np.median(z);cx+=(X_.max()+X_.min())/2*k*.6;cy+=(Y_.max()+Y_.min())/2*k*.6
    E=r*cx+u*cy+d*D;return tuple(E),tuple(E-d*1000)
CLEAR=lambda n:'glass' in n and('windscreen' in n or 'side' in n)
dl=lambda n:n in('door_left',) or (n.endswith('_left') and is_(n,('door_','window_','side_glass')))
dr=lambda n:n in('door_right',) or (n.endswith('_right') and is_(n,('door_','window_','side_glass')))
DOOR=('door ','window crank')
idl=lambda n:is_(n,DOOR) and left(n);idr=lambda n:is_(n,DOOR) and not left(n)
roofoff=lambda n:n in('cabin',) or is_(n,('windscreen','window_','side_glass','door_window','door_louvre','wiper','washer','backlight','rear_window','louvre','door_left','door_right','engine'))
SEATVIEW=lambda n:not is_(n,('seat','headrest'))
V=dict(driver=((375,560,820),(290,-600,455),19),centre=((0,640,840),(40,-520,440),18),passenger=((-420,470,800),(330,-480,430),20),door_l=((2350,-420,1050),(80,-20,440),42),door_r=((-2350,-420,1050),(-80,-20,440),42),
 over=((0,520,3300),(0,20,300),50),cut=((2100,1750,1750),(0,-60,400),42),wheel=((330,330,850),(385,-330,535),34),stack=((60,250,690),(0,-320,535),40),shifter=((250,330,620),(0,-120,270),38),seats=((900,-1750,1150),(0,220,400),55),pedals=((400,-130,430),(400,-590,185),34),doorcard=((-500,-150,640),(690,90,450),28),rear=((0,-215,790),(0,540,400),18),roof=((0,-190,640),(0,250,930),20),dash=((-380,420,900),(120,-420,500),30))
OPEN=lambda n:is_(n,ROOF) or idl(n) or n=='b pillar trim left' or n.startswith('release')
# b: finished interior
go('ib_01_driver_seat_view',V['driver'],body=CLEAR,ex=.6);go('ib_02_cockpit_from_the_middle',V['centre'],body=CLEAR,ex=.6);go('ib_03_passenger_view',V['passenger'],body=CLEAR,ex=.6)
go('ib_04_through_the_driver_door',V['door_l'],'dark',body=lambda n:dl(n) or CLEAR(n),hide=idl,ex=.7);go('ib_05_through_the_passenger_door',V['door_r'],'dark',body=lambda n:dr(n) or CLEAR(n),hide=idr,ex=.7)
go('ib_06_roof_off_from_above',V['over'],body=roofoff,hide=lambda n:is_(n,ROOF),ex=.4);go('ib_07_interior_alone',V['cut'],hide=OPEN,fit=1.08,body=False,ex=.75)
NB=dict(body=False,f=True,ex=.75);HR=lambda n:is_(n,ROOF)
go('ib_08_steering_wheel_and_gauges',V['wheel'],hide=HR,**NB);go('ib_09_centre_gauges',V['stack'],hide=HR,**NB);go('ib_10_gear_lever_and_console',V['shifter'],hide=lambda n:HR(n) or 'seat' in n or 'headrest' in n,**NB)
go('ib_11_seats',V['seats'],hide=SEATVIEW,fit=1.1,**NB);go('ib_12_pedals',V['pedals'],hide=lambda n:HR(n) or 'seat' in n or is_(n,('steering','column','horn')),body=False,ex=1.6);go('ib_13_door_card',V['doorcard'],hide=lambda n:HR(n) or 'right' in n or is_(n,('seat','headrest','steering','console','column')),**NB)
go('ib_14_seats_and_rear_wall',V['rear'],body=CLEAR,ex=.8);go('ib_15_roof_lining_and_mirror',V['roof'],body=CLEAR,ex=1.2);go('ib_16_dash',V['dash'],hide=HR,**NB)
DOORV=lambda n:not(is_(n,DOOR) and left(n))
for k,v,h,ft in(('01_dash','dash',HR,0),('02_seats','seats',SEATVIEW,1.1),('03_door','doorcard',DOORV,1.12)): go('iz_'+k,V[v],hide=h,mat_=ZB,fit=ft,body=False,f=False)
# c: stages
G=lambda *k:(lambda n:n.startswith('GAME ') and not is_(n[5:],k))
def both(ih,*gk): return lambda n:(not is_(n[5:],gk)) if n.startswith('GAME ') else ih(n)
groof=('pillarTrim','rearview','overhead')
def nogame(ih,*gx): return lambda n:is_(n[5:],gx) if n.startswith('GAME ') else ih(n)
SH=dict(whole=('cut',nogame(OPEN,*groof,'doorCardLF')),dash=('dash',nogame(HR,*groof)),seats=('seats',both(SEATVIEW,'seat')),wheel=('wheel',both(lambda n:GRP.get(n,'').split('.')[0] not in('dash','steering') or n.startswith(('pedal','footrest')),'steering','gaugeCluster','gaugePod','dashPad','dashStructure','speed_','tach_','vents')),console=('shifter',nogame(lambda n:HR(n) or 'seat' in n or 'headrest' in n,*groof,'seat')),door=('doorcard',both(lambda n:not(is_(n,DOOR) and left(n)),'doorCardLF')))
for k,(v,h) in SH.items():
    for s,st in(('1tri','tri'),('2cage','cage'),('3nurbs','nurbs'),('4car','car')): go(f'ic_{k}_{s}',V[v],hide=h,stage=st,res=W,body=False,f=s!='1tri' and s!='2cage',ex=.75 if s[0] in '34' else .1,fit=dict(whole=1.08,seats=1.12,door=1.12).get(k,0))
# x: exploded
def boom(o,s=1.):
    n=o.name;g=GRP[n].split('.')[0];b=[Vector(c) for c in o.bound_box];c=sum(b,Vector())/8;sx=1 if c.x>20 else -1 if c.x<-20 else 0
    cen=dict(seats=(330*sx,250,350),dash=(330*sx,-440,520),steering=(385,-250,480),stack=(0,-310,520),console=(0,0,270),doors=(670*sx,120,480),trim=(0,0,0))[g];r=c-Vector(cen)
    base=dict(seats=(350*sx,650,420),dash=(180*sx,-900,420),steering=(260,-420,820),stack=(0,-700,960),console=(0,-60,330),doors=(1150*sx,0,120),trim=(0,0,0))[g];k=dict(seats=.55,dash=.55,steering=1.0,stack=1.3,console=.6,doors=1.,trim=0)[g];k=Vector((k,k,k))
    if g=='doors': k=Vector((5,.12,.12))
    if g=='trim':
        if is_(n,('headliner','visor','overhead','mirror','rearview','switch')): return Vector((0,150,1250))+Vector((c.x*.5,(c.y-200)*.6,(c.z-930)*4))
        if 'windscreen' in n: return Vector((0,-600,1000))
        if 'a pillar' in n: return Vector((420*sx,-150,900))
        if 'rear shelf' in n: return Vector((0,1050,300))
        if is_(n,('sill','kick','b pillar','release')): return Vector((560*sx,250 if 'b pillar' in n or 'release' in n else 0,-60+(c.z-150)*.8))
        if 'tunnel side' in n: return Vector((230*sx,0,60))
        if 'pedal recess' in n: return Vector((0,-500,-100))
        return Vector((0,0,-250))
    if n.startswith(('pedal','footrest')): return Vector((100,-850,-60))+Vector(((c.x-340)*.8,(c.y+590)*4,(c.z-190)*.6))
    return Vector(base)+Vector((r.x*k.x,r.y*k.y,r.z*k.z))
XV=dict(a=((5200,-5000,3700),(0,-60,640),50),b=((5000,5200,3900),(0,-60,640),50),d=((-900,2100,1700),(280,-1250,1150),36))
rl.GROUND=-125
for n in('a','b'): go(f'ix_{dict(a="01_exploded_front",b="02_exploded_rear")[n]}',XV[n],'light',boom=boom,fit=1.05,**NB)
def local(cen,k): return lambda o:(lambda c:Vector(((c[0]-cen[0])*k[0],(c[1]-cen[1])*k[1],(c[2]-cen[2])*k[2])))(sum((Vector(q) for q in o.bound_box),Vector())/8)
go('ix_03_exploded_dash_and_steering',((-1500,1650,1700),(150,-330,640),45),hide=lambda n:GRP.get(n,'').split('.')[0] not in('dash','stack','steering') or n.startswith(('pedal','footrest')),boom=lambda o:local((0,-430,480),(.18,2.2,1.0))(o),fit=1.08,**NB)
go('ix_04_exploded_console',((1300,1500,1500),(0,-40,480),45),hide=lambda n:GRP.get(n,'').split('.')[0]!='console',boom=lambda o:local((0,0,250),(1.5,.22,2.6))(o),fit=1.08,**NB)
go('ix_05_exploded_seat',((1700,-1500,1150),(376,260,460),48),hide=lambda n:SEATVIEW(n) or 'right' in n,boom=lambda o:Vector(dict(shell=(0,250,0),insert=(0,-280,330),headrest=(0,330,330),runners=(0,0,-60),belt=(330,-100,560)).get(next((k for k in('buttons','belt','runners','insert','headrest','shell') if k in o.name),''),(0,-80,420))),fit=1.1,**NB)
print('all',round(time.time()-t0,1))
