"""Pictures of the build guide: parts, step by step assembly, weld map, print and buck steps. Writes PNG + label positions (json). args: steps|parts|names k n"""
import scene as S,scene2 as S2,tools3d as T
from scene import *
from bpy_extras.object_utils import world_to_camera_view as w2c
G=W+'/g';os.makedirs(G,exist_ok=True)
def plain(n,rgb,ro=.45,em=0,tr=0):
    if n in bpy.data.materials:return bpy.data.materials[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Roughness'].default_value=ro;p.inputs['Transmission Weight'].default_value=tr;p.inputs['Emission Color'].default_value=(*rgb,1);p.inputs['Emission Strength'].default_value=em;return m
OLD=lambda:plain('old',(.50,.52,.55),.6);NEW=lambda:plain('new',(.95,.24,.02),.35)
def load(n):
    m=trimesh.load(f'{W}/parts/{n}.stl');m.merge_vertices(digits_vertex=5);return m
def put(n,mt=None,sh=(0,0,0)):
    m=load(n);v=m.vertices+np.array(sh);add(n,v,m.faces,mt or J[n]['mat']);return v
def lit(P,az,sc,k=1.):
    s=bpy.context.scene;c=Vector(P.mean(0));w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.5
    for an,h,e,z in((-55,1.0,1.,.9),(60,.7,.6,.5),(170,1.2,.6,.6)):
        l=bpy.data.lights.new('l','AREA');l.size=sc*z;l.energy=12*sc*sc*e*k;lo=bpy.data.objects.new('l',l);s.collection.objects.link(lo);t=math.radians(an+az-90);lo.location=c+Vector((math.cos(t)*sc*1.2,math.sin(t)*sc*1.2,sc*h));lo.rotation_euler=(c-lo.location).to_track_quat('-Z','Y').to_euler()
def shot(f,az,el,x=1300,y=900,spp=14,floor=True,labels={},pad=1.1,box=None,up=1):
    s=bpy.context.scene;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();P=[]
    for o in s.objects:
        if o.type in('MESH','CURVE'):
            e=o.evaluated_get(dg);m=e.to_mesh();q=np.empty(len(m.vertices)*3);m.vertices.foreach_get('co',q);P.append(q.reshape(-1,3)@np.array(e.matrix_world)[:3,:3].T+np.array(e.matrix_world)[:3,3])
    P=np.vstack(P);z0=P[:,2].min()
    if box is not None:P=np.array(box)*.001
    a,b=math.radians(az),math.radians(el);d=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)));q=d.to_track_quat('Z','Y');r,u=np.array(q@Vector((1,0,0))),np.array(q@Vector((0,1,0)));U,V=P@r,P@u;sc=max(np.ptp(U),np.ptp(V)*x/y)*pad
    k=np.array(d)*12+r*(U.max()+U.min())/2+u*(V.max()+V.min())/2;c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=sc;c.clip_end=60;o=bpy.data.objects.new('c',c);s.collection.objects.link(o);o.location=k;o.rotation_euler=q.to_euler();s.camera=o
    if floor:
        me=bpy.data.meshes.new('f');me.from_pydata([(-20,-20,z0),(20,-20,z0),(20,20,z0),(-20,20,z0)],[],[(0,1,2,3)]);fl=bpy.data.objects.new('f',me);fl.is_shadow_catcher=True;s.collection.objects.link(fl)
    lit(P,az,sc);s.render.engine='CYCLES';s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.max_bounces=8;s.cycles.transmission_bounces=8;s.render.film_transparent=True;s.render.resolution_x=x;s.render.resolution_y=y;s.view_settings.view_transform='Standard';s.view_settings.exposure=-.3;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.filepath=f'{G}/{f}.png';bpy.ops.render.render(write_still=True)
    bpy.context.view_layer.update();L=[]
    for t,p in labels.items():v=w2c(s,o,Vector([float(i)*.001 for i in p]));L.append([t,round(v.x,4),round(1-v.y,4)])
    json.dump(L,open(f'{G}/{f}.json','w'));print('ok',f,flush=True)
g=lambda *a:[n for n in J if J[n]['group'] in a];pre=lambda *a:[n for n in J if n.startswith(a)]
def mid(n,sh=(0,0,0)):b=J[n]['bbox'];return tuple((b[0][i]+b[1][i])/2+sh[i] for i in range(3))
WH=[n for n in g('wheels')];FR=['chassis_frame','chassis_brackets'];FA=pre('front_arm','front_knuckle');FD=pre('front_damper','front_spring');RE=pre('rear_swing','rear_axle','rear_damper','rear_spring');BRK=[n for n in WH if 'brake' in n];STR=g('steering')+['steering_wheel','steering_wheel_cap'];PED=pre('pedal')+pre('gear','handbrake');DOOR=S2.DOOR
def steps(old,new,f,az=38,el=26,orange=True,labels={},sh=(0,0,0),**k):
    wipe();[put(n,OLD()) for n in old];[put(n,NEW() if orange and J[n]['mat'] not in('tyre','chrome','spring red') else None,sh) for n in new];shot(f,az,el,labels={t:(mid(p,sh) if isinstance(p,str) else p) for t,p in labels.items()},**k)
FP=lambda:json.load(open(W+'/frame_pieces.json'))
def frame_flat():
    wipe();D=FP();lab={};cnt={}
    slot=dict(R1=(0,0),X1=(0,1),M1=(1,0),O1=(1,1),T1=(1,2),T2=(1,3),O2=(1,4),P1=(2,0),P2=(2,1),G1=(2,2),G2=(2,3),L3=(2,4),G3=(2,5));px=dict(R1=0)
    seen={};X={'R1':(-600,0),'X1':(-600,190),'M1':(-600,560),'O1':(-330,560),'T1':(-190,560),'T2':(-50,560),'O2':(70,560),'P1':(200,560),'P2':(330,560),'G1':(440,560),'G2':(60,660),'L3':(200,660),'G3':(320,660)}
    for k,q in D.items():
        n=k.split('_')[0]
        if n=='BR':continue
        v=np.array(q['v']);v-=v.mean(0);u,s_,vt=np.linalg.svd(v-v.mean(0),full_matrices=False);w=v@vt.T;w-=w.min(0);i=seen.get(n,0);seen[n]=i+1;x,y=X[n];st=dict(R1=(0,75),X1=(430 if 0 else 0,62),G1=(55,0)).get(n,(0,48));
        if n=='X1':x+=(i%3)*430;y+=(i//3)*75
        elif n=='G1':x+=(i%2)*60;y+=(i//2)*48
        elif n=='G3':x+=(i%4)*85
        elif n in('G2','L3'):x+=(i%2)*60
        else:y+=i*st[1]
        z=w[:,[0,1,2]]+[x,y,0];add(k,z,q['f'],NEW() if n in('R1',) else plain('st',(.28,.32,.38),.4),None,30)
        if i==0:lab[n]=(z[:,0].min()+min(60,np.ptp(z[:,0])/2),z[:,1].mean(),z[:,2].max())
    shot('c01_cut',0,58,labels=lab,y=820)
def pieces_(keep,new,f,az,el,beads=False,labels={},**k):
    wipe();D=FP()
    for n,q in D.items():
        m=n.split('_')[0]
        if m in keep or m in new:add(n,np.array(q['v']),q['f'],NEW() if m in new else OLD(),None,30)
    if beads:
        cu=bpy.data.curves.new('w','CURVE');cu.dimensions='3D';cu.bevel_depth=.0036
        for w in json.load(open(W+'/welds.json')):
            if beads!='all' and not(w['a'] in beads or w['b'] in beads):continue
            s=cu.splines.new('POLY');s.points.add(len(w['p'])-1)
            for q,p in zip(s.points,w['p']):q.co=(*[i*.001 for i in p],1)
        cu.materials.append(plain('bead',(1.,.16,.0),.4,.5));bpy.context.scene.collection.objects.link(bpy.data.objects.new('w',cu))
    shot(f,az,el,labels=labels,**k)
TUBE=['R1','X1','O1','T1','T2','O2','M1','P1','P2','G1','G2','L3','G3']
def flip():
    """frame upside down on the bench"""
    wipe();D=FP()
    for n,q in D.items():add(n,np.array(q['v'])*[1,-1,-1],q['f'],NEW() if n.startswith('BR') else OLD(),None,30)
    shot('c05_under',38,30,labels={'Front pivot lugs L1':(40,495,-180),'Steering plate S2':(80,420,-195),'Middle pivot lugs L1':(40,41,-190),'Rear arm lugs L2':(215,5,-190)})
def explode(f,ns,dirs,az,el,lab={},**k):
    wipe();P={}
    for n in ns:
        d=next((v for a,v in dirs.items() if a in n),(0,0,0));put(n,None,d);P[n]=mid(n,d)
    shot(f,az,el,labels={t:(P[p] if isinstance(p,str) else p) for t,p in lab.items()},**k)
def motor():
    wipe();[put(n,OLD()) for n in FR+RE+['wheel_rear_tyre','wheel_rear_rim_outer','wheel_rear_rim_inner','wheel_rear_hub']+[]];put('motor_plate',NEW());put('rear_sprocket',NEW())
    b=set(bpy.context.scene.objects);T.C.update(dark=(.05,.055,.065));M0=T.M
    import mathutils
    T.lathe([(.98,0),(1.05,.05),(1.05,.25),(.98,.3),(.98,2.4),(1.05,2.45),(1.05,2.6),(.9,2.69)],(-1,0,1.1),(0,90,0),'blue',b=.02);[T.box((.35,1.0*math.cos(math.radians(a)),1.1+1.0*math.sin(math.radians(a))),(2.0,.05,.12),'blue',.01,(a-90,0,0)) for a in range(0,360,20)];T.box((.35,0,.06),(2.0,1.5,.1),'steel',.02);T.cyl((1.69,0,1.1),(2.15,0,1.1),.1,'steel');T.gear(.36,9,.08,(2.05,0,1.1),(0,90,0))
    q=mathutils.Matrix.Translation((-.3825,-.10,.2387))@mathutils.Matrix.Rotation(math.pi,4,'X')@mathutils.Matrix.Scale(.05,4)
    for o in set(bpy.context.scene.objects)-b:o.matrix_world=q@o.matrix_world
    # chain along the two pitch circles
    a,b_=np.array([-.10,.1837]),np.array([.564,.127]);x=-.280;r1,r2=.019,.068;d=b_-a;L=np.linalg.norm(d);t=d/L;nn=np.array([-t[1],t[0]]);s=(r2-r1)/L;pts=[]
    up=nn*math.sqrt(1-s*s)-t*s;dn=-nn*math.sqrt(1-s*s)-t*s;[pts.append(a+up*r1+(b_+up*r2-a-up*r1)*u) for u in np.linspace(0,1,40)]
    th0=math.atan2(up[1],up[0]);th1=math.atan2(dn[1],dn[0]);[pts.append(b_+r2*np.array([math.cos(h),math.sin(h)])) for h in np.linspace(th0,th1-(2*math.pi if th1>th0 else 0),20)];[pts.append(b_+dn*r2+(a+dn*r1-b_-dn*r2)*u) for u in np.linspace(0,1,40)];[pts.append(a+r1*np.array([math.cos(h),math.sin(h)])) for h in np.linspace(th1,th0-(2*math.pi if th0>th1 else 0),12)]
    T.tube([(x,p[0],p[1]) for p in pts],.004,'orange',False)
    return x
def motor_shot():
    x=motor();sh=0
    shot('c12_motor',-122,14,labels={'Plate M2':(-420,-220,243),'Motor under the plate':(-440,-100,184),'Chain':(-280,200,185),'Rear sprocket':(-284,564,190)},box=[(-470,-260,120),(-470,640,120),(60,640,120),(60,-260,380),(-470,-260,380),(60,640,380)])
def bed(f,ids,gap=0):
    """pieces of the print set lying on a 200 x 200 bed"""
    wipe();R=json.load(open(W+'/slice/body_upper_moulding.json'))['rows'];T.box((0,0,-.004),(.2,.2,.008),'dark',.002);T.box((0,0,-.02),(.24,.24,.024),'grey',.004)
    for i in range(-4,5):
        for a in(0,1):o=T.box((i*.02 if a else 0,0 if a else i*.02,.0001),(.0005 if a else .19,.19 if a else .0005,.0003),'grey',0)
    r=R[ids];m=trimesh.load(OUT+'/print/'+r['file']);v=m.vertices-[*m.bounds.mean(0)[:2],m.bounds[0][2]];add('p',v,m.faces,plain('pc',(.30,.62,.78),.4),None,35);shot(f,35,32,y=950);return r['id']
def pins(f):
    """two neighbours pulled apart along their seam, with filament pins"""
    wipe();R=json.load(open(W+'/slice/body_upper_moulding.json'))['rows'];M=[]
    for r in R:
        m=trimesh.load(OUT+'/print/'+r['file']);m.apply_transform(np.linalg.inv(np.array(r['T'])));M.append((r['id'],m))
    c=min(range(len(M)),key=lambda i:np.linalg.norm(M[i][1].bounds.mean(0)-[-420,100,560]));o=sorted((i for i in range(len(M)) if i!=c),key=lambda i:np.linalg.norm(M[i][1].bounds.mean(0)-M[c][1].bounds.mean(0)))[:4]
    L={}
    for k,i in enumerate([c]+o):
        m=M[i][1];d=(m.bounds.mean(0)-M[c][1].bounds.mean(0))*.28;add(M[i][0],m.vertices+d,m.faces,plain('q%d'%k,[(.95,.24,.02),(.30,.62,.78),(.45,.72,.84),(.25,.50,.70),(.55,.78,.86)][k],.4),None,35);L[M[i][0]]=m.bounds.mean(0)+d
    shot(f,-62,20,labels=L,y=950,floor=False)
def tub():
    wipe();i=0;import colorsys
    for r in json.load(open(f'{W}/slice/body_lower_moulding.json'))['rows']:
        m=trimesh.load(OUT+'/print/'+r['file']);m.apply_transform(np.linalg.inv(np.array(r['T'])));c=m.bounds.mean(0);front=c[1]>0;add(r['id'],m.vertices+((c-[0,60,240])*[.35,.35,.35] if front else 0),m.faces,plain('t%d'%(i%4),[(.30,.62,.78),(.45,.72,.84),(.22,.48,.68),(.58,.80,.88)][i%4],.4),None,35);i+=1
    shot('p03_tub',38,38)
import pickle
def bk(f,sel,foam=False,shell=None,az=30,el=22):
    wipe();D=pickle.load(open(W+'/buck3d.pkl','rb'));P1,P2,P3=plain('ply',(.72,.50,.28),.7),plain('ply2',(.55,.34,.17),.7),plain('ply3',(.40,.27,.15),.7);V=[]
    for k,(v,fc) in D.items():
        if k[0]!='U' or not sel(k):continue
        add(k,v,fc,P1 if k[1]=='S' else P2 if k[1]=='X' else P3,None,10);V.append(v)
    zu=min(v[:,2].min() for k,(v,fc) in D.items() if k[0]=='U')
    if foam or shell:
        d=np.load(W+'/skin2.npz');X=d['X'].copy();t=d['T'];n=trimesh.Trimesh(X,t,process=False).vertex_normals
        def cutz(X,z,kf=None):
            q=t[(X[t][:,:,2]>z).all(1)]
            if kf is not None:q=q[kf(X[q].mean(1))]
            return q
        zs=zu+14
        if foam:Y=X-n*(4.4 if foam!='all' else 3.6);add('foam',Y,cutz(Y,zs,(lambda c:c[:,1]>-60) if foam!='all' else None),plain('foam',(.93,.62,.55),.9),None,60)
        if shell:Y=X+[0,0,shell];add('shell',Y,cutz(X,zs),plain('gf',(.80,.86,.78),.3),None,60)
    shot(f,az,el,y=950)
def lift(f,old,new,dz,az=38,el=22,**k):
    wipe();[put(n) for n in old];[put(n,None,(0,0,dz)) for n in new];shot(f,az,el,**k)
CH=FR+FA+FD+RE+WH+STR+PED+['motor_plate','rear_sprocket'];SEAT=['seat_frame'];BODYU=['body_upper_moulding']
def wire():
    pass
JOB={
'c01':frame_flat,
'c02':lambda:pieces_([],['R1','X1'],'c02_ladder',38,34,labels={'Rail R1':(215,200,250),'A':(0,-495,228),'B':(0,-382,231),'C':(0,-41,241),'D':(0,180,247),'E':(0,395,253)}),
'c03':lambda:pieces_(['R1','X1'],[t for t in TUBE if t not in('R1','X1')],'c03_towers',38,34,labels={'Front damper tower T1':(296,-495,330),'Outrigger O1':(270,-495,226),'Gusset G3':(180,-460,200),'Motor outriggers M1':(-400,-200,236),'Rear post T2':(-113,560,335),'Clevis plates G1':(330,-490,315)}),
'c04':lambda:pieces_(TUBE+['BR'],[],'c04_welds',38,40,beads='all',x=1500,y=1080),
'c04b':lambda:pieces_(TUBE,[],'c04b_corner',40,30,beads='all',box=[(150,-540,180),(370,-540,180),(370,-360,180),(150,-360,345),(370,-540,345)],y=950),
'c04c':lambda:pieces_(TUBE,[],'c04c_post',150,28,beads='all',box=[(-240,480,190),(-30,480,190),(-30,650,190),(-240,650,350),(-30,480,350)],y=950),
'c05':flip,
'c06':lambda:steps(FR,FA,'c06_arms',labels={'Front arm':'front_arm_left','Knuckle':'front_knuckle_left'}),
'c07':lambda:steps(FR+FA,FD,'c07_dampers',labels={'Coil damper, 190 mm':'front_damper_left'}),
'c08':lambda:steps(FR+FA+FD,RE,'c08_rear',az=142,labels={'Trailing arm':(118,185,168),'Axle':(-280,564,127),'Rear damper, 160 mm':'rear_damper'}),
'c09':lambda:steps(FR+FA+FD+RE,WH,'c09_wheels',orange=False),
'c10':lambda:steps(FR+FA+FD+RE+WH,STR,'c10_steering',az=25,el=24,labels={'Rack':'steering_rack','Tie rod':'tie_rod_left','Column':(0,-300,391),'Brace and bush':'steering_column_brace','Wheel':'steering_wheel'}),
'c11':lambda:steps(FR+FA+FD+RE+WH+STR,PED,'c11_pedals',az=145,el=26,labels={'Pedal hoop':(215,-467,440),'Throttle':'pedal_throttle','Brake':'pedal_brake','Clutch':'pedal_clutch','Hand brake':'handbrake_lever'}),
'c12':motor_shot,
'x01':lambda:explode('x01_wheel',[n for n in WH if 'front_left' in n]+['front_knuckle_left'],dict(tyre=(260,0,0),rim_outer=(390,0,0),hubcap=(520,0,0),rim_inner=(130,0,0),bolts=(450,0,0),valve=(390,0,0),hub=(190,0,0),brake_drum=(60,0,0),brake_shoes_plate=(0,0,0)) if 0 else {'brake_shoes_plate':(70,0,0),'brake_drum':(150,0,0),'rim_inner':(230,0,0),'tyre':(370,0,0),'rim_outer':(520,0,0),'bolts':(600,0,0),'hubcap':(700,0,0),'valve':(520,0,0),'left_hub':(440,0,0),'knuckle':(0,0,0)},48,16,{'Knuckle and stub axle':'front_knuckle_left','Shoe plate':'wheel_front_left_brake_shoes_plate','Drum':'wheel_front_left_brake_drum','Inner rim':'wheel_front_left_rim_inner','Tyre and tube':'wheel_front_left_tyre','Hub':'wheel_front_left_hub','Outer rim':'wheel_front_left_rim_outer','Bolts M6':'wheel_front_left_bolts','Hub cap':'wheel_front_left_hubcap'},x=1700,y=760,floor=False),
'x02':lambda:explode('x02_corner',['front_arm_left','front_knuckle_left','front_damper_left','front_spring_left','tie_rod_left'],{'knuckle':(110,0,0),'damper':(-20,-10,130),'spring':(-20,-10,130),'tie_rod':(0,-110,60)},30,24,{'A arm':(223,-485,150),'Knuckle':'front_knuckle_left','Coil damper':'front_damper_left','Tie rod':'tie_rod_left'},floor=False),
'x03':lambda:explode('x03_rear',RE+['rear_sprocket']+[n for n in WH if 'rear' in n],{'tyre':(300,0,0),'rim_outer':(400,0,0),'rim_inner':(210,0,0),'hubcap':(560,0,0),'bolts':(470,0,0),'valve':(400,0,0),'rear_hub':(330,0,0),'brake_drum':(130,0,0),'brake_shoes':(60,0,0),'axle':(-160,0,0),'sprocket':(-260,0,0),'damper':(0,0,130),'spring':(0,0,130)},150,24,{'Trailing arm':(118,185,168),'Axle, 20 mm':'rear_axle','Sprocket':'rear_sprocket','Damper':'rear_damper','Tyre and tube':'wheel_rear_tyre','Shoe plate and drum':'wheel_rear_brake_drum'},floor=False),
'x04':lambda:explode('x04_door',DOOR+['mirror_arm'][:0],{'inner_card':(-230,0,0),'glass':(260,0,0),'seal':(150,0,0),'handle':(180,0,0),'latch':(-90,0,0),'hinge':(130,0,0)},50,16,{'Outer skin':(432,100,480),'Inner card':(165,-250,480),'Window':(580,250,900),'Rubber':(480,-60,740),'Latch':'door_latch','Handle':'door_handle','Hinges':'door_hinge_lower'},floor=False),
'x05':lambda:explode('x05_seat',['seat_frame','seat_base_cushion','seat_back_cushion','handbrake_lever','handbrake_grip','handbrake_quadrant'],{'base':(0,-60,170),'back_c':(0,-200,60)},40,18,{'Tube frame, 16 mm':(-164,470,836),'Base cushion':'seat_base_cushion','Back cushion':'seat_back_cushion','Hand brake':'handbrake_lever'}),
'x06':lambda:explode('x06_lights',g('lights'),{'tail_lamp_left_lens':(0,-1050,-40),'tail_lamp_left_base':(0,-1120,-40),'tail_lamp_right_lens':(0,-1050,-40),'tail_lamp_right_base':(0,-1120,-40),'headlight_lens':(0,-230,0),'headlight_ring':(0,-120,0),'bulb':(0,-60,0),'lens':(0,-90,0)},38,16,{'Headlamp unit':'headlight_lens','Ring':'headlight_ring','Bucket':'headlight_bucket','Side lamp':'side_lamp_left_base','Tail lamp':'tail_lamp_left_base'},floor=False),
'b01':lambda:lift('b01_lower',CH,['body_lower_moulding'],330),
'b02':lambda:steps(['body_lower_moulding']+[n for n in CH if n not in PED+STR]+[],['floor_mat','seat_frame']+PED+STR,'b02_inside',labels={'Pedal hoop':(215,-467,420),'Seat frame':'seat_frame','Floor mat':(60,-100,250)},el=34),
'b03':lambda:lift('b03_upper',CH+['body_lower_moulding','floor_mat','seat_frame','parcel_shelf'],['body_upper_moulding'],420,el=18),
'b04':lambda:lift('b04_belt',CH+['body_lower_moulding','floor_mat','seat_frame','body_upper_moulding','parcel_shelf'],['belt_strip'],0) if 0 else steps(CH+['body_lower_moulding','seat_frame','body_upper_moulding','parcel_shelf'],['belt_strip'],'b04_belt',el=16),
'b05':lambda:(wipe(),[put(n) for n in CH+['body_lower_moulding','body_upper_moulding','belt_strip','seat_frame','parcel_shelf','floor_mat']],[put(n,None,d) for q,d in(('windscreen',(0,-330,140)),('side_window_right',(-300,0,0)),('rear_window',(0,300,0))) for n,d in(('seal_'+q,tuple(.5*i for i in d)),('glass_'+q,d))],shot('b05_glass',38,20)),
'b06':lambda:(wipe(),[put(n) for n in J if n not in DOOR and J[n]['group'] not in('lights','trim')],[put(n,NEW() if J[n]['mat'] not in('red lens','amber lens','lamp glass') else None,S2.expl(n,load(n))*0+np.array([0,-180 if mid(n)[1]<0 else 180,0]) if J[n]['group']=='lights' or 'bumper' in n else (0,0,0)) for n in J if n not in DOOR and J[n]['group'] in('lights','trim')],shot('b06_trim',38,18)),
'b07':lambda:(wipe(),[put(n) for n in J if n not in DOOR],[put(n,None,(330,0,0)) for n in DOOR],shot('b07_door',52,16)),
'b08':lambda:(wipe(),[put(n) for n in J],shot('b08_done',38,14)),
'c13':lambda:(wipe(),[put(n) for n in CH+['seat_frame','seat_base_cushion','seat_back_cushion']],shot('c13_full',38,18)),
'x07':lambda:(wipe(),[put(n,None,S2.expl(n,load(n))) for n in J],shot('x07_all',40,14,x=1500,y=1900,spp=16,floor=False,pad=1.42)),
'cover':lambda:(wipe(),[put(n) for n in J],shot('cover',38,11,x=2000,y=1500,spp=36)),
'p01':lambda:print(bed('p01_bed',9)),'p02':lambda:pins('p02_pins'),'p03':tub,
'k01':lambda:bk('k01_base',lambda k:k[1] in 'BX'),'k02':lambda:bk('k02_ribs',lambda k:True),'k03':lambda:bk('k03_foam',lambda k:True,True),'k04':lambda:bk('k04_foam_all',lambda k:True,'all'),'k05':lambda:bk('k05_shell',lambda k:True,'all',520),
'elec':lambda:None}
def part(n):
    wipe();put(n);m=load(n);e=m.bounds[1]-m.bounds[0];az,el=(38,24)
    if e[0]<.35*max(e[1],e[2]):az=62
    if n.startswith(('tail','badge_rear','rear_lift','bumper_rear','seal_rear','glass_rear')):az=150
    if 'right' in n:az=-az
    if e[2]<.15*max(e):el=45
    shot('part_'+n,az,el,x=480,y=360,spp=10,floor=False,pad=1.12)
SKIP=lambda n:('right' in n and n.replace('right','left') in J) or n.startswith('wheel_rear')
if __name__=='__main__':
    a=sys.argv[1]
    if a=='parts':
        L=[n for n in J if not SKIP(n)][int(sys.argv[2])::int(sys.argv[3])]
        for n in L:part(n)
    else:
        for n in(JOB if a=='steps' else a.split(',')):
            try:JOB[n]()
            except Exception as e:import traceback;print('FAIL',n,traceback.format_exc()[-300:],flush=True)
