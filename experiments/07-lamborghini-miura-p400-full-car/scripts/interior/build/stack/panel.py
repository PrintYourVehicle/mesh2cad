from loc import *
from scipy.interpolate import BSpline
A=unit([0,.9982,-.0601]);uA=np.array([0,-A[2],A[1]])
CEN=[(-75.58,365.42,-19.35),(-2.46,365.42,-19.35),(70.66,365.42,-19.35),(-73.36,285.05,-17.78),(-2.46,285.05,-17.78),(68.44,285.05,-17.78)]
RB=[26.645]*3+[24.64]*3
OP=[(377.2,32.95,36.45)]*3+[(295.75,30.9,33.75)]*3      # opening ellipse in the panel plane: centre v, half width, half height
SW=[-71.1,-35.1,-.1,35.37,71.2];SV=228.32;SR=4.0
XO=119.5;VT=423.4;VB=187.57;D=3.0;DEP=5.5;RC=16.
def corner_ctrl(R):
    """control offsets (a along the edges, o on the diagonal) so that the cubic B-spline outline has a round corner of radius R"""
    best=None
    for a in np.linspace(.6,1.3,71)*R:
        o=(6*R*(1-2**-.5)-a)/4
        P=np.array([[a+60,0],[a+36,0],[a+18,0],[a,0],[o,o],[0,a],[0,a+18],[0,a+36],[0,a+60]]);k=np.arange(13.);s=BSpline(k,P,3);t=np.linspace(4.,6,41)+0
        q=s(np.linspace(3.5,8.5,200));z=(q[:,0]<R)&(q[:,1]<R);e=abs(np.hypot(q[z,0]-R,q[z,1]-R)-R).max()
        if best is None or e<best[0]:best=(e,a,o)
    return best
if __name__=='__main__':
    m=load(TX,pieces=[0]);c=Cage('stack panel')
    gx=np.array([-113.,-94.5,-75.6,-57.3,-39.,-20.7,-2.46,15.8,34.1,52.4,70.66,92,113.]);g2=np.array([-113.,-93.5,-73.4,-55.6,-37.9,-20.2,-2.46,15.3,33.,50.7,68.44,91,113.])
    sx=np.array([-113.,-89,SW[0],-53.1,SW[1],-17.6,SW[2],17.6,SW[3],53.3,SW[4],89,113.])
    rows=[(417.6,gx),(397.5,gx),(377.2,gx),(356,gx),(335.4,(gx+g2)/2),(315,g2),(295.75,g2),(273,(g2+sx)/2),(250.,sx),(SV,sx),(207.,sx),(VB,sx)]
    X=np.array([[(x,v,0) for x in xs] for v,xs in rows]);X[0,0]=(-110,414.6,0);X[0,12]=(110,414.6,0);X[0,1,0]=-97;X[0,11,0]=97;X[1,0,1]=X[1,12,1]=400
    I=np.array(c.pts(W(X))).reshape(X.shape[:2]);hole=[(4*(k//3),4*(k%3),4) for k in range(6)]+[(8,1+2*k,2) for k in range(5)]
    c.faces(I,skip={(i+a,j+b) for i,j,n in hole for a in range(n) for b in range(n)})
    def rim(i,j,n):return [I[i,j+n-t] for t in range(n)]+[I[i+t,j] for t in range(n)]+[I[i+n,j+t] for t in range(n)]+[I[i+n-t,j+n] for t in range(n)]
    th=np.pi/4+2*np.pi*np.arange(16)/16;f=circle_scale(16);d=2.4
    for k,(i,j,n) in enumerate(hole[:6]):
        vc,a,b=OP[k];x0=CEN[k][0];el=lambda e:np.c_[x0+f*(a+e)*np.cos(th),vc+f*(b+e)*np.sin(th),0*th]
        bot=W(CEN[k])+f*RB[k]*(np.cos(th)[:,None]*EX+np.sin(th)[:,None]*uA);ed=W(el(0));l=np.linalg.norm(bot-ed,axis=1)[:,None];s=d/l
        R=[W(el(d)),ed,ed+(bot-ed)*s,ed+(bot-ed)*(1+s)/2,bot]
        c.faces([rim(i,j,n)]+[c.pts(r) for r in R],wrap_v=True)
    t8=np.pi/4+2*np.pi*np.arange(8)/8
    for x,(i,j,n) in zip(SW,hole[6:]):c.faces([rim(i,j,n),c.pts(W(np.c_[x+circle_scale(8)*SR*np.cos(t8),SV+circle_scale(8)*SR*np.sin(t8),0*t8]))],wrap_v=True)
    # rolled rim: left side up, over the top, right side down
    def line(ins):
        R=RC-ins;e,a,o=corner_ctrl(R);print('corner R',R,'error mm',round(e,3));x=XO-ins;y=VT-ins
        sv=[r[0] for r in rows];side=[(x,v) for v in sv[:1:-1]]+[(x,y-a)]
        top=[(q,y) for q in gx[2:11]]
        return [(-p,q) for p,q in side]+[(-x+o,y-o),(-x+a,y)]+top+[(x-a,y),(x-o,y-o)]+side[::-1]
    e0,e1=np.array(line(D)),np.array(line(0));z=lambda e,h:c.pts(W(np.c_[e,np.full(len(e),h)]))
    b0=list(I[::-1,0])+list(I[0,1:])+list(I[1:,12]);assert len(b0)==len(e0),(len(b0),len(e0))
    E=[z(e0,0),z(e1,0),z(e1,-D),z(e1,-DEP)];c.faces([b0]+E);c.corner([E[-1][0],E[-1][-1]])
    c.weld();c.orient(lambda p:N)
    save(c,'stack',target=m,solid=2.0,material='leather',views=[tuple(N),tuple(N+.9*EX+.5*UP),tuple(-N+.6*EX+.4*UP)],notes='Six recesses: true circle at the gauge, true ellipse in the panel. Rim rolled evenly all round (game mesh: chamfer of varying width on the sides). Holes for the switches added under the nuts.')
    sheet(c,m,'p_crop1.png',views=[tuple(N+.35*EX+.2*UP),tuple(N-.9*EX+.9*UP)],crop=(W((-95,395,-3))[0],70));sheet(c,m,'p_crop2.png',views=[tuple(N),tuple(N-.8*EX-.6*UP)],crop=(W((-85,215,-3))[0],80));sheet(c,m,'p_crop3.png',views=[tuple(N),tuple(N+.5*UP)],crop=(W((33,335,-3))[0],110))
