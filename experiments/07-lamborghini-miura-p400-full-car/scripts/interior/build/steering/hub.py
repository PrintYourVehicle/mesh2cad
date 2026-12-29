from fr import *
hb=load('steeringWheel_a.chrome',pieces=[1]);bt=load('steeringWheel_a.lam_badge_005')
# hub axis: 1.5 deg off the wheel axis (measured from the flange plane)
P=L(hb.vertices);k=abs(np.hypot(P[:,0],P[:,1])-29.14)<.06;q=np.linalg.lstsq(np.c_[P[k,:2],np.ones(k.sum())],P[k,2],rcond=None)[0];n=unit([-q[0],-q[1],1.]);print('tilt',q)
A=unit(n[0]*x+n[1]*y+n[2]*ax);O=W([0,0,q[2]])                 # O = centre of the seat of the horn button
def dome(c,G,R,f,h0):
    """set cap points on a height function of the radius"""
    for i in G[1:-1,1:-1].ravel():
        p=np.array(c.P[i])-O;r=np.linalg.norm(p-A*(p@A));c.P[i]=(O+(p-A*(p@A))+A*f(r)).tolist()
c=Cage('steering wheel hub')
# (radius, height from the button seat): back, cylinder, rounded shoulder, sloping collar, seat
pr=[(37.6,-57.3),(38.6,-57.3),(39.55,-56.4),(39.55,-54.5),(39.55,-30),(39.55,-5.6),(39.5,-4.0),(38.9,-2.75),(37.8,-2.15),(34.,-1.15),(30.6,-.32),(29.4,0.),(28.2,0.)]
I=c.revolve(pr,O,A,n=16);GB=c.cap(I[0]);c.cap(I[-1])
for i in {int(v) for v in [*I[:4].ravel(),*GB.ravel()]}:p=np.array(c.P[i]);c.P[i]=(p+A*.1175*((p-O)@y)).tolist()   # back end is cut parallel to the column shroud
for i in range(len(c.P)):                                  # the tube runs along the wheel axis, only the collar plane is tilted
    p=np.array(c.P[i]);z=min(0,(p-O)@A);c.P[i]=(p+(ax-A)*z).tolist()
c.orient('out')
save(c,'steering',target=hb,material='chrome',views=(ax-.5*y,ax+x,-ax+.7*x+.5*y),notes='Closed solid (the game tube is hollow with no thickness). It passes through the centre of the spoke plate. Back end cut 5 deg off square so that it meets the column shroud evenly, as in the game mesh. Tube is on the wheel axis; the collar plane leans 1.5 deg, as in the game mesh.')
b=Cage('horn button')
Rs=(23.6**2+2.45**2)/(2*2.45);f=lambda r:5.45+2.45-(Rs-np.sqrt(Rs**2-r**2)) # crowned centre
pr=[(27.4,.02),(28.6,.02),(29.15,.5),(29.15,1.4),(29.15,2.3),(28.75,2.95),(27.85,3.35),(24.6,4.85),(23.75,5.3),(22.6,f(22.6)),(20.,f(20.)),(15.,f(15.))]
I=b.revolve(pr,O,A,n=16);G=b.cap(I[-1]);dome(b,G,15.,f,0);b.cap(I[0]);b.orient('out')
def crown(b,R=24.2):
    """Least squares: slide the crown's control points along the axis so that the LIMIT surface is the sphere cap."""
    X,_,T,*_=limit(b,4);h=lambda Q:(Q-O)@A;r=lambda Q:np.linalg.norm((Q-O)-np.outer((Q-O)@A,A),axis=1);P=np.array(b.P)
    mv=np.where((r(P)<R)&(h(P)>3))[0];k=np.where((r(X)<21.5)&(h(X)>3))[0];M=T[k][:,mv].toarray();dz=np.linalg.lstsq(np.vstack([M,1e-3*np.eye(len(mv))]),np.r_[f(r(X[k]))-h(X[k]),np.zeros(len(mv))],rcond=None)[0];P[mv]+=np.outer(dz,A);b.P=P.tolist()
    X=limit(b,4)[0];e=f(r(X[k]))-h(X[k]);print('crown error um',abs(e).max()*1000)
crown(b)
save(b,'steering',target=bt,material='plastic',views=(ax,ax-.8*y+.3*x,ax*.4+x),notes='Bull emblem left out on purpose.')
sheet([c,b],trimesh.util.concatenate([hb,bt]),'hub_c.png',views=(ax,ax*.7-y+.3*x,ax*.35+x),crop=(W([0,0,0]),95))
section_png(b,bt,[(W([0,0,0]),x)],'hs.png')
