"""Lamps, bumpers, handles, hinges, mirror, wiper, badges. Positions and sizes are measured on the game model; hidden backs are our own."""
from cad import *
from body import cut_dr,p_door,FR
def osec(z,d=0):
    m=mesh(skin(0),.3,.2) if not hasattr(osec,'m') else osec.m;osec.m=m;s=m.section(plane_origin=(0,0,z),plane_normal=(0,0,1));p=max(s.discrete,key=len)[:,:2];g=SP(p).buffer(d,quad_segs=16);return np.array(g.exterior.coords)
def skin_y(x,z,front=True):
    q=osec(z);k=(abs(q[:,0]-x)<12)&((q[:,1]<0) if front else (q[:,1]>0));return float(np.interp(x,*zip(*sorted(map(tuple,q[k])))))
def pose(**k):
    f=W+'/poses.json';d=json.load(open(f)) if os.path.exists(f) else {};d.update({a:np.array(b).tolist() for a,b in k.items()});json.dump(d,open(f,'w'))
def lamps():
    c=(0,577);H=lambda pr,y0:rev(pr,(0,y0,c[1]),(0,-1,0))
    ring=H([(69.5,0),(76,0),(77,6),(76,14),(72,20),(66,23),(63,22),(66,18),(69,12.6),(69.5,12)],-613);lens=H([(0,34),(20,33),(40,29),(56,23),(64.5,17),(68.5,12),(68.5,5),(65,5),(65,11),(61,16),(54,20),(39,26),(20,30),(0,31)],-613)
    bucket=H([(64,3),(69,3),(69,0.2),(64,0.2),(62,-10),(54,-34),(38,-56),(18,-68),(18,-84),(15,-84),(15,-66),(36,-53),(51.5,-32),(59.5,-9)],-613);bulb=H([(0,-60),(9,-60),(9,-40),(11,-28),(10,-18),(0,-10)],-613)
    save('headlight_ring',ring,'lights','chrome');save('headlight_lens',lens,'lights','lamp glass','buy',buy='5.75 inch (145 mm) sealed beam or LED headlamp unit, E or DOT marked');save('headlight_bucket',bucket,'lights','reflector');save('headlight_bulb',bulb,'lights','bulb','buy',buy='with the headlamp unit')
    for sx,n in((1,'left'),(-1,'right')):
        x=sx*365;y=skin_y(x,452)
        o=(x,y,452);d=(0,-1,0);b=rev([(9,-10),(31,-10),(31,12),(28,20),(20,20),(20,16),(9,16)],o,d)-skin(0);b=big(b+rev([(9,-22),(13,-22),(13,2),(9,2)],o,d))
        save(f'side_lamp_{n}_base',b,'lights','chrome');save(f'side_lamp_{n}_lens',rev([(0,30),(9,29),(16,25),(19.6,20),(19.6,16.2),(17,16.2),(17,19.5),(14,23),(8,26.5),(0,27.5)],o,d),'lights','amber lens',note='front position lamp and indicator')
        # rear lamp: rounded rectangle 56 x 76
        x=sx*306.5;y=skin_y(x,645,False);pl=REAR;rr=lambda dx,y0,y1:extrude(pl.offset(y0)*(Pos(-x,645)*RectangleRounded(56+2*dx,76+2*dx,14+dx)),amount=y1-y0)
        base=(rr(0,y-60,y+16)-rr(-4,y-60,y+12))-skin(0);base=big((rr(0,y-60,y+16)-skin(0))-rr(-5,y+6,y+30)-extrude(pl.offset(y-60)*(Pos(-x,645)*Circle(12)),amount=80));save(f'tail_lamp_{n}_base',base,'lights','chrome')
        L_=rr(-1.5,y+16,y+27);L_=fil(L_,L_.edges().group_by(Axis.Y)[-1],8)-rr(-4.5,y+15,y+23);save(f'tail_lamp_{n}_lens',L_,'lights','red lens',note='tail, brake and reflector')
def bumper(z,x0,y0,front):
    q=osec(z,19);k=(q[:,1]<0) if front else (q[:,1]>0);p=q[k&(q[:,0]>0)];p=p[np.argsort(np.arctan2(p[:,0],(-p[:,1] if front else p[:,1])-380))]
    k=(p[:,0]>x0)&((p[:,1]<y0) if front else (p[:,1]>y0));p=p[k];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];from scipy.signal import savgol_filter
    t=np.linspace(0,s[-1],40);p=np.column_stack([np.interp(t,s,p[:,i]) for i in(0,1)]);p=savgol_filter(p,9,2,axis=0)[::3];e=Edge.make_spline([Vector(float(a),float(b),z) for a,b in p]);w=Wire([e]);sw=sweep(Plane(origin=w@0,z_dir=w%0)*Circle(17),path=w)
    s=sw+Location((w@0))*Sphere(17)+Location((w@1))*Sphere(17);core=[]
    for t in(.12,.88):
        a=np.array(tuple(w@t));tn=w%t;n=np.array([tn.Y,-tn.X,0.]);n*=np.sign(n@(a-[0,0 if not front else 0,a[2]]));pass
    return big(s-skin(-8)),w
def bumpers():
    for nm,a in(('front',(367,283,-392,True)),('rear',(410,100,528,False))):
        s,_=bumper(*a);save(f'bumper_{nm}_left',s,'trim','bumper rubber',note='foam or TPU over a 6 mm steel strip');save(f'bumper_{nm}_right',mirx(s),'trim','bumper rubber',note='mirror of the left one')
def door_bits():
    from scipy.spatial import cKDTree
    m=osec.m if hasattr(osec,'m') else mesh(skin(0),.3,.2)
    def side(y,z):
        l,_,_=m.ray.intersects_location([[900,y,z]],[[-1,0,0]]);return float(l[:,0].max())
    # outside handle
    y,z=-268,694;x=side(y,z);h=cyl((x-20,y,z),(x+20,y,z),7)+(cyl((x-5,y,z),(x+4,y,z),14)-skin(0))+tube([(x+18,y-12,z),(x+22,y+20,z),(x+18,y+75,z-6)],5.5,bend=30)+ball((x+18,y+75,z-6),6)-cyl((x-24,y,z),(x-4,y,z),3.5);save('door_handle',h,'trim','chrome',note='turns an 8 mm square bar and the latch')
    for i,(zz,L0) in enumerate(((637,150),(405,150))):
        a=np.array([side(y,zz)+ (9 if zz==405 else 1) for y in(300,370,425)]);yy=np.array([300,370,425.]);kn=np.array([side(449,zz)+12,449,zz]);arm=None
        pts=[(a[0]+3,300,zz),(a[1]+4,370,zz),(a[2]+5,425,zz),(kn[0],446,zz)];w=Wire([Edge.make_spline([Vector(*map(float,p)) for p in pts])]);arm=sweep(Plane(origin=w@0,z_dir=w%0,x_dir=(0,0,1))*Rectangle(22,5),path=w)
        s=arm+cyl(kn-[0,0,16],kn+[0,0,16],7)+tube([(kn[0],452,zz),(side(478,zz)+4,478,zz),(side(500,zz)+3,500,zz)],7,bend=12)
        for q in(320,390):s=s-cyl((300,q,zz),(600,q,zz),2.7)
        s=big(s-skin(0 if i==0 else -8)-cyl(kn-[0,0,20],kn+[0,0,20],3));save(f'door_hinge_{"upper" if i==0 else "lower"}',s,'trim','chrome','metal',note='6 mm pin; cast or milled')
    mm=mesh(skin(4),.4,.2);l,_,_=mm.ray.intersects_location([[600,-268,694]],[[-1,0,0]]);xi=float(l[:,0].max());s=box(xi-26,xi-12,-300,-236,672,716)-cyl((xi-40,-268,694),(xi,-268,694),7.3);s=s+box(xi-24,xi-14,-352,-300,686,702);pose(latch=xi);save('door_latch',s,'trim','bare steel','buy',buy='surface slam latch or a simple turn latch')
def small():
    m=osec.m if hasattr(osec,'m') else mesh(skin(0),.3,.2)
    def hit(o,d):
        l,_,_=m.ray.intersects_location([o],[d]);i=np.argmin(np.linalg.norm(l-np.array(o),axis=1));l=l[i];n=m.face_normals[trimesh.proximity.closest_point(m,[l])[2][0]];return l,n
    # fuel or charge cap on the right shoulder
    p,n=hit((-401,-299,1000),(0,0,-1));s=(rev([(0,-5),(24,-5),(24,10),(21,14),(0,15)],p,n)-skin(0))+rev([(0,-14),(17,-14),(17,0),(0,0)],p,n)
    for i in range(12):a=2*np.pi*i/12;pl=Plane(origin=Vector(*map(float,p)),z_dir=Vector(*map(float,n)));s=s-pl.location*Pos(26*np.cos(a),26*np.sin(a),6)*Cylinder(3.2,20)
    pose(cap=(p,n));save('filler_cap',s,'trim','chrome',note='fuel cap, or the charge socket cover on an electric build')
    # blank round badges
    for nm,o,d in(('front',(0,-541,1000),(0,0,-1)),('rear',(0,900,804),(0,-1,0))):
        p,n=hit(o,d);s=rev([(0,-3),(23.5,-3),(23.5,2),(22,4),(20,4),(20,2.6),(0,2.6)],p,n)-skin(0);save(f'badge_{nm}',big(s),'trim','chrome',note='left blank: no logo')
    # lifting handle at the back: the P50 has no reverse, you pull it round by this
    y=skin_y(0,418,False)+8;h=tube([(-79,y-2,414),(-79,y+30,414),(79,y+30,414),(79,y-2,414)],8,bend=14)
    for x in(-79,79):h=h+cyl((x,y,414),(x,y+5,414),17)
    h=h-skin(-8);save('rear_lifting_handle',big(h),'trim','chrome','metal',note='16 mm tube; bolted through the skin to a backing plate')
    # mirror on the right wing
    p,n=hit((-352,-249,1000),(0,0,-1));b=np.array([-423.,-245,748]);arm=tube([p,p+np.array(n)*24,b+[22,0,-16],b+[0,8,0]],4,bend=9)+rev([(0,-1),(14,-1),(14,4),(8,8),(0,8)],p,n);arm=arm-skin(0);save('mirror_arm',big(arm),'trim','chrome')
    pl=Plane(origin=(-435,-226,755),x_dir=Vector(1,.12,0),z_dir=Vector(-.12,1,0).normalized());sh=lambda dx,a,b_:extrude(pl.offset(a)*RectangleRounded(114+2*dx,80+2*dx,22+dx),amount=b_-a)
    H_=sh(0,-20,0);H_=fil(H_,H_.edges().group_by(SortBy.LENGTH)[-1] if 0 else H_.faces().sort_by(Axis.Y)[0].edges(),11)-sh(-3,-4,1)-tube([p+np.array(n)*24,b+[22,0,-16],b+[0,8,0]],4.4,bend=9);save('mirror_housing',big(H_),'trim','chrome');save('mirror_glass',sh(-3.4,-4,-1),'trim','mirror','buy',buy='3 mm acrylic mirror, cut to 107 x 73 mm')
    # hand wiper
    o=np.array([0,-109,1170.]);p,n=hit((0,-900,1160),(0,1,0));n=np.array(n);p=p+0;pose(wiper=(p,n));ax=cyl(p-n*26,p+n*16,5)+(cyl(p-n*2,p+n*4,12)-skin(0))
    fn=np.array(tuple(FR.z_dir));fo=np.array(tuple(FR.origin));on=lambda x,z,d:(lambda q:q+fn*(d-(q-fo)@fn))(np.array([x,-250.,z]) - fn*0)
    def onp(x,z,d):y=fo[1]-(fn[0]*(x-fo[0])+fn[2]*(z-fo[2]))/fn[1];return np.array([x,y,z])+fn*d
    a1=onp(98,1026,13);arm=tube([p+n*13,p+n*13+(a1-p)*.12,onp(60,1085,15),a1],3.2,bend=20);save('wiper_arm',big(ax+(arm-skin(0))),'trim','chrome',note='hand wiper: a knob on the inside turns it, as on the first cars')
    q0,q1=onp(78,1118,7.5),onp(121,935,7.5);bl=cyl(q0,q1,2.6)+cyl((q0+q1)/2,a1,3)
    save('wiper_blade',bl,'trim','dark metal','buy',buy='190 mm classic wiper blade');save('wiper_rubber',cyl(q0-fn*4.2,q1-fn*4.2,1.7),'trim','rubber','buy',buy='with the blade')
    kn=p-n*34;save('wiper_knob',cyl(p-n*27,kn-n*6,11)-cyl(p-n*20,p-n*36,5.05),'trim','black plastic')
if __name__=='__main__':
    osec(400)
    for a in sys.argv[1:]:globals()[a]()
