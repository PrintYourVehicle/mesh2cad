from itk import *
import sys
A=lambda *v:np.array(v,float)
def rr(hw,hh,r):                                 # rounded rectangle, 16 control points, idx 0 = corner (+,+)
    r=min(r,hw*.8,hh*.8);o=[]
    for sx,sy,first in((1,1,1),(-1,1,0),(-1,-1,1),(1,-1,0)):
        a=r*.17;co=(sx*(hw-a),sy*(hh-a));tx=(sx*(hw-r*.95),sy*hh);ty=(sx*hw,sy*(hh-r*.95))
        o+=[co]+([tx,(0,sy*hh),(-sx*(hw-r*.95),sy*hh)] if first else [ty,(sx*hw,0),(sx*hw,-sy*(hh-r*.95))])
    return np.array(o)
def slab(o,u,v,n,hw,hh,r,z0,z1,e,k=0.,uv=(0,0),name='s'):
    """closed plate with rounded corners (r) and rounded edges (support e); z0..z1 along n; k: bend, mm per mm^2 along v"""
    c=Cage(name);rows=[]
    for d,z in((3.*e,z0),(e,z0),(0,z0),(0,z0+e),(0,z1-e),(0,z1),(e,z1),(3.*e,z1)):
        q=rr(hw-d,hh-d,max(r-d*.6,r*.35));rows.append(np.c_[q,np.full(16,z)])
    I=c.grid(rows,wrap_v=True);c.cap(I[0]);c.cap(I[-1]);P=np.array(c.P);V_=P[:,1]+uv[1]
    c.P=(o+(P[:,:1]+uv[0])*u+V_[:,None]*v+(P[:,2]+k*V_**2)[:,None]*n).tolist();return c.orient('out')
def bar(C,a,b,r):                                # rectangular bar, a: half width across (in xz), b: half depth in y
    C=np.array(C,float);T=np.gradient(C,axis=0);T[:,1]=0;T[0]=[0,0,1];c=Cage('bar');rows=[]
    n=len(C);seq=[(0,.62)]+[(i,1) for i in range(n)]+[(n-1,.62)]
    for i,f in seq:
        t=unit(T[i]);u=np.array([t[2],0,-t[0]]);q=rr(a*f,b*(1-(1-f)*a/b),r);rows.append(C[i]+q[:,:1]*u+q[:,1:]*A(0,1,0))
    I=c.grid(rows,wrap_v=True);c.cap(I[0]);c.cap(I[-1]);return c.orient('out')
def ends(C,e=.7):                                # support rows next to both ends of a path
    C=np.array(C,float);f=C[0]+unit(C[1]-C[0])*e;l=C[-1]-unit(C[-1]-C[-2])*e;return np.vstack([C[:1],f,C[1:-1],l,C[-1:]])
def clevis(xc,H,r=7.2,y0=-588.6,yb=-599.7,zc=154.6,t=2.6):
    c=Cage('clevis');f=1.026;zz=A(-1,-.5,0,.5,1)*r;R=[]
    B=[(y0+f*r*np.cos(np.radians(q)),f*r*np.sin(np.radians(q))) for q in(-45,-22.5,0,22.5,45)]
    m=[(y0+.38*r,-.924*r*f),(y0+.40*r,-.45*r),(y0+.42*r,0),(y0+.40*r,.45*r),(y0+.38*r,.924*r*f)]
    side=[B,m,[(y0,z) for z in zz],[(y0-5.5,z) for z in zz],[(yb+3.6,z) for z in zz]]
    for q in side:R.append([(xc-H,y,zc+z) for y,z in q])
    R.append([(xc-H+.55,yb+.55,zc+z) for z in zz]);R.append([(xc-H+3.6,yb,zc+z) for z in zz]);R.append([(xc+H-3.6,yb,zc+z) for z in zz]);R.append([(xc+H-.55,yb+.55,zc+z) for z in zz])
    for q in side[::-1]:R.append([(xc+H,y,zc+z) for y,z in q])
    c.grid(R);c.orient(lambda p:(p[0]-xc,(p[1]-(y0-4))*.8,0));return thicken(c,t).orient('out')
def rnd(o,ax_,prof,n=16):
    c=Cage('r');I=c.revolve(prof,o,ax_,n=n);c.cap(I[0]);c.cap(I[-1]);return c.orient('out')
pin=lambda x0,x1:rnd(A(x0,-587,154.5),A(1,0,0),[(2.6,0),(3.5,0),(3.85,.45),(3.85,1.5),(3.85,x1-x0-1.5),(3.85,x1-x0-.45),(3.5,x1-x0),(2.6,x1-x0)],12)
def frame(cx,y,cz,deg):
    a=np.radians(deg);v=A(-np.sin(a),0,np.cos(a));return A(cx,y,cz),A(np.cos(a),0,np.sin(a)),v,A(0,1,0)
def build(name,parts):
    c=Cage(name)
    for p in parts:c.add(p)
    return c
V=((-.3,1,.25),(-.6,-.8,.3),(1,.35,.15));T=lambda *n:load(*n);only=[a for a in sys.argv[1:]]
def out(c,tg,mat,notes,views=V):
    if not only or c.name in only:save(c,'steering',target=tg,material=mat,views=views,notes=notes)
LN='Closed solids; the open hollow backs of the game mesh are filled. No lettering. '
arms=[];cls=[];pns=[]
for nm,f in(('Brake','brake'),('Clutch','clutch')):
    cx=313. if f=='brake' else 443.3;F=frame(cx,-584.15,262.2,0);k=-2.6/23.6**2
    plate=slab(*F,19.8,23.6,4.2,-4.5,0,.9,k);rub=[slab(*F,17.6,8.8,2.0,-.8,1.0,.55,k,(0,s*12.7)) for s in(-1,1)]
    if f=='brake':arm=bar(ends([(311.,-579.85,91.8),(311.05,-580.3,111.9),(311.2,-583,131.9),(311.7,-586.7,151.8),(312.4,-590.4,171.7),(313.,-592.7,191.7),(313.4,-593.5,214),(313.8,-593.9,246.5)]),2.75,4.8,1.3);cl=clevis(311.75,6.35);pn=pin(303.4,320.1)
    else:arm=bar(ends([(337,-579.85,92.5),(339.2,-580.3,113.),(345.,-583,134),(356.7,-586.7,161),(373.6,-590.4,186.6),(393,-592.7,209.),(413,-593.5,229),(434.5,-593.9,248.3)]),2.8,4.8,1.3);cl=clevis(354.4,8.6);pn=pin(341.9,366.9)
    out(build(f'pedal {f}',[plate]),load(f'pedal{nm}_a.metalpainted_001',pieces=[2]),'metal',LN+'Pad plate; arm, clevis and pin are separate parts.')
    out(build(f'pedal {f} arm',[arm]),load(f'pedal{nm}_a.metalpainted_001',pieces=[0]),'metal',LN)
    cls.append(cl);pns.append(pn)
    out(build(f'pedal {f} rubber',rub),T(f'pedal{nm}_a.metalpainted_alpha'),'rubber','The game has flat textured patches; drawn as two rubber blocks standing 1 mm proud.',V[:2])
CT=trimesh.util.concatenate([load('pedalBrake_a.metalpainted_001',pieces=[1]),load('pedalClutch_a.metalpainted_001',pieces=[1])]);PT=trimesh.util.concatenate([load('pedalBrake_a.metalpainted_001',pieces=[3]),load('pedalClutch_a.metalpainted_001',pieces=[3])])
out(build('pedal clevises',cls),CT,'metal',LN+'Brake and clutch clevis.',((-.5,1,.5),(-.6,-.8,.5),(1,.3,.3)))
out(build('pedal clevis pins',pns),PT,'metal','8-sided bars in the game, drawn as true round pins.',((-.5,1,.5),(-.6,-.8,.5),(1,.3,.3)))
F=frame(234.05,-576.1,225.2,6.5);k=-2.8/49.8**2
gas=[slab(*F,17.35,49.9,4.0,-4.5,0,.9,k),bar(ends([(239.8,-582.6,92.),(240.2,-583.8,120),(240.6,-585.2,150),(241.,-586.6,188.)]),4.0,4.8,1.3)]
out(build('pedal gas',gas[:1]),load('pedalGas_a.metalpainted_001',pieces=[0]),'metal',LN+'Pad plate; the arm is a separate part.')
out(build('pedal gas arm',gas[1:]),load('pedalGas_a.metalpainted_001',pieces=[1]),'metal',LN)
uv=lambda F,x_,z_:((A(x_,0,z_)-F[0]*[1,0,1])@F[1],(A(x_,0,z_)-F[0]*[1,0,1])@F[2])
out(build('pedal gas rubber',[slab(*F,15.1,18.6,2.0,-.8,1.0,.55,k,uv(F,*p)) for p in((236.6,202.65),(231.4,247.65))]),T('pedalGas_a.metalpainted_alpha'),'rubber','Flat textured patches in the game; drawn as two rubber blocks standing 1 mm proud.',V[:2])
F=frame(578.1,-575.75,209.35,-10.7);k=-3.2/57.4**2
fp=slab(*F,19.9,57.5,4.5,-5.2,0,.9,k);G=frame(610.6,-579.2,207.5,-.8);bp=slab(*G,19.6,37.1,2.0,-4.,0,.7,-1.75/37.**2)
out(build('footrest',[fp]),load('pedals_a.metalpainted_001',pieces=[2]),'metal',LN+'Foot plate; the panel behind it is a separate part.')
out(build('footrest panel',[bp]),load('pedals_a.metalpainted_001',pieces=[3]),'metal','Plain sheet in the game with a folded top edge; given 4 mm thickness as a closed solid. It runs into the back of the footrest, as in the game mesh.')
out(build('footrest rubber',[slab(*F,17.5,h_,2.0,-.8,1.0,.55,k,uv(F,*p)) for p,h_ in(((573.2,183.75),21.6),((582.9,234.9),21.2))]),T('pedals_a.metalpainted_alpha'),'rubber','Flat textured patches in the game; drawn as two rubber blocks standing 1 mm proud.',V[:2])
cy=[rnd(A(xc,-646.2,154.6),A(0,1,0),[(14.5,0),(16.1,0),(16.95,.85),(16.95,3),(16.95,15),(16.95,28.3),(16.95,30.4),(16.1,31.3),(14.5,31.3),(5.5,31.3),(3.6,31.35),(2.95,32.),(2.95,34),(2.95,46),(2.95,47.3),(2.6,47.8),(1.8,47.8)]) for xc in(311.85,354.6)]
out(build('pedal master cylinders',cy),load('pedals_a.metalpainted_001',pieces=[0,1,7,8]),'metal','Two drums with push rods; open 14-sided cans in the game, drawn as true round closed cylinders.',((.6,1,.3),(-.6,-.8,.3),(1,.05,.1)))
c=Cage('pedal shaft cover');R,zc,yc=25.5,76.,-578.85;q=np.radians(np.linspace(90-62,90+62,9));X=[[(x_,yc+R*np.cos(a),zc+R*np.sin(a)) for a in q] for x_ in np.linspace(213.4,384.2,6)]
I=c.grid(X);c.corner([I[0,0],I[0,-1],I[-1,0],I[-1,-1]]);c.orient(lambda p:(0,p[1]-yc,p[2]-zc));c=interpolate(c)
if not only or 'pedal shaft cover' in only:save(c,'steering',target=trimesh.util.concatenate([load('pedals_a.metalpainted_001',pieces=[4,5,6]),load('pedals_a.blkplastic_ridges_001')]),solid=2.0,material='metal',notes='One true-arc half shell; the game mesh is a 5-sided strip cut into six coloured bands, printed ridges left out.')
