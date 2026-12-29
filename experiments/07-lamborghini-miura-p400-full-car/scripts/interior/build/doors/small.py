from itk import *
import sys,json as J
from shapely.geometry import Point,Polygon,LineString,MultiPoint
from shapely.ops import unary_union
V3=((-1,0,0),(-.9,.8,.6),(-.7,-.9,.3))
T=load('doorCardLF_a.metalpainted_001');TP=sorted(T.split(only_watertight=False),key=lambda q:-q.area)
C=load('doorCardLF_a.chrome');CP=sorted(C.split(only_watertight=False),key=lambda q:-q.area)
cat=trimesh.util.concatenate
def loft(c,rings,cap0=.55,cap1=.55,sharp={}):
    """closed solid from rings (same n=4k); flat ends get one inner ring before the cap"""
    R=[list(np.asarray(r,float)) for r in rings];ids=[c.pts(r) for r in R];n=len(ids[0])
    def end(i,s):
        P=np.array(R[i]);m=P.mean(0);q=c.pts(m+(P-m)*s);c.faces(np.array([ids[i],q]),wrap_v=True);c.cap(q)
    c.faces(np.array(ids),wrap_v=True)
    if cap0:end(0,cap0)
    if cap1:end(-1,cap1)
    for i,z in sharp.items():c.crease(ids[i],z,closed=True)
    return ids
def lattice(c,f,us,vs,ws):
    """closed box surface over a lattice, f(u,v,w)->xyz. returns id dict"""
    d={}
    def g(i,j,k):
        if (i,j,k) not in d:d[i,j,k]=c.pts([f(us[i],vs[j],ws[k])])[0]
        return d[i,j,k]
    a,b,e=len(us),len(vs),len(ws)
    for k in(0,e-1):c.faces([[g(i,j,k) for j in range(b)] for i in range(a)])
    for j in(0,b-1):c.faces([[g(i,j,k) for k in range(e)] for i in range(a)])
    for i in(0,a-1):c.faces([[g(i,j,k) for k in range(e)] for j in range(b)])
    return d
def circ(cy,cz,r,n,ph=0,f=None):
    t=2*np.pi*np.arange(n)/n+ph;s=circle_scale(n) if f is None else f;return np.c_[cy+r*s*np.cos(t),cz+r*s*np.sin(t)]
# ---------------- pocket
def pocket():
    c=Cage('door pocket left');zt,zb=338.1,281.2
    yr=lambda z:np.interp(z,[281.2,286,332,338.1],[338.5,341.5,370,372.6]);yf=-65.5
    xf=lambda y:665.2-(y+60)*(665.2-658.0)/(415)
    def f(u,v,w):
        z=zb+(zt-zb)*v;Y=yf+(yr(z)-yf)*u;F=xf(Y);bk=703.5-(Y+60)*.0185+.02*(338-z);return [F+(bk-F)*w,Y,z]
    L=425;us=[0,8/L,60/L,.31,.5,.69,1-60/L,1-9/L,1];vs=[0,.15,.5,.85,1];ws=[0,.22,.5,1]
    d=lattice(c,f,us,vs,ws);a,b,e=len(us),len(vs),len(ws)
    rim=[d[i,0,e-1] for i in range(a)]+[d[a-1,j,e-1] for j in range(1,b)]+[d[i,b-1,e-1] for i in range(a-2,-1,-1)]+[d[0,j,e-1] for j in range(b-2,0,-1)];c.crease(rim,10,closed=True)
    c.orient('out');return c,load('doorCardLF_a.blkleather_bump_mgl',pieces=[1])
# ---------------- grab handle
A_=np.array([7.3,355.8]);M_=np.array([-34.7,405.75])
xpl=lambda y,z:689.1-.056*(z-360)+.0065*y        # top plane of mount A
def rot(P):   # half turn about the axis through the middle of the handle: mount A -> mount B
    P=np.array(P,float);q=P.copy();q[:,1:]=2*M_-P[:,1:];h=xpl(P[:,1],P[:,2])-P[:,0];q[:,0]=xpl(q[:,1],q[:,2])+.6-h;return q
def pull():
    c=Cage('door pull left');B_=2*M_-A_;L=np.hypot(*(B_-A_));e=(B_-A_)/L;xb=649.2
    prof=[(677.4,-.6),(672,1.0),(666.4,3.4),(655.2,9.3),(651.3,16),(649.2,27),(647.7,44),(647.5,L/2),(647.5,L-39),(649.0,L-24),(651.6,L-14.5),(661.5,L-6.5),(671,L-1.0),(676.8,L+.6)]
    path=np.array([[x,*(A_+e*s)] for x,s in prof])
    n=12;t=2*np.pi*np.arange(n)/n;s=circle_scale(n);side=np.array([0,-e[1],e[0]])
    rings=[]
    for i,p in enumerate(path):
        d=unit(path[min(i+1,len(path)-1)]-path[max(i-1,0)]);w=unit(np.cross(d,side));rings.append(p+s*(12.5*np.cos(t)[:,None]*side+9.0*np.sin(t)[:,None]*w))
    loft(c,rings,.55,.55,{0:10,len(rings)-1:10});c.orient('out');return c,load('doorCardLF_a.blkleather_bump_mgl',pieces=[2])
def mounts():
    c=Cage('door pull mounts left');t1,t2=(7.3,383.9),(-20.8,359.7);bc=(9.6,354.);rb=17.6
    H=unary_union([Point(*bc).buffer(19.3,64),Point(*t1).buffer(4.6,32),Point(*t2).buffer(4.6,32)]).convex_hull
    ap=[np.degrees(np.arctan2(t[1]-bc[1],t[0]-bc[0]))%360 for t in(t1,t2)]
    an=sorted([ap[0]-19,ap[0]-8,ap[0]+7,ap[0]+22,(ap[0]+ap[1])/2,ap[1]-20,ap[1]-7,ap[1]+7,ap[1]+20]);rest=np.linspace(an[-1],an[0]+360,9)[1:-1];an=np.array(an+list(rest)+[]);
    an=np.sort(np.r_[an,[]]) ;n=len(an)
    while n%4:raise SystemExit(('n',n))
    a=np.radians(an);out=[]
    for q in a:
        l=LineString([bc,(bc[0]+80*np.cos(q),bc[1]+80*np.sin(q))]);p=l.intersection(H.exterior);p=p if p.geom_type=='Point' else list(p.geoms)[0];out.append((p.x,p.y))
    out=np.array(out);ev=np.radians(an);n=len(an)
    # rings of the round boss sit at the same angles; even them out towards the top
    ev2=ev[0]+2*np.pi*np.arange(n)/n+np.mean(ev-ev[0]-2*np.pi*np.arange(n)/n)
    ring=lambda cy,cz,r,k,h:(lambda q:[[xpl(y,z)-h,y,z] for y,z in np.c_[cy+r*circle_scale(n)*np.cos(q),cz+r*circle_scale(n)*np.sin(q)]])((1-k)*ev+k*ev2)
    Le=unit(np.array(M_)-A_);Sd=np.array([-Le[1],Le[0]]);ct0=np.array([7.1,356.0])
    def ell(k,h,al,be,cc=(0,0)):      # oval ring round the handle end: al across, be along the handle
        q=(1-k)*ev+k*ev2;r=[]
        for a_ in q:
            d_=np.array([np.cos(a_),np.sin(a_)]);u,v=d_@Sd,d_@Le;rr=circle_scale(n)/np.hypot(u/al,v/be);y,z=ct0+cc+d_*rr;r.append([xpl(y,z)-h,y,z])
        return r
    pl=lambda P,h:[[xpl(y,z)-h,y,z] for y,z in P]
    inn=np.array(bc)+(out-np.array(bc))*1.0
    ct=np.array(bc)+(np.array([7.3,355.8])-np.array(bc))
    R=[pl(out,-7.),pl(out,-4.),pl(out,-.6),pl(bc+(out-bc)*.965,0)]
    base=np.array(ring(*bc,16.9,.3,.0));R+=[ring(*bc,18.0,.25,.0),ring(*bc,17.0,.3,1.2),ell(.55,7,16.3,14.6,(1.2,-1.0)),ell(1,13.0,14.6,11.4),ell(1,14.4,14.1,10.9),ell(1,14.5,13.4,10.0),ell(1,13.6,13.0,9.6),ell(1,11.2,13.0,9.6)]
    o=np.array(R[3])[:,1:];b=np.array(R[4])[:,1:]
    for i in range(n):        # keep the plate ring outside the boss ring where the boss reaches the plate edge
        ro,rb_=np.hypot(*(o[i]-bc)),np.hypot(*(b[i]-bc))
        if rb_>ro-.7:
            k=(ro-.7)/rb_
            for j in(4,5):
                y,z=np.array(bc)+(np.array(R[j][i])[1:]-bc)*k;R[j][i]=[R[j][i][0],y,z]
    d1=Cage('m');loft(d1,R,.6,.55,{0:10,10:3,11:10});d2=Cage('m');loft(d2,[rot(r) for r in R],.6,.55,{0:10,10:3,11:10})
    c.add(d1);c.add(d2);c.orient('out');return c,cat([CP[2],CP[3]])
# ---------------- window crank
ax_=unit([-1,-.0049,-.0294]);O_=np.array([681.05,-177.6,391.2])   # arm top plane at the crank axis
yv=unit(np.array([0,1.,0])-ax_*ax_[1]);zv=unit(np.cross(ax_,yv));zv=zv if zv[2]>0 else -zv
fr=lambda y,z,h:O_+yv*y+zv*z+ax_*h
def crank():
    c=Cage('window crank left')
    e=Cage('esc');I=e.revolve([(28.6,-28),(28.6,-26.5),(24.6,-16.5),(21.0,-7.8),(20.1,-6.75),(18.6,-6.55)],O_,ax_,n=16,ref=(0,0,1),sharp={0:10})
    for i in(0,-1):
        P=np.array(e.P)[I[i]];m=P.mean(0);q=e.pts(m+(P-m)*.6);e.faces(np.array([I[i],q]),wrap_v=True);e.cap(q)
    # arm
    a=Cage('arm');K=np.array([-88.5,-10.2]);Ln=np.hypot(*K);d=K/Ln;w=np.array([-d[1],d[0]]);R1,R2,ins=15.5,7.2,1.4;th=6.5
    hull=lambda k:unary_union([Point(0,0).buffer(R1-k,64),Point(Ln,0).buffer(R2-k,64)]).convex_hull
    hi=hull(ins);ho=hull(0).exterior
    S=[-9.6,2,15,28,40,47.3,54.6,61.2,68,74.8,84,Ln+3.6]
    def hw(H,s):
        p=H.intersection(LineString([(s,-40),(s,40)]));return p.bounds[3]
    def side(h):
        G=[]
        for i,s in enumerate(S):
            q=hw(hi,s);row=[(s,-q),(s,0),(s,q)]
            if i==0:row[1]=(-R1+ins,0)
            if i==len(S)-1:row[1]=(Ln+R2-ins,0)
            G.append(row)
        G=np.array(G);X=lambda P:[fr(*(d*s+w*t),h) for s,t in P]
        I=np.array(a.pts(X(G.reshape(-1,2)))).reshape(len(S),3);a.faces(I,skip={(4,0),(4,1),(5,0),(5,1),(7,0),(7,1),(8,0),(8,1)});hl=[]
        for i0,r in((5,4.7),(8,3.6)):
            box=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)];b=[I[i0+u,1+v] for u,v in box];t=np.pi/4*np.arange(8);rr=a.pts(X(np.c_[S[i0]+r*circle_scale(8)*np.cos(t),r*circle_scale(8)*np.sin(t)]))
            a.faces(np.array([b,rr]),wrap_v=True);a.crease(rr,10,closed=True);hl.append(rr)
        n=len(S);bd=[(i,0) for i in range(n)]+[(n-1,1)]+[(i,2) for i in range(n-1,-1,-1)]+[(0,1)]
        L=[I[q] for q in bd];Q=[]
        for q in bd:
            p=ho.interpolate(ho.project(Point(*G[q])));Q.append((p.x,p.y))
        o=a.pts(X(Q));a.faces(np.array([L,o]),wrap_v=True);return o,hl
    o1,h1=side(0);o2,h2=side(-th);a.faces(np.array([o1,o2]),wrap_v=True);a.crease(o1,3,closed=True);a.crease(o2,3,closed=True)
    for p,q in zip(h1,h2):a.faces(np.array([p,q]),wrap_v=True)
    # unused centre points of the holes
    # knob
    kc=fr(-88.5,-10.2,0);k=Cage('k');I=k.revolve([(3.6,.25),(3.6,.9),(4.6,1.9),(11.5,1.9),(14.7,2.5),(15.6,5),(15.6,11.5),(14.9,15.2),(12.2,16.6),(7,17.0)],kc,ax_,n=16,sharp={0:10});k.cap(I[0]);k.cap(I[-1])
    for q in(e,a,k):q.orient('out');c.add(q)
    c.weld(1e-6);return c,cat([TP[1],TP[2],TP[3],TP[6]])
# ---------------- inside latch
def latch():
    c=Cage('door latch left');z0=551.5
    OU=[(-32.4,0),(-32.8,6),(-36.5,10.6),(-48,10.9),(-64,10.9),(-79.0,11.0),(-86.3,13.6),(-90,20),(-93.8,27.7),(-102,31),(-116,32),(-130,31),(-138.3,26.5),(-142,16),(-143.3,0)]
    IN=[(-47.6,0),(-47.6,3.5),(-50.8,6.4),(-58,6.4),(-66,6.4),(-78,6.4),(-88,7.6),(-93.6,13.5),(-97,23.5),(-104,27),(-116,28),(-129,27),(-135,23),(-138,13.5),(-139,0)]
    full=lambda H:np.array(H+[(y,-z) for y,z in H[-2:0:-1]],float);O=full(OU);Q=full(IN)
    def off(P,k):
        t=np.roll(P,-1,0)-np.roll(P,1,0);t/=np.hypot(*t.T)[:,None];nn=np.c_[t[:,1],-t[:,0]];s=1 if Polygon(P+nn*.1).area<Polygon(P).area else -1;return P+s*nn*k
    X=lambda P,x:np.array([[(x(y) if callable(x) else x)-.03*z,y,z0+z] for y,z in P])
    fl=lambda y:np.interp(-y,[47,60,90,105,135],[682.9,682.9,683.4,683.8,683.8])
    R=[X(O,688.6),X(O,686.8),X(off(O,.9),683.),X(off(O,2.0),679.4),X(off(O,2.9),678.4)]
    mid=.5*(off(O,2.9)+off(Q,-.7));R+=[X(off(Q,-.5),678.4),X(off(Q,0),679.4),X(off(Q,.5),lambda y:fl(y)-1.0),X(off(Q,1.3),lambda y:fl(y))]
    ids=[c.pts(r) for r in R];c.faces(np.array(ids),wrap_v=True)
    def endcap(ring,P,x,shr):
        # inner ring then a 2 x 12 grid, mid line between top and bottom
        q=off(P,shr);n=len(q);qi=c.pts(X(q,x));c.faces(np.array([ring,qi]),wrap_v=True);g=[]
        for j in range(1,14):
            a_,b_=qi[j],qi[(n-j)%n]
            if j==1:m=qi[0]
            elif j==13:m=qi[14]
            else:m=c.pts(X([(q[j]+q[n-j])/2],x))[0]
            g.append([a_,m,b_])
        c.faces(g)
    endcap(ids[-1],off(Q,1.3),fl,.9);endcap(ids[0],O,688.6,3.0);c.crease(ids[0],10,closed=True);c.orient('out')
    l=Cage('lever');ys=[-52.6,-54.4,-62,-75,-89.8,-103.6,-114.8,-125.8,-132,-133.6];xs=[679.5,679.4,678.8,677.3,674.7,673.75,674.5,677.4,679.9,680.35];xs=np.array(xs)+1.5
    pth=np.array([[x,y,z0] for x,y in zip(xs,ys)]);rings=[]
    for i,p in enumerate(pth):
        dd=unit(pth[min(i+1,len(pth)-1)]-pth[max(i-1,0)]);nn=unit(np.cross(dd,(0,0,1)));rings.append([p+nn*b+np.array([-.03*a_,0,a_]) for a_,b in [(5.1,.6),(4.2,1.7),(-4.2,1.7),(-5.1,.6),(-5.1,-.6),(-4.2,-1.7),(4.2,-1.7),(5.1,-.6)]])
    loft(l,rings,.6,.6,{0:3,len(rings)-1:3});l.orient('out');c.add(l);return c,cat([CP[1],CP[4]])
# ---------------- lock button
def lock(w=0):
    c=Cage('door lock button left')
    fa=np.array([[675.2,468.1,543.2],[673.5,503.3,543.2],[671.3,528.9,608.7],[674.1,468.1,608.6]]);bk=np.array([[685.1,468.4,543.2],[683.2,503.6,543.2],[680.3,529.1,608.7],[684.0,468.4,608.6]])
    bl=lambda P,u,v:(1-v)*((1-u)*P[0]+u*P[1])+v*((1-u)*P[3]+u*P[2])
    b=Cage('plate');us=[0,.05,.5,.95,1];vs=[0,.03,.35,.65,.97,1];ws=[0,.13,1];d=lattice(b,lambda u,v,w:(1-w)*bl(fa,u,v)+w*bl(bk,u,v),us,vs,ws)
    m,n,e=5,6,2;b.crease([d[i,0,e] for i in range(m)]+[d[m-1,j,e] for j in range(1,n)]+[d[i,n-1,e] for i in range(m-2,-1,-1)]+[d[0,j,e] for j in range(n-2,0,-1)],10,closed=True);b.orient('out')
    # half-cone body: front half ellipse outside the plate, shallow back half buried in it
    s=Cage('body');N=16;t=2*np.pi*np.arange(N)/N;R=[]
    #   z of the rim, half width, depth, centre y
    zs=[600.2,599.2,591,579,567.5,560,555.6,553.4,552.0]
    for z in zs:
        hw=np.interp(z,[553.4,555.6,560,566.5,600],[5,7.8,10.6,13.1,21.8]) if z>553 else 3.2;cy=np.interp(z,[560,566.5,600],[490.6,490.8,496.2]);tl=.21*np.clip((z-560)/38,0,1);D=max(.632*(z-552.9)/(1+.632*tl),.2);x0=673.9 if z>553 else 675.6;P=[]
        for a in t:
            k=np.cos(a);x=x0-(D*k*1.02 if k>0 else 5*k);zz=z-(tl*D*k if k>0 else 0);P.append([x,cy+hw*1.03*np.sin(a),zz])
        R.append(P)
    loft(s,R,.6,.6,{0:3,len(R)-1:3});s.orient('out')
    cc_,nn,r,_=fit_circle(np.unique(TP[4].vertices,axis=0));nn=nn if nn[2]>0 else -nn
    k=Cage('knob');I=k.revolve([(3.9,-15.5),(3.9,-3.2),(4.4,-1.35),(7.0,-1.35),(7.8,-.7),(7.8,.6),(7.1,1.3),(4.2,1.45)],cc_,nn,n=12,sharp={0:10})
    k.cap(I[0]);k.cap(I[-1]);k.orient('out')
    c=Cage(['door lock plate left','door lock housing left','door lock button left'][w]);c.add((b,s,k)[w]);h=TP[0].copy();f=h.triangles_center;fr_=(np.abs(h.face_normals[:,0])>.985)|(f[:,0]>675)|(f[:,2]>607)|(f[:,2]<545);big=np.ptp(h.triangles[:,:,2],axis=1)>60;h.update_faces((fr_|big) if w==0 else ~(fr_|big))
    return c,(h if w<2 else cat([TP[4],TP[5]]))
# ---------------- screws
def screws():
    S=load('doorCardLF_a.screw_002');c=Cage('door card screws left')
    for q in S.split(only_watertight=False):
        n_=unit((q.face_normals*q.area_faces[:,None]).sum(0));p=(q.triangles_center*q.area_faces[:,None]).sum(0)/q.area
        k=Cage('s');I=k.revolve([(3.5,-1.2),(3.5,.15),(3.2,.75),(2.0,1.35)],p,n_,n=8,ref=(0,.6,.8),sharp={0:10});k.cap(I[0]);k.cap(I[-1],dome=0);k.orient('out');c.add(k)
    return c,S
FN=dict(pocket=(pocket,'leather'),pull=(pull,'leather2'),mounts=(mounts,'chrome'),crank=(crank,'metal'),latch=(latch,'chrome'),lockplate=(lock,'metal'),housing=(lambda:lock(1),'metal'),button=(lambda:lock(2),'metal'),screws=(screws,'metal'))
if __name__=='__main__':
    mode=sys.argv[1]
    for k in sys.argv[2:]:
        c,t=FN[k][0]();used={v for q in c.F for v in q}
        if len(used)<len(c.P):      # drop points no face uses
            m={v:i for i,v in enumerate(sorted(used))};c.P=[c.P[v] for v in sorted(used)];c.F=[[m[v] for v in q] for q in c.F];c.cr={(min(m[a],m[b]),max(m[a],m[b])):z for (a,b),z in c.cr.items()};c.co={m[v] for v in c.co if v in m}
        if mode=='t':
            X,Tri,*_=limit(c,3);print(k,quality(c),'selfx',selfx(X,Tri),deviation(c,t,4000));sheet(c,t,f't_{k}.png',V3,size=(560,440))
        else:save(c,'doors',target=t,mirror_copy=True,material=FN[k][1],views=V3,notes=dict(crank='Knob, arm and conical escutcheon are three solids; polygons made true circles.',mounts='Two mirrored cast mounts with a round socket for the handle; polygonal boss made smooth oval.',pull='Straight leather-covered bar, oval section, bent ends sit in the mount sockets.',pocket='Closed box as in the source mesh (its top is closed there too).',latch='Escutcheon dish and lever, two solids.',lockplate='',housing='Its flat back is buried 5 mm in the lock plate.',button='Stem ends inside the housing.',screws='Flat decals in the source, made small domes.')[k])
