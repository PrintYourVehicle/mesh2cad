from loc import *
from scipy.interpolate import splprep,splev
m=load(TX,pieces=[1]);V=m.vertices[m.vertices[:,0]>0];V=V[np.argsort(-V[:,2])][:,1:]
q=L(np.c_[0*V[:,0],V]);q[0,2]=-2.25;q[1,2]=-2.25;q=np.vstack([q[:1],[[0,190,-2.25]],q[1:]])   # straight and clear of the 2 mm panel where it is hidden
P=W(q)[:,1:]
print(P)
main=P[:11]                                         # down to (-307.9,276.3): the big sweep
tck,u=splprep(main.T,s=1.2,k=3);t=np.linspace(0,1,400);S=np.array(splev(t,tck)).T
d1=np.array(splev(t,tck,1));d2=np.array(splev(t,tck,2));k=(d1[0]*d2[1]-d1[1]*d2[0])/np.hypot(*d1)**3;print('curvature 1/mm',k[::25].round(4));print('spline to mesh pts',np.abs(np.array(splev(u,tck)).T-main).max())
R=resample(S,at=np.linspace(0,.955,11))
def off(p,d):return np.asarray(p)+d
end=np.array([-280.4,262.3]);dn=unit(end-np.array([-282.6,268.3]))
s0=R[-1];t0=unit(R[-1]-R[-2])
K=np.array([-282.2,269.6])                          # virtual corner of the turned-down flange
rows=list(R)+[K-t0*2.6,K+dn*2.6,end]                # control rows; limit points for the sweep, control points for the fold
c=Cage('stack lower roll');xs=np.linspace(-116.2,116.2,7)
# solve in the profile plane first (rows), columns are straight lines: controls = same points at evenly spaced x
import scipy.linalg as sl
n=len(rows);T=np.zeros((n,n));rhs=np.array(rows)
for i in range(n):
    if 0<i<len(R):T[i,i-1:i+2]=[1/6,4/6,1/6]
    else:T[i,i]=1
ctl=np.linalg.solve(T,rhs)
I=c.grid([[(x,*r) for x in xs] for r in ctl]);c.corner([I[0,0],I[0,-1],I[-1,0],I[-1,-1]]);c.orient(lambda p:(0,1,.4) if p[2]>300 else (0,.3,1))
save(c,'stack',target=m,solid=2.0,material='leather',views=[(-.8,1,.3),(1,.15,.1),(0,1,.6)],notes='Hidden top end moved 1 mm forward so that it lies behind the 2 mm panel. Game polygon (12 facets) replaced by one smooth sweep.')
section_png(c,m,[((0,0,0),(1,0,0))],'r_sec.png');sheet(c,m,'r_crop.png',views=[(-.7,1,.6),(1,.3,.3)],crop=((110,-290,270),70))
