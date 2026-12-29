from shroud import *
import sys
N=32;th=2*np.pi*np.arange(N)/N;f=circle_scale(N)
Rt=lambda q:41.93-(41.93-36.65)*(q-1.5)/(134-1.5)
from scipy.interpolate import PchipInterpolator
D=PchipInterpolator([0,5,12,20,28,38,60,80,100,112,123,131,134],[0,.9,4.6,9.2,12.6,13.9,12.8,11.0,10.2,8.9,6.0,1.4,0])
D0=D;_q=np.arange(-40,180,.5);_g=np.exp(-.5*(np.arange(-40,40.5,.5)/6.5)**2);_g/=_g.sum();_d=np.convolve(np.array([D0(np.clip(v,0,134)) if 0<v<134 else (-.0 if v<=0 else 0.) for v in _q]),_g,'same')
_s=lambda u:(lambda u:u*u*(3-2*u))(np.clip(u,0,1))
_a,_b=np.interp([0,134],_q,_d);D=lambda q:max(0.,np.interp(q,_q,_d)-_a*_s(1-q/24)-_b*_s((q-94)/40)*1.) if q>1 else 0.
def w(t):
    t=abs((t+np.pi)%(2*np.pi)-np.pi);u=np.clip((np.radians(68)-t)/np.radians(45),0,1);return u*u*(3-2*u)
def tube(q,r=None):
    r=Rt(q) if r is None else r;return np.stack([f*r*np.cos(th)+D(q)*w(th),f*r*np.sin(th),np.full(N,float(q))],1)
rows=[tube(0,41.15),tube(1.6,41.85)]+[tube(q) for q in(4.5,11,20,29,38,48,59.5,70.,81,92.5,103,113,122,129,134)]
s0,s1=8,11                                   # rows round the stalk opening (3 cells long)
neck=tube(134)
# rear end: rounded rectangle, corner radius 8, cut as in the mesh
cr=8.;hx,ut,ub=48.2,62.8,-31.
def rect(j):
    k=j%N;q=k//8;i=k%8;sx=1 if q in(0,3) else -1;sy=1 if q<2 else -1;i=i if q%2==0 else 8-i          # i: 0 side middle .. 4 corner .. 8 top/bottom middle
    e=ut if sy>0 else ub;m=.5*(ut+ub)-0*1.;y0=0.;tan=e-sy*cr
    if i<=3:return sx*hx,y0+(tan-y0)*i/3
    if i==4:c=cr*(1-1.06*np.sqrt(.5));return sx*(hx-c),e-sy*c
    return sx*(hx-cr)*(8-i)/3,e
sr=np.poly1d(np.polyfit([62.8,25,-31],[169,188.6,230.4],2))
end=np.array([[*rect(j),0] for j in range(N)]);end[:,2]=sr(end[:,1])
arch=[]
for j in range(N):
    t=th[j];cs,sn=np.cos(t),np.sin(t);m=.5*neck[j]+.5*end[j]
    if sn>=-1e-9:
        p=2/2.25;x=44.6*np.sign(cs)*abs(cs)**p;y=22+40*abs(sn)**p;A=np.array([x,y,157+(62-y)*.30]);u=np.clip(sn/.5,0,1);u=u*u*(3-2*u);m=(1-u)*m+u*A
    arch.append(m)
arch=np.array(arch)
for _ in range(1):arch=.5*arch+.25*(np.roll(arch,1,0)+np.roll(arch,-1,0))
mix=lambda a,b,t:a*(1-t)+b*t
boot=[mix(neck,arch,.33),mix(neck,arch,.7),mix(arch,end,.08),mix(arch,end,.5),end]
c=Cage('steering column shroud');X=wor(np.array(rows+boot));I=np.array(c.pts(X)).reshape(len(X),N)
# opening for the stalk: 3 x 3 cells, two rings so that the poles stay off its edge
cols=[N-3,N-2,N-1,0,1];skip={(i,j) for i in range(s0,s1) for j in(N-3,N-2,N-1,0)};c.faces(I,wrap_v=True,skip=skip)
g=I[s0:s1+1][:,cols];rg=[*g[0,:4],*g[:3,4],*g[3,:0:-1],*g[:0:-1,0]];P=np.array(c.P)[rg]
C=P.mean(0);n=unit(xx+.0*up);e1=a;e2=np.cross(a,n)
def ring(hs,hu,rr):                              # rounded rectangle ring on the surface, 12 points
    out=[]
    for i in range(12):
        side,k=divmod(i,3);cor=lambda q:np.array([(-1,-1),(-1,1),(1,1),(1,-1)][q%4],float)
        A,B=cor(side)*[hs,hu],cor(side+1)*[hs,hu]
        p=A*(1-.0)-np.sign(A)*rr*.3 if k==0 else (A+(B-A)*(.33 if k==1 else .67))
        out.append(p)
    return np.array(out)
Pl=np.stack([(P-C)@a,(P-C)@up],1)
def onsurf(uv):
    q=c0*0;s_=(C-c0)@a+uv[0];u_=(C-c0)@up+uv[1];r=Rt(s_)*f;ang=np.arcsin(u_/r);return wor(np.array([r*np.cos(ang)+D(s_)*w(np.array([ang]))[0],u_,s_]))
print('hole ring local',Pl.round(1).tolist())
def ring(d,pull):
    H_=abs(Pl).max(0);q=Pl*(H_-d)/H_;k=(abs(Pl)>H_*.9).all(1);q[k]-=np.sign(Pl[k])*pull;return [onsurf(p) for p in q]
r1,r2=ring(1.7,.6),ring(3.4,1.6)
a1,a2=c.pts(r1),c.pts(r2);c.faces([rg,a1,a2],wrap_v=True);c.crease(a2,10,closed=True)
c.crease(I[len(rows)-1],10,closed=True,tag='neck')
ctr=lambda p:p-(c0+a*((p-c0)@a))+0*a
c.weld(1e-6);c.orient(lambda p:p-(c0+a*((p-c0)@a)+up*(12 if (p-c0)@a>140 else 0)))
V=((-.7,-.9,.6),(.8,.8,.5),(1,.1,.1))
if 'fast' in sys.argv:sheet(c,s,'shroud.png',views=V)
else:save(c,'steering',target=s,solid=2.0,material='leather',views=V,notes='Game boot is a handful of flat triangles with torn corners; drawn as a smooth hood from the round neck to a rounded rectangle. The ragged stalk cut-out is a clean rounded opening. Neck fold is one closed crease.')
if 'fast' in sys.argv:sheet(c,s,'shroud_c.png',views=((1,.1,.0),(-.5,-.2,1),(.3,1,.35)),crop=(c0+a*90,190))
