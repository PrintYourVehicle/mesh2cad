from itk import *
np.set_printoptions(precision=2,suppress=True,linewidth=160)
w=load('steeringWheel_a.wood_001');describe(w)
s=load('steeringWheel_a.chrome');describe(s)
b=load('steeringWheel_a.lam_badge_005');describe(b)
c,_,Vt=np.linalg.svd(w.vertices-w.vertices.mean(0),full_matrices=False);ax=Vt[2]*np.sign(Vt[2][1]);print('ax',ax,'bounds c',w.bounds.mean(0))
C=w.bounds.mean(0);x=unit(np.cross((0,0,1),ax));y=np.cross(ax,x);print('x',x,'y',y)
for m,n in((w,'wood'),(s,'chrome'),(b,'badge')):
    V=m.vertices-C;h=V@ax;r=np.hypot(V@x,V@y);print(n,'r',r.min(),r.max(),'h',h.min(),h.max(), 'xy c',(V@x).min(),(V@x).max(),(V@y).min(),(V@y).max())
V=w.vertices-C;h=V@ax;r=np.hypot(V@x,V@y);t=np.degrees(np.arctan2(V@y,V@x))
at=np.unique(np.round(t,1));print(len(at),at)
# section profiles at a set of angles
for a in np.arange(0,360,9.):
    d=np.cos(np.radians(a))*x+np.sin(np.radians(a))*y;n=np.cross(ax,d)
    P=[p for p in section(w,C,n) if ((p-C)@d).mean()>0]
    p=np.vstack(P);rr=(p-C)@d;hh=(p-C)@ax;print(a,'r',rr.min().round(2),rr.max().round(2),'h',hh.min().round(2),hh.max().round(2),len(P))
K=[(w.vertices,w.faces,(.6,.4,.3)),(s.vertices,s.faces,(.8,.8,.8)),(b.vertices,b.faces,(.8,.7,.3))]
ras.tile([[ras.render(K,v,(900,800),up=y) for v in(ax,-ax)],[ras.render(K,ax*.5+y,(900,800)),ras.render(K,-ax+x,(900,800))]]).save('l1.png')
