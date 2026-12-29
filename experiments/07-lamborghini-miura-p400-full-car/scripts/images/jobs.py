"""usage: jobs.py scale spp name-prefix[,prefix...]   renders every job whose name starts with one of the prefixes"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rl import *
from mathutils.bvhtree import BVHTree
import glob
Q=float(sys.argv[1]);SPP=int(sys.argv[2]);PRE=tuple(sys.argv[3].split(','))
W=(1600,1000);HD=(1920,1200)
VW={ # eye, target, lens, resolution
'front34':((4300,-4700,1650),(100,-250,400),52,W),'rear34':((4300,4700,1750),(170,250,420),46,W),'side':((9500,-10,560),(0,-10,420),64,W),'top':((0,0,9500),(0,0,400),66,W),
'nose':((2300,-4300,1650),(330,-1450,400),62,W),'tail':((2700,4500,1500),(300,1500,430),62,W),'headlight':((1500,-3500,1250),(600,-1800,430),95,W),'haunch':((4200,1700,1500),(650,1150,520),70,W),
# flagged spots
'expert':((1500,-3900,1750),(250,-1350,420),50,W),'lip':((3300,-2300,750),(800,-1250,400),75,W),'hl_on':((1500,-3420,2150),(597,-1807,450),100,W),'gap':((3600,-1500,1150),(790,-430,430),70,W),'gapr':((3700,1900,1100),(790,820,430),70,W),'recess':((420,-3300,1750),(0,-1430,520),70,W),'bonnet':((1900,-3700,1650),(420,-1050,560),70,W),'rail':((2300,2900,1700),(600,1050,700),60,W)}
BE={ # beauty: car with lights, glass, wheels
'01_front_three_quarter':((4300,-4700,1300),(60,-250,390),52),'02_front_three_quarter_right':((-4300,-4700,1300),(-60,-250,390),52),'03_side':((9500,-10,560),(0,-10,400),68),'04_rear_three_quarter':((4300,4700,1500),(170,250,390),46),'05_rear_three_quarter_right':((-4300,4700,1500),(-170,250,390),46),
'06_top':((0,0,9500),(0,0,400),68),'07_front':((0,-8000,700),(0,0,400),85),'08_rear':((0,8000,800),(0,0,400),85),'09_high_front':((3300,-4300,3200),(50,-150,400),48),'10_high_rear':((3300,4500,3300),(50,250,400),48),
'11_low_front':((2700,-4900,330),(150,-500,430),48),'12_low_rear':((3000,4800,360),(230,500,450),41),
'13_along_the_body_line_from_the_nose':((1500,-3700,980),(700,-700,520),62),'14_along_the_body_line_from_the_tail':((1650,3900,1150),(690,700,560),60),'15_fender_crown':((2900,-2500,1250),(740,-1150,520),70),'16_door_shoulder':((3100,-700,1050),(790,150,520),58),'17_rear_haunch':((3000,2600,1250),(700,1250,560),66),'18_nose_edge':((1700,-4100,800),(250,-1950,320),75)}
sc=setup(SPP);t0=time.time()
s=G['skin'];P=np.array(s['P']);X=G['skinX'][0];mir=np.array(s['mir']);L={(a,b):i for a,b,i in s['lines']};ROWS=[('v',0),('v',1),('c',5)]
FO=pickle.load(open(H+'folds.pkl','rb'));C={}
pk=emis('pink',PINK);blue=emis('blue',(.03,.20,.75));ink=emis('ink',(.01,.01,.012));pale=paint('pale',(.50,.55,.62),.6,0);PM=paint('PM',ORANGE);ZB=zebra('zebra');CLAY=paint('clay',(.30,.31,.33),.27,0.,.85);DARK=paint('dark',(.035,.038,.045),.35,1.);trimc=emis('trimc',(.008,.01,.02))
edges=lambda F:np.unique(np.sort(np.vstack([np.array(F)[:,[i,(i+1)%4]] for i in range(4)]),1),axis=0)
c=C['tri']=col('tri');w=wire('wire',(.62,.63,.64),(.02,.02,.025),max(1.,1.3*Q/.6))
for n,(x,f) in G['game'].items(): mesh('g_'+n,x,f,c,w,smooth=False)
c=C['trifold']=col('trifold');tubes('gf',[p*m for p in FO['body'] for m in(1,MIR)],3.,c,pk)
c=C['cage']=col('cage');cm=mesh('cage',P,s['F'],c,pale,smooth=False);tubes('cageE',[P[e] for e in edges(s['F'])],1.4,c,blue)
for f in('cabin_main','door_frame','sill_left','rear_frame','rear_face','tail_panel'):
    d=json.load(open(glob.glob(H+f'repo/mesh2cad/experiments/07*/output/cages/{f}.json')[0]));q0=np.array(d['P'],float)
    for k in((0,1) if f in('door_frame','sill_left') else (0,)):
        q=q0*[1-2*k,1,1];fc=[x[::-1] if k else x for x in d['F']];mesh(f'cg_{f}{k}',q,fc,c,pale,smooth=False);tubes('e_'+f+str(k),[q[a] for a in edges(fc)],1.4,c,blue)
c=C['cagerows']=col('cagerows');tubes('rows',[P[i if k==0 else mir[i]] for r in ROWS for i in[np.array(L[r])] for k in(0,1)],4.,c,pk)
c=C['trims']=col('trims');bvh=BVHTree.FromPolygons(P.tolist(),s['F'])
for n in('hl_outer','vent','slot','mouth_up','mouth_low','arch_front_edge','arch_rear_edge','g_front_mid','g_door_mid','g_rear_mid'):
    p,cl=curve(n);p=p[::2];h=[bvh.find_nearest(Vector(a)) for a in p];p=np.array([a[0]+a[1]*(1.5 if a[1].dot(a[0]-Vector((0,a[0][1],300)))>0 else -1.5) for a in h])
    for m in(1,MIR): tubes('tr_'+n,[p*m],2.6,c,trimc,cl)
c=C['nurbs']=col('nurbs')
for n,v in G['x7'].items(): mesh('n_'+n,v['X'],v['Tri'],c,PM,v['N'])
c=C['patch']=col('patch');tubes('pe',[q for n,v in G['x7'].items() for q in chain(patch_edges(v['X'],v['Tri'],v['K']))],1.2,c,ink)
c=C['lines7']=col('lines7');tubes('l7',[spl(X,L[r])*m for r in ROWS for m in(1,MIR)],4.2,c,pk)
if any(p.startswith('f') for p in PRE):
    c=C['s6']=col('s6')
    for n,(x,q,fo) in G['x6'].items(): f=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]);mesh('s6_'+n,x,f,c,PM,split_normals(x,f))
    c=C['cage6']=col('cage6')
    for n,d in G['cage6'].items():
        q=np.array(d['P'],float);mesh('c6_'+n,q,d['F'],c,pale,smooth=False)
        tubes('c6e_'+n,[q[list(e)] for e in {tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in d['F'] for i in range(len(f))}],1.4,c,blue);tubes('c6k_'+n,[q[list(e)] for e in d['crease']],4.,c,pk)
if any(p[0] in 'cb' for p in PRE): C['car']=fullcar(PM)
ST={k:studio(k) for k in('light','dark')};print('built',round(time.time()-t0,1),flush=True)
def body(m):
    for k in('nurbs','s6','car','tri'):
        if k in C:
            for o in C[k].all_objects:
                for sl in o.material_slots:
                    if sl.material in(PM,ZB,CLAY,DARK) or (k=='tri' and m is not PM and sl.material): sl.material=m
def tri_wire():
    for o in C['tri'].objects: o.material_slots[0].material=w
def go(name,on,view,st,res=None,m=PM):
    if not name.startswith(PRE): return
    if Q>=1 and os.path.exists(H+'fr/'+name+'.png') and os.environ.get('SKIP'): return
    for n,c in C.items(): c.hide_render=n not in on
    for k,(c,wd) in ST.items():
        c.hide_render=k!=st
        if k==st: sc.world=wd
    body(m)
    if m is PM: tri_wire()
    e,t,l=view[:3];sc.view_settings.exposure=0;shoot(name,e,t,l,res or (view[3] if len(view)>3 else HD),Q)
# --- c: stage comparisons
for v in('front34','rear34','side','top','nose','tail','headlight','haunch'):
    go(f'c_{v}_1tri',['tri','trifold'],VW[v],'light');go(f'c_{v}_2cage',['cage','cagerows','trims'],VW[v],'light');go(f'c_{v}_3nurbs',['nurbs','patch','lines7'],VW[v],'light');go(f'c_{v}_4car',['car'],VW[v],'light')
# --- b: beauty, z: zebra, l: lines
for k,v in BE.items(): go('b_'+k,['car'],v,'dark')
for k in('01_front_three_quarter','03_side','04_rear_three_quarter','06_top','09_high_front','10_high_rear'): go('bl_'+k,['car','lines7'],BE[k],'dark',m=DARK)
for k in('01_front_three_quarter','03_side','04_rear_three_quarter','06_top','13_along_the_body_line_from_the_nose','14_along_the_body_line_from_the_tail','15_fender_crown','17_rear_haunch'): go('bz_'+k,['car'],BE[k],'light',m=ZB)
for k in('01_front_three_quarter','04_rear_three_quarter','15_fender_crown'): go('bc_'+k,['nurbs'],BE[k],'dark',m=CLAY)
# --- f: flagged spots, game / 06 / 07
go('f_expert_1cage6',['cage6'],VW['expert'],'light');go('f_expert_2cage7',['cage','cagerows','trims'],VW['expert'],'light')
LI=pickle.load(open(H+'ell.pkl','rb'));cy=emis('cyan',(0,.75,1.),1.5)
for k,(E_,n_,c_) in LI.items(): C['ell'+k]=col('ell'+k);tubes('ell'+k,[E_],1.3,C['ell'+k],cy,True)
n_,c_=LI['g'][1:];VW['hl_on']=(tuple(c_+n_*3400+np.array([0,0,0])),tuple(c_),150,W)
D=dict(g=(['tri'],'light',PM),p6=(['s6'],'dark',PM),p7=(['nurbs'],'dark',PM),z6=(['s6'],'light',ZB),z7=(['nurbs'],'light',ZB),c0=(['tri'],'dark',CLAY),c6=(['s6'],'dark',CLAY),c7=(['nurbs'],'dark',CLAY))
for v,ks in dict(expert='g p6 p7 z6 z7',lip='g p6 p7 z6 z7',gap='z6 z7 p6 p7',gapr='z6 z7 p6 p7',recess='g p6 p7 c0 c6 c7',bonnet='g c0 c6 c7 z6 z7').items():
    for k in ks.split(): go(f'f_{v}_{k}',D[k][0],VW[v],D[k][1],m=D[k][2])
go('f_hl_on_g',['tri','ellg'],VW['hl_on'],'light');go('f_hl_on_cage6',['cage6'],VW['hl_on'],'light');go('f_hl_on_p6',['s6','ell6'],VW['hl_on'],'light');go('f_hl_on_p7',['nurbs','ell7'],VW['hl_on'],'light')
print('all',round(time.time()-t0,1))
