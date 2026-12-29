from rr import *
from hl import H
G='trim'
m=load('pillarTrim_a.fabric_001',pieces=[1]);B=A_((.9982,.0412,-.0438),(-.0353,.9914,.1262),(.0486,-.1244,.991));o=A_(278.,159.4,915.9)
W=lambda p,h:o+np.c_[p,np.broadcast_to(h,(len(p),))]@B
L3=lambda x,y,z:np.linalg.lstsq(np.c_[np.ones(len(x)),x,y,x*x,y*y],z,rcond=None)[0]
V=(m.vertices-o)@B.T;ev=lambda c,p:np.c_[np.ones(len(p)),p,p**2]@c
lo=V[(V[:,2]<1.9)&(V[:,2]<np.where(V[:,1]<-30,1.9,-2))];ct=L3(*V[V[:,2]>8.5].T);cl=L3(*lo.T)
Q=[(-173.8,-41.5),(174.2,-44.1),(174.2,41.2),(-169.6,46.2)];R=(5,5,31,16)
X=lambda x:(x+173.8)/348.
dent=lambda c:[(X(c-19.5),-1.2),(X(c-12.5),6.4),(X(c),7.6),(X(c+12.5),6.4),(X(c+19.5),-1.2)]
D0=[(f,-e) for f,e in dent(-121.5)+[(X(-35),0),(X(35),0)]+dent(121.8)]
P=(D0,(.45,),tuple(np.linspace(.06,.94,12)),(.55,));nx,ny=counts(P)
ring=lambda off,h:(lambda p:W(p,h(p)))(rring(Q,R,off,(0,0,0,0),P))
bot=lambda d:(lambda p:ev(cl,p)+d);top=lambda d:(lambda p:ev(ct,p)+d)
def und(p,g):p=p.copy();p[:,2]=np.minimum(p[:,2],H(p)-g);return p
c=Cage('sun visor left');I=loft(c,[ring(-16,bot(-.4)),ring(-7,bot(-.4)),ring(.8,bot(-.4)),und(ring(.8,top(.4)),1.6),und(ring(-7,top(.4)),1.2),und(ring(-16,top(.4)),1.2)])
capgrid(c,I[0],nx,ny);capgrid(c,I[-1],nx,ny);c.orient('out')
al=load('pillarTrim_a.fabric_001','pillarTrim_a.metalpainted_001',box=((90,90,890),(470,210,960)))
save(c,G,mirror_copy=True,target=m,material='fabric',views=('bottom',(-.3,-1,-.5),'top',(.3,1,-.6)),notes='Closed pad (the game mesh is open on top). Pad kept just clear of the headliner. Front edge has the two clip recesses.')
# hardware: two clips and two short rods per side
M='pillarTrim_a.metalpainted_001';h=Cage('sun visor clips left')
def clip(prof,x0):
    q=o+A_(x0+5,-44,12)@B;zh=(A_(q[0],q[1],H(q)[0])-o)@B.T;zh=zh[2]+2.2;print('headliner at',zh)
    a0=A_(*prof[2][0]);k=[max(0,(zh-11.6)/(23.2-11.6)),max(0,(zh-11.6)/(23.2-11.6))*.45];prof=[((tuple(map(tuple,a0+(A_(*prof[i][0])-a0)*k[i])),prof[i][1]) if i<2 else prof[i]) for i in range(5)]   # prof: [(front y,z),(back y,z)] levels in the visor frame, x0 = local x of one side
    rows=[]
    for (a,b),dx in prof:
        rows.append([o+A_(x+dx,*q)@B for x,q in((x0,a),(x0+5.1,a),(x0+10.2,a),(x0+10.2,((a[0]+b[0])/2,(a[1]+b[1])/2)),(x0+10.2,b),(x0+5.1,b),(x0,b),(x0,((a[0]+b[0])/2,(a[1]+b[1])/2)))])
    I=h.grid(rows,wrap_v=True);
    for k in(0,2,4,6):h.crease(I[:,k],10)
    h.crease(I[0],10,closed=True);h.crease(I[-1],3,closed=True);h.cap(I[0]);h.cap(I[-1])
hook=lambda s_,z_,d:[(((-36.9+s_,23.2+z_),(-51.1+s_,25.4+z_)),0),(((-38.6+s_,17+z_),(-51.3+s_,18.4+z_)),-.1*d),(((-39.9+s_,11.6+z_),(-46.2+s_,14.+z_)),-.2*d),(((-40.6+s_,8.6+z_),(-43.9+s_,9.8+z_)),-.2*d),(((-41.1+s_,5.2+z_),(-43.4+s_,5.4+z_)),0)]
clip(hook(0,0,1),117.1);clip(hook(1.4,-4.0,1),-129.9)
rd=Cage('sun visor rods left')
r=load(M,pieces=[7]).vertices,load(M,pieces=[9]).vertices
for v in r:
    q=(v-o)@B.T;a,b=[q[np.argsort(q[:,0])[k]].mean(0) for k in(slice(0,4),slice(4,8))];a,b=o+(a+A_(0,1.2,0))@B,o+(b+A_(0,1.2,0))@B;m_=o+A_((117.3+5.1) if (a-o)@B[0]>0 else -124.8,0,0)@B;d_=unit(b-a);k_=(m_-a)@d_;a,b=a+d_*(k_-23),a+d_*(k_+23);L=np.linalg.norm(b-a);cyl(rd,a,b,[(.9,0),(1.6,0),(1.6,L/2),(1.6,L),(.9,L)],n=8,sharp={1:10,3:10})
h.orient('out')
save(h,G,mirror_copy=True,target=load(M,pieces=[3,4]),material='metal',views=('bottom',(-.3,-1,-.5),(1,-.6,.3)),notes='Two mounting hooks; the rod runs through the hook. Tops cut 2 mm inside the headliner.')
rd.orient('out');save(rd,G,mirror_copy=True,target=load(M,pieces=[7,9]),material='metal',views=('bottom',(-.3,-1,-.5),(1,-.6,.3)),notes='Round rods, 3.2 mm (game: 4-sided); ends buried in the pad.')
sheet([c,h,rd],al,'v1.png',views=('bottom',(-.3,-1,-.5)),crop=((398,122,915),90))
