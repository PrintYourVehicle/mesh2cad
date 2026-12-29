from rr import *
from hl import H
G='trim';O='overheadConsole_a.'
t=load(O+'blkleather_mgl')
QT=[(-80.7,86.7),(80.7,86.7),(80.2,174.6),(-80.2,174.6)];QB=[(-81.2,91.2),(81.2,91.2),(80.1,166.6),(-80.1,166.6)];R=(3.5,)*4
P=((.33,.67),(.5,),(.33,.67),(.5,));nx,ny=counts(P);zt=lambda y:929.9+(y-86.7)*(950.6-929.9)/(174.6-86.7);z0=921.6
rt=rring(QT,R,0,(0,)*4,P);rb=rring(QB,R,0,(0,)*4,P)
c=Cage('overhead console');zt=lambda p:H(p)-.3;A=np.c_[rt,zt(rt)];Bm=np.c_[rb,np.full(len(rb),z0)]
fr=np.clip((rb[:,1]-91)/75,0,1);k=(.5-.18*fr)[:,None];mid=Bm+(A-Bm)*k
i1=rring(QB,(3.5,)*4,-8,(0,)*4,P);i0=rring(QT,(3.5,)*4,-8,(0,)*4,P);i2=rring(QB,(3.5,)*4,-18,(0,)*4,P)
I=loft(c,[np.c_[i0,zt(i0)-.4],A,mid,Bm,np.c_[i1,np.full(len(i1),z0)],np.c_[i2,np.full(len(i1),z0)]]);c.crease(I[1],10,closed=True);capgrid(c,I[0],nx,ny);capgrid(c,I[-1],nx,ny);c.orient('out')
save(c,G,target=t,material='leather',views=('bottom',(-.4,1,-.6),(-.6,-1,-.5),'left'),notes='Closed on top; the top edge follows the headliner (the game box pokes 2-5 mm through it).')
X=[-64.13,-37.9,-12.4,12.2,37.85,64.05];yc=146.35
b=Cage('switch bezels');d=Cage('switches')
for x in X:
    I=b.revolve([(5.3,922.6),(7.75,922.6),(7.75,919),(7.75,915.2),(6.5,914.9),(5.3,915.2)],(x,yc,0),(0,0,1),n=8,wrap_u=True,sharp={0:10,1:10,3:3,5:3})
    cyl(d,(x,yc,922.6),(x,yc,900),[(3.2,0),(5.1,0),(5.1,4),(5.1,7.0),(3.2,7.0)],n=8,sharp={1:10,3:3})
    xl=x-.23
    # lever: flat tapered bar, rounded tip
    rows=[[(xl+s_*.95,*q) for s_,q in((-1,a),(1,a),(1,e),(-1,e))] for a,e in(((139.6,921.6),(139.1,915.8)),((137.9,920.2),(137.6,914.4)),((124.2,909.),(127.2,905.6)),((122.0,907.2),(125.2,904.6)))]
    I=d.grid(rows,wrap_v=True)
    for k_ in range(4):d.crease(I[:,k_],3)
    d.crease(I[0],10,closed=True);d.crease(I[-1],3,closed=True);d.cap(I[0]);d.cap(I[-1])
b.orient('out');d.orient('out')
save(b,G,target=load(O+'chrome',pieces=range(3,9)),material='chrome',views=('bottom',(-.6,-1,-.5)),notes='Six true-round chrome rings.')
save(d,G,target=load(O+'metalpainted_001_GREY'),material='metal',views=('bottom',(-.6,-1,-.5),'left'),notes='Six grey switch faces, each a separate round disc, and six levers.')
l=Cage('switch guard bar');q=[(134.8,917.2),(136.4,915.4),(131.4,911.3),(129.8,913.0)]
q=[q[0],q[1],q[2],q[3]];I=l.grid([[(x,*p) for p in q] for x in(-63.15,-60,60,63.1)],wrap_v=True)
for k_ in range(4):l.crease(I[:,k_],3)
for e in(0,3):l.crease(I[e],10,closed=True);l.cap(I[e])
l.orient('out');save(l,G,target=load(O+'metalpainted_001_LIGHT'),material='metal',views=('bottom',(-.6,-1,-.5),'left'),notes='Light grey strip running behind the six levers.')
al=load(O+'blkleather_mgl',O+'chrome',O+'metalpainted_001_GREY',O+'metalpainted_001_LIGHT')
sheet([c,b,d,l],al,'c1.png',views=((-.6,-1,-.5),(-.5,.8,-.7),'left'),crop=((-45,135,920),85))
