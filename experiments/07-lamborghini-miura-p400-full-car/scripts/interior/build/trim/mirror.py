from rr import *
G='trim'
n_=unit((.412,.911,0));F=Frame((5.2,99.5,848.),(.911,-.412,0),(0,0,1))  # u right, v up, n = u x v -> towards the front (away from the eye)
s=np.sign(F.n@n_);  # +1 if F.n points to the rear (eye side)
Q=[(-80.3,-24.7),(79.9,-24.7),(70.9,23.6),(-71.6,23.6)];R=(4.5,4.5,8,8);bow=(.5,.7,2.1,.7);pts=((.22,.5,.78),(.5,),(.22,.5,.78),(.5,));nx,ny=counts(pts)
ring=lambda o,h,q=Q,r=R,b=bow:F(rring(q,r,o,b,pts),s*h)
gl=load('rearviewMirror_a.mirrorcenter');hs=load('rearviewMirror_a.blkplastic_lgl',pieces=[0]);pl=load('rearviewMirror_a.blkplastic_lgl',pieces=[1]);bs_=load('rearviewMirrorBase_a.blkplastic_lgl')
# housing: pocket floor, pocket wall, rounded lip, side, small step line, rounded back
c=Cage('rearview mirror')
rows=[(-6,-1.7),(-.8,-1.7),(-.1,-1.7),(.1,.4),(.7,2.3),(2.7,2.3),(3.1,1.4),(3.1,-3.),(3.1,-4.1),(2.4,-4.6),(2.6,-5.6),(1.6,-7.6),(-1.6,-9.1),(-9,-9.6),(-15,-9.6)]
I=loft(c,[ring(o,h) for o,h in rows]);capgrid(c,I[0],nx,ny);capgrid(c,I[-1],nx,ny);c.crease(I[2],10,closed=True);c.orient('out')
save(c,G,target=hs,material='plastic',views=((.2,1,0),(-.4,-1,.3),(1,.6,.5),'top'),notes='Closed housing with a pocket for the glass; pocket and inner wall are hidden behind the glass (not in the game mesh).')
g=Cage('mirror glass');I=loft(g,[ring(-6,-1.6),ring(-.5,-1.6),ring(-.5,.1),ring(-6,.1)]);capgrid(g,I[0],nx,ny);capgrid(g,I[-1],nx,ny)
for r in(1,2):g.crease(I[r],10,closed=True)
g.orient('out');save(g,G,target=gl,material='mirror',views=((.2,1,0),(-.4,-1,.3),(1,.6,.5)),notes='1.7 mm glass plate, 0.4 mm even gap to the housing lip. Flat.')
# mounting plate on the back + ball joint
p=Cage('mirror mounting plate');PQ=[(-39.2,-17.1),(36.2,-17.1),(29.9,14.8),(-31.9,14.8)];PR=(4.5,4.5,5,5);z=(0,0,0,0);r2=lambda o,h:F(rring(PQ,PR,o,z,pts),s*h)
I=loft(p,[r2(-5,-9.65),r2(0,-9.65),r2(0,-10.4),r2(-.2,-11.3),r2(-2.2,-11.35),r2(-6,-11.3)]);capgrid(p,I[0],nx,ny);capgrid(p,I[-1],nx,ny);p.crease(I[1],10,closed=True);p.orient('out')
save(p,G,target=pl,material='plastic',views=((-.4,-1,.3),(-1,-.5,.5),'top'))
b=Cage('mirror ball joint');a0=A_(-.3,71.5,848.);a1=A_(1.7,91.4,847.);L=np.linalg.norm(a1-a0);r=8.3;th=lambda t:(r*np.sin(np.radians(t)),L-r*np.cos(np.radians(t)))
I=b.revolve([(2.,3.6),(3.5,3.6),(3.5,5.5),(3.5,9),(3.7,11.6),(5.6,13.7),(7.9,16.8),(8.6,20.8),(7.9,24.3),(6.9,26),(4,26)],a0,a1-a0,n=12,sharp={1:10,9:10});b.cap(I[0]);b.cap(I[-1]);b.orient('out')
save(b,G,target=load('rearviewMirrorBase_a.blkplastic_lgl',box=((-20,75,830),(20,100,860))),material='plastic',views=((-.4,-1,.3),'left','top'),notes='Round ball and neck; the end faces are hidden inside the arm and the mounting plate.')
# stem: foot cone + tapered arm, one closed tube (round sections)
st=Cage('mirror stem');cen=[];n=12
T=[((0,106.4,929.3),(0,-.05,1),14.5,(1,.92)),((0,104.9,926.6),(0,0,1),11.8,(1,.93)),((0,103.2,923.8),(0,.08,1),9.2,(1,.96)),((0,101.2,920.5),(0,.2,1),7.6,(1,1)),((-.05,98.2,914.),(0,.38,.92),7.,(1,1)),((-.1,89.5,892.5),(0,.375,.927),6.2,(1,1)),((-.2,81,871.),(0,.375,.927),5.5,(1,1)),((-.3,74.6,855.),(0,.375,.927),4.9,(1,1)),((-.35,71.5,847.2),(0,.375,.927),4.4,(1,1)),((-.35,70.4,844.4),(0,.375,.927),2.6,(1,1))]
f=circle_scale(n);X=[]
for o,ax,rr,(kx,ky) in T:
    ax=unit(ax);x=A_(1,0,0);y=np.cross(ax,x);t=2*np.pi*(np.arange(n)+.5)/n;X.append([A_(*o)+f*rr*(kx*np.cos(q)*x+ky*np.sin(q)*y) for q in t])
# inset ring in the flat top
X.insert(0,[A_(*T[0][0])+(A_(*q)-A_(*T[0][0]))*.8 for q in X[0]])
I=st.grid(X,wrap_v=True);st.crease(I[1],10,closed=True);st.cap(I[0]);st.cap(I[-1]);st.orient('out')
save(st,G,target=load('rearviewMirrorBase_a.blkplastic_lgl'),material='plastic',views=((-.4,-1,.3),'left','front','rear34'),notes='Round where the game has 8-sided facets. The foot sits inside the overhead console; its hidden top 8 mm, which stuck out through the headliner, is left off.')
C=[c,g,p,b,st];al=trimesh.util.concatenate([gl,hs,pl,bs_]);sheet(C,al,'m1.png',views=((-.4,-1,.3),(.9,-.5,.4),(.3,1,.1)))
sheet([c,g],al,'m2.png',views=((.2,1,.3),(-.3,-1,.5)),crop=((-66,131,868),36))
