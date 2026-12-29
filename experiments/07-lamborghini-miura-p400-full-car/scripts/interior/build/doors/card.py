from common import *
from scipy.sparse.linalg import splu
LW=9.0
lip=ringpts(EP.buffer(LW,quad_segs=32));ed=ringpts(EP)
def cross_circle(P,r,near):
    """point of closed polyline P on circle radius r closest to 'near'"""
    Q=np.vstack([P,P[:1]]);d=np.hypot(*(Q-CEN).T)-r;o=[]
    for i in np.where(d[:-1]*d[1:]<=0)[0]:t=d[i]/(d[i]-d[i+1]);o.append(Q[i]*(1-t)+Q[i+1]*t)
    return min(o,key=lambda p:np.hypot(*(p-near)))
def along(P,a,b,fr,short=True):
    """points at fractions fr along closed polyline P from a to b (shorter way, or the way that is not shorter)"""
    Q=np.vstack([P,P[:1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];T=s[-1];l=LineString(Q)
    sa,sb=l.project(Point(*a)),l.project(Point(*b));d=(sb-sa+T/2)%T-T/2
    if not short:d=d-np.sign(d)*T
    t=(sa+np.asarray(fr)*d)%T;return np.stack([np.interp(t,s,Q[:,i]) for i in range(2)],1)
c=Cage('door card left')
PL=[];DEP=[];FIX=[]
def V(p,dep=0,fix=True):
    PL.append(np.asarray(p,float));DEP.append(float(dep));FIX.append(fix);return len(PL)-1
# ---- dish: closed ring 1 (floor) then partial rings
nA=12            # front spokes cells
D0=4.2
radii=[89.5,96.5,103.5,110.5,118.0,127.0];depc=[D0,D0,D0*.5,0,0,0]     # control depths
T1n=np.array([-100,480.]);T2n=np.array([-95,314.])
def ringarc(r,dep):
    a=cross_circle(lip,r,T1n) if r>90 else CEN+0;return a
RG=[]
for r,dp in zip(radii,depc):
    if r<90:
        # corner points: where the lip leaves the dish floor circle, on the noses
        p1=lip[np.argmin(abs(ang(lip)-56)+abs(np.hypot(*(lip-CEN).T)-91))];p2=lip[np.argmin(abs(ang(lip)+50.5)+abs(np.hypot(*(lip-CEN).T)-91))]
    else:p1,p2=cross_circle(lip,r,T1n),cross_circle(lip,r,T2n)
    a1,a2=ang(p1),ang(p2)+360;t=np.linspace(0,1,nA+1);aa=np.radians(a1+(a2-a1)*t);pts=CEN+r*np.c_[np.cos(aa),np.sin(aa)];pts[0]=p1;pts[-1]=p2
    RG.append([V(p,dp) for p in pts])
r0=RG[0]
# rear arc of ring 1 = lip along the rib panel's front edge
m=along(lip,PL[r0[-1]],PL[r0[0]],np.linspace(0,1,5)[1:-1]);arc=[r0[-1]]+[V(p,D0) for p in m]+[r0[0]]
ring1=r0+arc[1:-1];assert len(ring1)==16
F=[]
def quads(I,skip=()):
    I=np.asarray(I)
    for i in range(I.shape[0]-1):
        for j in range(I.shape[1]-1):F.append([int(I[i,j]),int(I[i+1,j]),int(I[i+1,j+1]),int(I[i,j+1])])
quads(np.array(RG))
# inner floor ring + 4x4 cap
R1=[V(CEN+(np.array(PL[i])-CEN)*.72,D0) for i in ring1];quads(np.array([R1+[R1[0]],ring1+[ring1[0]]]))
k=4;G=-np.ones((5,5),int);rr=R1[2:]+R1[:2]
for t in range(4):G[0,t]=rr[t];G[t,4]=rr[4+t];G[4,4-t]=rr[8+t];G[4-t,0]=rr[12+t]
for i in range(1,4):
    for j in range(1,4):
        u,v=i/4,j/4;q=lambda a,b:PL[G[a,b]]
        G[i,j]=V((1-u)*q(0,j)+u*q(4,j)+(1-v)*q(i,0)+v*q(i,4)-((1-u)*(1-v)*q(0,0)+(1-u)*v*q(0,4)+u*(1-v)*q(4,0)+u*v*q(4,4)),D0,False)
quads(G)
RO=RG[-1]                   # outer ring, spokes 0..12 : 0 = T1 (top rear), 4 = top front, 8 = bottom front, 12 = T2
# ---- opening lip: top from T1 to rear corner C1, rear to C2, bottom to T2
C1=np.array([445.,474.]);C1=lip[np.argmin(np.hypot(*(lip-C1).T))]
C2=np.array([385.,314.]);C2=lip[np.argmin(np.hypot(*(lip-C2).T))]
nO=8;fO=np.array([.055,.12,.26,.43,.61,.80,.945])
liptop=[RO[0]]+[V(p) for p in along(lip,PL[RO[0]],C1,np.r_[fO,1])]
liprear=[liptop[-1]]+[V(p) for p in along(lip,C1,C2,np.array([.12,.47,.85,1]))]
fB=np.array([.12,.25,.39,.53,.67,.81,.94,1])
lb=[RO[12]]+[None]*nO;lb[nO]=liprear[-1]
for i,p in enumerate(along(lip,PL[RO[12]],C2,fB[:-1])):lb[i+1]=V(p)
# ---- opening strip to the groove bottom
strip_o=liptop+liprear[1:]+lb[-2:0:-1]+[RG[j][12] for j in range(5,-1,-1)]+arc[1:-1]+[RG[j][0] for j in range(0,5)]
EL=LineString(np.vstack([ed,ed[:1]]))
def to_e(p):
    q=EL.interpolate(EL.project(Point(*p)));return np.array([q.x,q.y])
GD=5.6
def depth_local(p):   # dish depth at a point (control sense)
    r=np.hypot(*(p-CEN));return np.interp(r,radii,depc)
s1=[];s2=[];s3=[]
gd={v:D0 for v in arc}
for e_ in(0,12):
    for j in range(len(RG)):gd[RG[j][e_]]=[D0,D0+.2,D0+.6,GD-.5,GD-.2,GD][j]
for v in strip_o:
    p=np.array(PL[v]);e=to_e(p);n=(p-e);d0=DEP[v];GD_=gd.get(v,GD)
    s1.append(V(e+n*.62,d0+(GD-d0)*.0));s2.append(V(e+n*.34,d0+(GD_-d0)*.45));s3.append(V(e,max(GD_,d0)))
n=len(strip_o)
for a,b in((strip_o,s1),(s1,s2),(s2,s3)):quads(np.array([a+[a[0]],b+[b[0]]]))
EDGE=s3
# ---- outer blocks. columns of the top strip: F0..F2, ring 4..0, O1..O8, S1.., horn
bot=lambda y:np.array([y,np.interp(y,bottom[:,0],bottom[:,1])])
fy=[-479.2,-415,-350]
ztop=lambda s:np.array(s)
TL=LineString(TOP);RL=LineString(REAR)
def on_top_y(y):
    if y<=TOP[0,0]+.3:return TOP[0].copy()
    i=np.where((TOP[:-1,0]-y)*(TOP[1:,0]-y)<=0)[0][0];t=(y-TOP[i,0])/(TOP[i+1,0]-TOP[i,0]);return TOP[i]*(1-t)+TOP[i+1]*t
ty=[-479.2,-415,-350,-286,-243,-212,-182,-159,-146.6,-131,-60,45,150,255,345,425]     # F0..2, ring4..0, O1..8
nS=2;nH=8
sT=TL.project(Point(*on_top_y(425)));sR=np.linspace(sT,TL.length,nS+nH+1)[1:]
tops=[on_top_y(y) for y in ty]+[np.array(TL.interpolate(s).coords[0]) for s in sR]
# rear outline: P0 where the opening line meets it, then up the horn
P0s=RL.project(Point(533,497));sH=np.linspace(P0s,RL.length,nH+1);rearH=[np.array(RL.interpolate(s).coords[0]) for s in sH]
P0=V(rearH[0]);S1=V((np.array(PL[liptop[-1]])+rearH[0])/2,0,False)
leftrows=np.linspace(0,1,1)
f_up=[V([-479.2,474]),V([-415,474],0,False),V([-350,476],0,False)]
line0=f_up+[RO[4],RO[3],RO[2],RO[1],RO[0]]+liptop[1:]+[S1,P0]+[V(p) for p in rearH[1:]]
assert len(line0)==len(tops),(len(line0),len(tops))
# roll: width and depth along the top edge
sv=np.array([TL.project(Point(*p)) for p in tops]);zz=np.array([p[1] for p in tops]);yy=np.array([p[0] for p in tops])
mw=np.where(yy>430,np.interp(zz,[640,700,760,810,857],[18,15,9.5,6.5,5]),18.)
exT=np.interp(np.arange(len(TOP)),np.arange(len(TOP)),np.zeros(len(TOP)))
tl=cKDTree(A.vertices[:,1:])
Lx=np.array([[*q] for q in L]);amp_y=[];
Btop=B(L[:24][:, :]);la=[(TL.project(Point(*q)),x-b) for q,x,b in zip(L,LX,B(L)) if outer_d(q,TOP)[0]<6];la=np.array(sorted(la))
from scipy.ndimage import gaussian_filter1d
g=np.linspace(0,TL.length,400);am=gaussian_filter1d(np.interp(g,la[:,0],la[:,1]),14,mode='nearest');amp=np.clip(np.interp(sv,g,am),.3,13.5);amp=np.where(yy>430,np.minimum(amp,np.interp(zz,[640,700,740,765,795,857],[14,10.5,8,6,3.8,.5])),amp);print('roll depth',amp.round(1))
def normal_in(i):
    s=sv[i];a=np.array(TL.interpolate(max(s-3,0)).coords[0]);b=np.array(TL.interpolate(min(s+3,TL.length)).coords[0]);t=unit(b-a);return np.array([t[1],-t[0]])
nT=3
rowsT=[line0]
inn=[]
for i,p in enumerate(tops):
    nn=normal_in(i)
    if i in(0,):nn=np.array([0,-1.])
    if i==len(tops)-1:nn=unit(rearH[-1]-p)
    inn.append(p+nn*mw[i])
# inside of the tight convex step corner the offset stays clean; at the concave bend it spreads
ins=OUT.buffer(-18,join_style=2);ins=ins.buffer(-9,quad_segs=24).buffer(9,quad_segs=24);IL=LineString(np.vstack([ringpts(ins),ringpts(ins)[:1]]))
sc=TL.project(Point(*kc));apex=np.array([-147.5+7.45,599.1]);sa=IL.project(Point(*apex));sg=np.sign(IL.project(Point(-100,599))-sa)
for i in range(len(tops)):
    d=sv[i]-sc
    if -60<d<70:e=np.sign(d)*(abs(d)-7.45*min(1,abs(d)/18));q=IL.interpolate((sa+sg*e)%IL.length);inn[i]=np.array([q.x,q.y])
foot=[V(p) for p in inn];mid=[V(tops[i]*.48+inn[i]*.52,amp[i]*.36) for i in range(len(tops))];edge=[V(tops[i],amp[i]) for i in range(len(tops))]
for j in range(1,nT):
    rowsT.append([V(np.array(PL[a])*(1-j/nT)+np.array(PL[b])*j/nT,0,i in(0,)) for i,(a,b) in enumerate(zip(line0,foot))])
rowsT[1][-1];
for j in(1,nT-1):   # both ends sit on the outline
    FIX[rowsT[j][-1]]=True;FIX[rowsT[j][0]]=True
rowsT+= [foot,mid,edge];quads(np.array(rowsT))
# front block: rows ring 4..8
fr=[f_up]
for j,k_ in enumerate([5,6,7,8]):
    z=[433,391,349,296][j];fr.append([V([-479.2,z]),V([-415,z],0,False),V([-350,z],0,False)])
quads(np.array([fr[j]+[RO[4+j]] for j in range(5)]))
# rear block: opening rear lip .. rear outline
C_=[liprear]
r0s=RL.project(Point(415,283));sr=np.linspace(P0s,r0s,5)
last=[P0]+[V(np.array(RL.interpolate(s).coords[0])) for s in sr[1:]]
midS=[S1]+[V((np.array(PL[a])+np.array(PL[b]))/2,0,False) for a,b in zip(liprear[1:],last[1:])]
quads(np.array([liprear,midS,last]))
# bottom block
bl=fr[-1]+[RO[8],RO[9],RO[10],RO[11],RO[12]]+lb[1:]+[midS[-1],last[-1]]
by=[-479.2,-415,-350,-285,-232,-180,-128,-76,-26,26,78,130,180,228,270,305,338,368.5];assert len(by)==len(bl)
be=[V(bot(y)) for y in by];nB=2
rb=[bl]
for j in range(1,nB):rb.append([V(np.array(PL[a])*(1-j/nB)+np.array(PL[b])*j/nB,0,i==0) for i,(a,b) in enumerate(zip(bl,be))])
FIX[rb[1][-1]]=True;PL[rb[1][-1]]=np.array(RL.interpolate(r0s/2).coords[0])
rb.append(be);quads(np.array(rb))
# ---- plan smoothing of the free points, then heights
PL=np.array(PL);DEP=np.array(DEP);FIX=np.array(FIX);N=len(PL)
nbr=collections.defaultdict(set)
for q in F:
    for a,b in zip(q,q[1:]+q[:1]):nbr[a].add(b);nbr[b].add(a)
for _ in range(300):
    for v in np.where(~FIX)[0]:PL[v]=.5*PL[v]+.5*PL[list(nbr[v])].mean(0)
c.P=np.c_[np.zeros(N),PL].tolist();c.F=F;c.weld(1e-6);assert len(c.P)==N
c.orient(lambda p:(-1,0,0))
corners=[edge[0],edge[-1],line0[-1],be[0],be[-1]];c.corner(corners)
Pc=np.c_[B(PL),PL]
c.P=Pc.tolist()
d_=c.json();T_=FS.limit_operator(N,d_['F'],d_['crease'],d_['corners'],2,FS._cs(d_))[0][:N].tocsr()
E_=collections.Counter(tuple(sorted(e)) for q in F for e in zip(q,q[1:]+q[:1]));bnd={v for e,n in E_.items() if n==1 for v in e}-set(s3)
P=Pc.copy();f16=circle_scale(16)
for j_ in range(len(RG)):                        # true circles: control radius corrected
    for v in RG[j_][1:-1]:P[v,1:]=CEN+(PL[v]-CEN)*f16
I_=np.array(sorted(bnd));O_=np.array(sorted(set(range(N))-bnd))
P[I_,1:]=splu(T_[I_][:,I_].tocsc()).solve(PL[I_]-T_[I_][:,O_]@P[O_][:,1:])
P[:,0]=splu(T_.tocsc()).solve(B(T_@P[:,1:]))
P[:,0]+=DEP                                         # features as control offsets: no overshoot
c.P=P.tolist()
import json as J;J.dump(c.json(),open('card.json','w'))
if __name__=='__main__':
    print(quality(c));X,Tri,*_=limit(c);print('selfx',selfx(X,Tri));tgt=load('doorCardLF_a.blkleather_bump_mgl',pieces=[0])
    sheet(c,tgt,'t_card.png',views=('right',(-1,.8,.5)),size=(1300,800))
