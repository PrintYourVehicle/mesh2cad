from loc import *
from panel import A,uA,CEN,SW,SV
import sys
C=W(CEN);G=lambda k,x,y,h:C[k]+x*EX+y*uA+h*A            # gauge frame: across, up, along the gauge axis (h>0 = towards the driver)
MGL='CenterStackStructure_a.blkplastic_mgl';BIG=[0,1,2];CLK=3
what=sys.argv[1:]
mgl=load(MGL,pieces=range(6));tc=mgl.triangles_center;kk=np.argmin([np.linalg.norm(tc-c,axis=1) for c in C],0);hh=((tc-C[kk])*A).sum(1);rr=np.linalg.norm((tc-C[kk])-hh[:,None]*A,axis=1)
def sub(mask):
    t=mgl.copy();t.update_faces(mask);t.remove_unreferenced_vertices();return t
def disc(c,o,a,R,h0,h1,n=16,dome=0.,edge=10,inner=.72):
    """closed solid disc about axis a: flat back at h0, front at h1 (extra ring in the flat before the cap); edge crease at the front"""
    I=c.revolve([(R*inner,h0),(R,h0),(R,h1),(R*inner,h1+dome*.75)],o,a,n=n,sharp={1:10,2:edge});c.cap(I[0]);c.cap(I[-1],dome=dome*.35);return I
def plate(c,P2,Q,h0,h1,frame,corners):
    """closed flat solid from a planar quad layout with limit points P2 (outline sharp, corners sharp)"""
    P2=np.asarray(P2,float);n=len(P2);a=c.pts(np.array([frame(x,y,h1) for x,y in P2]));b=c.pts(np.array([frame(x,y,h0) for x,y in P2]))
    E=collections.Counter(tuple(sorted(e)) for q in Q for e in zip(q,q[1:]+q[:1]))
    for q in Q:
        c.F.append([a[v] for v in q]);c.F.append([b[v] for v in q[::-1]])
        for u,v in zip(q,q[1:]+q[:1]):
            if E[tuple(sorted((u,v)))]==1:c.F.append([a[v],a[u],b[u],b[v]]);c.crease([a[u],a[v]]);c.crease([b[u],b[v]])
    for v in corners:c.crease([a[v],b[v]]);c.corner([a[v],b[v]])
def capids(P,ids):
    """2D: close a ring of 16 point indices with a 4x4 quad grid (Coons points added to P); returns quads"""
    r=ids;g=-np.ones((5,5),int)
    for t in range(4):g[0,t]=r[t];g[t,4]=r[4+t];g[4,4-t]=r[8+t];g[4-t,0]=r[12+t]
    B=lambda a,b:np.array(P[g[a,b]])
    new={}
    for i in (1,2,3):
        for j in (1,2,3):
            u,v=i/4,j/4;new[i,j]=(1-u)*B(0,j)+u*B(4,j)+(1-v)*B(i,0)+v*B(i,4)-((1-u)*(1-v)*B(0,0)+(1-u)*v*B(0,4)+u*(1-v)*B(4,0)+u*v*B(4,4))
    for (i,j),p in new.items():g[i,j]=len(P);P.append(tuple(p))
    return [[int(g[i,j]),int(g[i+1,j]),int(g[i+1,j+1]),int(g[i,j+1])] for i in range(4) for j in range(4)]
def ringed(P,ids,o,f=.72):
    n=len(ids);k=[]
    for i in ids:k.append(len(P));P.append(tuple(np.asarray(o)+f*(np.array(P[i])-o)))
    return k,[[ids[i],ids[(i+1)%n],k[(i+1)%n],k[i]] for i in range(n)]
def hand(ang,hubR,arms):
    """2D quad layout of a clock hand: round hub (16 points, inner ring, 4x4 cap) with tapered arms.
    arms: [(dir +1/-1, length, tip half width, disc radius or 0, half span in 22.5 deg steps)]"""
    t=ang+np.pi/8*np.arange(16);P=[(hubR*np.cos(x),hubR*np.sin(x)) for x in t];hub=list(range(16));k,Q=ringed(P,hub,(0,0),.55);Q+=capids(P,k);co=[]
    for s,Ln,w,rd,m in arms:
        c0=0 if s>0 else 8;pr=[(c0+j)%16 for j in range(-m,m+1)];co+=[pr[0],pr[-1]];d=np.array([np.cos(ang),np.sin(ang)])*s;e=np.array([-d[1],d[0]])
        q0=np.array([P[i] for i in pr]);an=np.pi/8*np.arange(-m,m+1)
        end=np.array([d*Ln+e*w*j/m for j in range(-m,m+1)]) if not rd else np.array([d*Ln-d*rd*np.cos(x)+e*rd*np.sin(x) for x in an])
        for f in (.5,1):
            ids=list(range(len(P),len(P)+len(pr)));P+=[tuple(p) for p in q0+(end-q0)*f];Q+=[[pr[i],ids[i],ids[i+1],pr[i+1]] for i in range(len(pr)-1)];pr=ids
        co+=[pr[0],pr[-1]]
        if rd:                                     # small round counterweight; its ring shares the arm's end points
            o=d*Ln;r=list(pr)
            for j in range(m+1,16-m):x=np.pi/8*j;r.append(len(P));P.append(tuple(o-d*rd*np.cos(x)+e*rd*np.sin(x)))
            k,q=ringed(P,r,o);Q+=q+capids(P,k)
    out=[]
    for q in Q:
        p=np.array([P[v] for v in q]);ar=np.dot(p[:,0],np.roll(p[:,1],-1))-np.dot(p[:,1],np.roll(p[:,0],-1));out.append([int(v) for v in(q if ar>0 else q[::-1])])
    return P,out,co
def outline_only(c):
    """Limit OUTLINE through the points; flat interior points stay where they are (interpolating them too can fold the flat)."""
    P0=[list(p) for p in c.P];cr={v for e in c.cr for v in e};r=interpolate(c);r.P=[r.P[v] if v in cr else P0[v] for v in range(len(P0))];return r
def dome(c,o,a,R,h0,h1,rise,n):
    """closed round head: flat back at h0, short wall to h1, spherical dome of height `rise` (heights solved so that the limit surface is the sphere)"""
    d=Cage('d');I=d.revolve([(R*.72,h0),(R,h0),(R,h1),(R*.8,h1),(R*.52,h1)],(0,0,0),(0,0,1),n=n,sharp={1:10,2:10});d.cap(I[0]);k0=len(d.P);d.cap(I[-1]);free=np.array(list(I[3])+list(I[4])+list(range(k0,len(d.P))))
    S=(R*R+rise*rise)/(2*rise);X,Tri,T,*_=limit(d,4);T=T.tocsr();z=X[:,2];top=z>h1-1e-6;P=np.array(d.P);goal=h1+np.sqrt(np.maximum(S*S-(X[top,:2]**2).sum(1),0))-(S-rise)
    M=T[top].toarray();x=np.linalg.lstsq(M[:,free],goal-M[:,I[2]].sum(1)*h1,rcond=None)[0];P[free,2]=x;e=np.abs((T@P)[top,2]-goal).max();print('dome error mm',round(e,4))
    ex=unit(np.cross(a,(1,0,0)) if abs(a[0])<.9 else np.cross(a,(0,1,0)));ey=np.cross(a,ex);d.P=[list(o+ex*p[0]+ey*p[1]+a*p[2]) for p in P];c.add(d)
V1=[tuple(A),tuple(A+.8*EX+.3*UP)]
def shots(c,t,f,k,w=60):sheet(c,t,f,views=V1,crop=(C[k],w))
if 'bezels' in what:
    c=Cage('gauge bezels')
    for k in range(6):
        big=k in BIG;ro=26.64 if big else 24.635;ri=22.24 if big else 20.23;st=20.1 if big else 18.2;fl=-3.19 if k==CLK else -4.85
        pr=[(ro,-5.6),(ro,0.),((ro-1.75),2.45),(ri+1.9,2.45),(ri,0.),(ri,-2.61),(st,-2.61),(st,-5.6)]
        c.revolve(pr,C[k],A,n=16,wrap_u=True,sharp={0:10,1:10,2:3,3:3,4:3,5:10,6:10,7:10})
    c.orient('out');t=sub((hh>-2.7)&(rr>17.8));save(c,'stack',target=t,material='metal',views=[tuple(A),tuple(A+.8*EX+.3*UP),tuple(-A+.5*EX)],notes='Game bezels are 24-gons; ours are true circles, closed rings with a back.');shots(c,t,'b1.png',4)
if 'dials' in what:
    c=Cage('gauge dials')
    for k in range(6):disc(c,C[k],A,20.05 if k in BIG else 18.15,-5.55,-3.19 if k==CLK else -4.85)
    c.orient('out');t=sub((hh<-3.0)&(rr<17.9));save(c,'stack',target=t if len(t.faces) else None,material='dial',views=[tuple(A),tuple(A+.8*EX+.3*UP)],notes='Plain flat discs, no print.')
if 'covers' in what:
    c=Cage('gauge half covers')
    for k in range(6):
        if k==CLK:continue
        R=20.0 if k in BIG else 18.1;y0=-3.4 if k in BIG else -2.93;a0=np.arcsin(-y0/R);tot=np.pi-2*a0
        # straight top edge (5 points); arc of 13 points, closer together towards the two corners so that it stays a true circle
        u=np.linspace(0,1,13);fr=.65*(.5-.5*np.cos(np.pi*u))+.35*u;th=-np.pi+a0+tot*fr;arc=np.c_[R*np.cos(th),R*np.sin(th)]
        g=np.zeros((5,5,2));g[0]=np.c_[np.linspace(arc[0,0],arc[-1,0],5),np.full(5,y0)];g[1:5,0]=arc[1:5];g[4,1:4]=arc[5:8];g[1:5,4]=arc[8:12][::-1]
        for i in (1,2,3):
            for j in (1,2,3):w=(i/4)**1.3;g[i,j]=g[0,j]*(1-w)+g[4,j]*w
        I=np.arange(25).reshape(5,5);Q=[[int(I[i,j]),int(I[i+1,j]),int(I[i+1,j+1]),int(I[i,j+1])] for i in range(4) for j in range(4)]
        plate(c,g.reshape(-1,2),Q,-3.05,-2.6,lambda x,y,h,k=k:G(k,x,y,h),[0,4])
    c=outline_only(c);c.orient('out');X=limit(c)[0]-C[1];X=X[np.linalg.norm(X,axis=1)<25];r=np.hypot(X@EX,X@uA);r=r[(r>19.5)&(X@uA<-3.6)];print('arc radius',r.min(),r.max());save(c,'stack',target=load('CenterStackStructure_a.plastic_embossed_002'),material='plastic',views=V1,notes='The plate over the lower half of five dials; hides the needle roots. Printed window left out.');shots(c,load('CenterStackStructure_a.plastic_embossed_002'),'c1.png',1)
if 'needles' in what:
    c=Cage('gauge needles');nd={'water_a':0,'oilPress_a':1,'oilTemp_a':2,'fuel_a':4,'voltage_a':5};T=[]
    for f,k in nd.items():
        m=load(f+'.gauge_needle_002');T.append(m);g=np.c_[(m.vertices-C[k])@EX,(m.vertices-C[k])@uA];o=g.mean(0);d=np.linalg.svd(g-o)[2][0];d=d*np.sign(d[1]);e=np.array([d[1],-d[0]]);s=(g-o)@d
        rows=[]
        for q in (s.min(),0,s.max()):                       # flat-topped blade: 1.65 mm wide, 0.6 mm deep; root under the half cover
            wq=.82-.27*(q-s.min())/np.ptp(s);p=o+d*q;rows.append([G(k,*(p+e*x),h) for x,h in((-wq,-3.95),(wq,-3.95),(wq*.45,-3.3),(-wq*.45,-3.3))])
        I=c.grid(rows,wrap_v=True)
        for j in range(4):c.crease(I[:,j])
        for r in (I[0],I[-1]):c.faces([[r[0],r[1]],[r[3],r[2]]]);c.crease(r,closed=True)
    hs=[load(n) for n in('hour_a.gauge_needle_002','minute_a.gauge_needle_002','second_a.gauge_needle_002_RED')];T+=hs
    F=lambda x,y,h:G(CLK,x,y,h)
    hr=np.arctan2(8.22,-6.08);mi=np.arctan2(.14,14.1);se=np.arctan2(8.4,12.45)
    for ang,R,arms,h0,h1 in((hr,2.5,[(1,10.2,.5,0,4)],-3.1,-2.2),(mi,2.5,[(1,14.1,.45,0,2)],-2.1,-1.6),(se,1.4,[(1,15.0,.25,0,1),(-1,8.2,.42,1.1,1)],-1.5,-1.0)):
        P,Q,co=hand(ang,R,arms);plate(c,P,Q,h0,h1,F,co)
    c=outline_only(c);c.orient('out');t=trimesh.util.concatenate(T);save(c,'stack',target=t,material='needle',views=V1,notes='Flat bevelled blades; clock with hour, minute and second hand, each a closed solid.')
    shots(c,t,'n1.png',CLK,34);shots(c,t,'n2.png',1,34)
if 'switches' in what:
    c=Cage('stack switches');t=load('CenterStackBezels_a.chrome');F=np.pi/6*np.arange(12);f=circle_scale(12)
    for x in SW:
        o=W((x,SV,0))[0];hexr=np.where(np.arange(12)%2==0,5.37,5.37*np.cos(np.pi/6));ci=lambda r,h:[o+EX*r*f*np.cos(q)+UP*r*f*np.sin(q)+N*h for q in F];hx=lambda h:[o+EX*r*np.cos(q)+UP*r*np.sin(q)+N*h for q,r in zip(F,hexr)]
        I=c.grid([hx(0),hx(3.5),ci(4.25,4.3),ci(3.4,4.3),ci(1.85,2.35),ci(1.85,0)],wrap_u=True,wrap_v=True)
        for r in I:c.crease(r,closed=True)
        for j in range(0,12,2):c.crease(I[:2,j])
    c.orient('out');save(c,'stack',target=t,material='chrome',views=[tuple(N),tuple(N+.9*EX+.5*UP)],notes='In the game mesh these are hexagon nuts with a conical bore and a small lamp, not toggles. Nut stands on the panel (game: sunk 1 mm into it).')
    sheet(c,t,'s1.png',views=[tuple(N),tuple(N+.9*EX+.5*UP)],crop=(W((SW[1],SV,2))[0],16))
    c=Cage('stack switch lamps')
    for x in SW:
        dome(c,W((x,SV,0))[0],N,1.75,-2.5,2.2,.6,12)
    c.orient('out');save(c,'stack',material='plastic',views=[tuple(N),tuple(N+.9*EX+.5*UP)],notes='Domed lamp in each nut (flat green disc in the game mesh).')
    sheet(c,None,'l1.png',views=[tuple(N),tuple(N+.9*EX+.5*UP)],crop=(W((SW[1],SV,2))[0],8))
if 'knob' in what:
    t=load('CenterStackBezels_a.steel');c=Cage('stack clock knob');s=[q.vertices.mean(0) for q in sorted(t.split(only_watertight=False),key=lambda q:-q.area)];a=A
    o=s[1]-a*((s[1]-C[CLK])@a)
    I=c.revolve([(1.2,-2.55),(2.05,-2.55),(2.05,12.2),(5.05,12.2),(5.05,15.3),(3.6,15.3)],o,a,n=16,sharp={1:10,2:10,3:3,4:3});c.cap(I[0]);c.cap(I[-1]);c.orient('out')
    save(c,'stack',target=t,material='metal',views=[tuple(A),tuple(A+.8*EX+.3*UP),(1,0,0)],notes='Setting knob, one turned solid. Stem made parallel to the gauge axis and centred on the head (game stem is tilted 3 degrees).')
if 'screws' in what:
    t=load('CenterStackStructure_label_a.screw_002');c=Cage('stack screws')
    for x,v in((-107.95,203.3),(107.95,203.3),(-39.8,414.),(31.83,414.),(-105.2,335.),(104.6,335.)):
        dome(c,W((x,v,0))[0],N,3.4,0,.45,.95,12)
    c.orient('out');save(c,'stack',target=t,material='metal',views=[tuple(N),tuple(N+.9*EX+.5*UP)],notes='Domed heads sitting on the panel; the game has flat decals floating 0.2 to 1.2 mm above it.')
    sheet(c,t,'w1.png',views=[tuple(N),tuple(N+.9*EX+.5*UP)],crop=(W((-107.95,203.3,0))[0],12))
