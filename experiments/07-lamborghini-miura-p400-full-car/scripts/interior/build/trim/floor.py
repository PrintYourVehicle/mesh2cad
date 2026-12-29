from k import *
G='trim'
# floor + bulkheads: rows = section (y,z,half width), columns = x lines
d=10;H=dict(x0=215,x1=254.5,x2=382,zt=212.3,y1=-541.);yb=440.9
s=unit((635.5-438.4+0.,578.2-90.));up=lambda t:(yb+s[0]*t,90.+s[1]*t)
xe=lambda z:627.1+1.9*(z-108.2)/260
R=[(-614.6,345,xe(345)),(-613,H['zt'],xe(212)),(-612.8,203.3,xe(203)),(-611.2,107.9+d,xe(118)),(-611.,107.9,627.1),(-611+d,107.6,626.9),(H['y1'],105.7,625.5),
 (-133,92.,615.8),(KY,89.6,614.4),(-13,89.7,613.4),(yb-d,90.,606.1),(yb,90.,605.9),(*up(d),605.7),(*up(506),600.5),(*up(521),600.5),(644.2,604.3,600.5)]
X0=[None,-215.,0.,215.,254.5,263.5,373.,382.,None]
c=Cage('floor carpet');X=np.array([[(-e if j==0 else e if j==len(X0)-1 else x,y,z) for j,x in enumerate(X0)] for y,z,e in R])
hole={(i,j) for i in range(1,5) for j in(4,5,6)}|{(5,j) for j in(3,4,5,6)}
I=c.grid(X,skip=hole)
# end tabs of the top flange with the curled ends
n=len(R);y3,z3=up(521);dz=604.3-z3
for sg,col in((-1,0),(1,len(X0)-1)):
    T=[[(sg*640,y3,z3),(sg*663,y3+.6,z3),(sg*675.,628.7,z3)],[(sg*640,644.4,604.4),(sg*663,646,605),(sg*672.8,638,606.8)]]
    J=np.array(c.pts(T)).reshape(2,3);c.faces(np.c_[[I[n-2,col],I[n-1,col]],J])
c.weld();c.orient(lambda p:np.array([0,0,200.])+np.array([0,-0.4*(p[1]+80),0]) if True else 0)
outline_corners(c)
# top corners of the opening are round (r ~9): no corner there
for x in(254.5,382.):
    i=near(c,(x,-613,H['zt']));c.co.discard(i)
t=load('floor_a.carpet_001',pieces=[0])
if __name__=='__main__':
    save(c,G,target=t,solid=3.0,material='carpet',views=('front34','rear34','top',(.2,.9,.8)),notes='Flat panels made truly flat: the game mesh bows the rear bulkhead 3.5 mm and peaks the hidden top edge of the front bulkhead 7 mm at the centre. Folds have a ~10 mm soft radius. Floor and front bulkhead share the pedal recess opening.')
    # recess box: 2.2 mm inside the carpet opening so that its 2 mm wall clears the carpet edge
    g=2.2;xa,xb,xc=215+g,254.5+g,382-g;xs=[xb,263.5,373,xc];zt=H['zt']-g;yf=H['y1']-g;yk=-641.;zb=90.
    P2=(-611+d-0.,107.6);AA=(-611.,107.9);P1=(-611.2,107.9+d);Z=[203.3,zt]
    b=Cage('pedal recess box');grid=lambda M:b.grid(np.array(M,float))
    # wall x=xc and x=xb: rim path -> depth path
    grid([[(xc,yf,105.7),(xc,*P2),(xc,*AA),(xc,*P1),(xc,-612.8,203.3)],[(xc,yf,zb),(xc,P2[0],zb),(xc,yk,zb),(xc,yk,P1[1]),(xc,yk,203.3)]])
    P2b=(P2[0]+g,107.6)
    grid([[(xb,*P2b),(xb,*AA),(xb,*P1),(xb,-612.8,203.3)],[(xb,P2[0],zb),(xb,yk,zb),(xb,yk,P1[1]),(xb,yk,203.3)]])
    b.P=[[p[0],p[1],p[2]] for p in b.P]
    # step wall, left wall, front wall
    grid([[(xa,*P2b),(xb,*P2b)],[(xa,P2[0],zb),(xb,P2[0],zb)]])
    grid([[(xa,yf,105.7),(xa,*P2b)],[(xa,yf,zb),(xa,P2[0],zb)]])
    xl=[xa]+xs
    grid([[(x,yf,105.7) for x in xl],[(x,yf,zb) for x in xl],[(x,P2[0],zb) for x in xl]])
    grid([[(x,P2[0],zb) for x in xs],[(x,yk,zb) for x in xs],[(x,yk,P1[1]) for x in xs],[(x,yk,203.3) for x in xs],[(x,yk,zt) for x in xs]])
    ring=[(xb,203.3),(xb,zt),(263.5,zt),(373,zt),(xc,zt),(xc,203.3)]
    grid([[(x,-612.8 if z<205 else -613,z) for x,z in ring],[(x,yk,z) for x,z in ring]])
    b.weld();b.orient(lambda p:np.array([300,-590,140])-p)
    # folds
    for q in ([(x,yf,zb) for x in xl],[(xc,yf,zb),(xc,P2[0],zb),(xc,yk,zb),(xc,yk,P1[1]),(xc,yk,203.3),(xc,yk,zt),(373,yk,zt),(263.5,yk,zt),(xb,yk,zt),(xb,yk,203.3),(xb,yk,P1[1]),(xb,yk,zb),(xb,P2[0],zb),(xa,P2[0],zb),(xa,yf,zb)],
              [(x,yk,zb) for x in xs],[(xa,yf,zb),(xa,yf,105.7)],[(xc,yf,zb),(xc,yf,105.7)],[(xa,P2[0],zb),(xa,*P2b)],[(xb,P2[0],zb),(xb,*P2b)]):b.crease(path(b,q),3 if len(q)>2 else 10)
    for q in((xa,yf,105.7),(xc,yf,105.7),(xa,*P2b),(xb,*P2b)):b.corner(near(b,q))
    save(b,G,target=load('floor_a.metalpainted_001'),solid=2.0,material='metal',views=((.3,1,.8),(-.7,.8,.5),'front34',(1,.8,.6)),notes='Set 2.2 mm inside the carpet opening on every side (even gap); hidden double skins of the game mesh dropped.')
    # tunnel side carpet
    yt=[-614.,-540,-450,-360,-270,-133,KY,-13,408.3];zt_=[318.4,299.2,277.2,260.,250.2,250.1,250.1,250.1,250.1]
    yb_=[-611.,-540,-450,-360,-270,-133,KY,-13,441.3];zb_=[108.1,105.7,102.5,99.4,96.4,92,89.8,89.9,90.4]
    u=Cage('tunnel side carpet left');u.grid([[(137.3,y,z) for y,z in zip(yb_,zb_)],[(137.3,y,z) for y,z in zip(yt,zt_)]]);u.orient(lambda p:(1,0,0));outline_corners(u)
    save(u,G,mirror_copy=True,target=load('floor_a.carpet_001',pieces=[2]),solid=3.0,material='carpet',views=('left','front34',(1,-.6,.5)),notes='Flat strip; top edge is one smooth curve instead of 9 facets.')
