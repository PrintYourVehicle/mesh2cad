from v import *
A_=lambda *p:np.array(p,float)
def toward(a,b,d):a=A_(*a);b=A_(*b);return a+(b-a)*d/np.linalg.norm(b-a)
def lerp(P,Q,t):return [np.asarray(p,float)+(np.asarray(q,float)-np.asarray(p,float))*t for p,q in zip(P,Q)]
def near(c,p,tol=.05):
    d=np.linalg.norm(np.array(c.P)-np.asarray(p,float),axis=1);i=int(d.argmin());assert d[i]<tol,(p,d[i]);return i
def path(c,pts):return [near(c,p) for p in pts]
def outline_corners(c,ang=35,skip=()):
    """tag corners on the open outline where the control polygon turns more than ang"""
    E=collections.Counter(tuple(sorted(e)) for q in c.F for e in zip(q,q[1:]+q[:1]));nb=collections.defaultdict(list);sk={near(c,p) for p in skip}
    for (a,b),n in E.items():
        if n==1:nb[a].append(b);nb[b].append(a)
    P=np.array(c.P)
    for v,(a,b) in nb.items():
        if np.degrees(np.arccos(np.clip(unit(P[v]-P[a])@unit(P[b]-P[v]),-1,1)))>ang and v not in sk:c.corner(v)
# shared mitre lines (control points) of sill carpet / kick panel (M1) and sill carpet / b pillar (M2)
M1=[A_(627.1,-611.1,108.2),A_(623.9,-547.6,148.7),A_(626.6,-517.5,173.9),A_(649.9,-513.,174.9),A_(692.8,-508.95,174.95),A_(724.3,-506,175)]
M2=[A_(581.9,441.9,90.4),A_(592.,387.6,155.),A_(596.,372.9,178.2),A_(620.5,373.7,180.4),A_(664,373.7,180.5),A_(693,373.7,180.5)]
KY=-73.;SIDE=[(627.1,-611.1,108.2),(614.4,KY,89.9),(605.9,441.9,90.4)]

def coons(bot,top,left,right):
    """grid of points from 4 polylines; bot/top same count (u), left/right same count (v); parameters by arc length, averaged"""
    B,T,L,R=[np.array(p,float) for p in(bot,top,left,right)]
    par=lambda P:np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]/np.linalg.norm(np.diff(P,axis=0),axis=1).sum()
    ub,ut,vl,vr=map(par,(B,T,L,R));G=np.zeros((len(L),len(B),3))
    for j in range(len(L)):
        for i in range(len(B)):
            # u,v of the crossing point of the straight parameter lines
            u=ub[i];
            for _ in range(20):v=vl[j]+(vr[j]-vl[j])*u;u=ub[i]+(ut[i]-ub[i])*v
            G[j,i]=(1-v)*B[i]+v*T[i]+(1-u)*L[j]+u*R[j]-((1-u)*(1-v)*B[0]+u*(1-v)*B[-1]+(1-u)*v*T[0]+u*v*T[-1])
    return G
