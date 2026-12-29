from common import *
import json as J
card=Cage.of(J.load(open('card.json')))
X,Tri,*_=limit(card,5);S=trimesh.Trimesh(X,Tri,process=False);Ed=[l for l in loops(S)][1][:-1]      # opening edge of the card (3D, limit curve)
if Polygon(Ed[:,1:]).exterior.is_ccw is False:Ed=Ed[::-1]
Ep=Polygon(Ed[:,1:]).buffer(0);El=LineString(np.vstack([Ed[:,1:],Ed[:1,1:]]));sE=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([Ed,Ed[:1]])[:,1:],axis=0).T))]
def on_e(s):s=s%sE[-1];return np.array([np.interp(s,sE,np.r_[Ed[:,k],Ed[0,k]]) for k in range(3)])
print('edge z range',Ed[:,2].min(),Ed[:,2].max())
IN=8.;GD=5.6;FD=3.1;SL=.507;W=3.6
ins=ringpts(Ep.buffer(-IN,join_style=2));IL=LineString(np.vstack([ins,ins[:1]]))
zt,zb=ins[:,1].max(),ins[:,1].min()
fl=[-12.3+39.77*k for k in range(11)]
T=np.array([0,.07,.28,.5,.72,.93,1.])
near=lambda y,z:IL.project(Point(y,z))
def curve(a,b,fr):
    d=(near(*b)-near(*a)+IL.length/2)%IL.length-IL.length/2;return np.array([IL.interpolate((near(*a)+f*d)%IL.length).coords[0] for f in fr])
ang_=np.arcsin
front=[]
Rf=RE+IN
circ=lambda z:CY+np.sqrt(Rf**2-(z-CZ)**2)
zz=zb+(zt-zb)*T;front=np.array([IL.interpolate(near(circ(z),z)).coords[0] for z in zz]);front[0]=ins[np.argmin(np.hypot(*(ins-[circ(zb),zb]).T))];front[-1]=ins[np.argmin(np.hypot(*(ins-[circ(zt),zt]).T))]
ct=IL.interpolate(near(440,470)).coords[0];cb=IL.interpolate(near(385,322)).coords[0]
rear_=curve(cb,ct,[0,.10,.31,.52,.73,.92,1.])
line=lambda y0:np.c_[y0+SL*(zz-397),zz]
cols=[front];dep=[0]
f0=line(fl[0]-W)
for s in(.88,.6,.28):cols.append(f0*(1-s)+front*s);dep.append(0)
for k,y in enumerate(fl):
    cols+= [line(y-W),line(y),line(y+W)];dep+=[0,FD,0]
    if k<10:cols.append(line(y+39.77/2));dep.append(0)
fn=line(fl[-1]+W)
cols.append(fn*.5+rear_*.5);dep.append(0);cols.append(rear_);dep.append(0)
G=np.array(cols);m,n=G.shape[:2]
# rows next to the front corners: keep spacing of the short cells at the arc only
c=Cage('door rib panel left');PL=[];DEP=[];FL=[]
def V(p,d,f=0):PL.append(np.asarray(p,float));DEP.append(d);FL.append(f);return len(PL)-1
I=np.array([[V(G[i,j],dep[i],dep[i]) for j in range(n)] for i in range(m)]);F=[]
def quads(I):
    for i in range(I.shape[0]-1):
        for j in range(I.shape[1]-1):F.append([int(I[i,j]),int(I[i+1,j]),int(I[i+1,j+1]),int(I[i,j+1])])
quads(I)
ring=[(i,0) for i in range(m)]+[(m-1,j) for j in range(1,n)]+[(i,n-1) for i in range(m-2,-1,-1)]+[(0,j) for j in range(n-2,0,-1)]
R0=[int(I[a]) for a in ring];R1=[];R2=[];R3=[];ETGT=[]
for (i,j),v in zip(ring,R0):
    p=np.array(PL[v])
    if j in(0,n-1) and 4<=i<=m-3:     # flutes run straight on to the edge
        ze=zb-IN if j==0 else zt+IN
        e=on_e(El.project(Point(p[0]+SL*(ze-p[1]),ze)))[1:]
    elif (i,j)==(0,0):e=ringpts(EP)[np.argmin(ringpts(EP)@[1,1])];e=on_e(El.project(Point(*(np.array([-101.5,325.])))))[1:]
    elif (i,j)==(0,n-1):e=on_e(El.project(Point(-110.5,468.5)))[1:]
    else:e=on_e(El.project(Point(*p)))[1:]
    f=dep[i] if j in(0,n-1) else 0
    q=e+(p-e)*np.array(.62);R1.append(V(q,f));q=e+(p-e)*.33;R2.append(V(q,.45*GD+f*.5));R3.append(V(e,0));ETGT.append(on_e(El.project(Point(*e))))
for a,b in((R0,R1),(R1,R2),(R2,R3)):quads(np.array([a+[a[0]],b+[b[0]]]))
PL=np.array(PL);DEP=np.array(DEP,float);N=len(PL)
c.P=np.c_[np.zeros(N),PL].tolist();c.F=F;c.orient(lambda p:(-1,0,0))
# sharp stitched valley of each flute, from edge to edge
pos={a:k for k,a in enumerate(ring)}
for i in range(m):
    if dep[i]>0:
        a,b=pos[(i,0)],pos[(i,n-1)];ids=[R3[a],R2[a],R1[a]]+[int(v) for v in I[i]]+[R1[b],R2[b],R3[b]];c.crease(ids)
d=c.json();TT=FS.limit_operator(N,d['F'],d['crease'],d['corners'],2,FS._cs(d))[0][:N].tocsr()
from scipy.sparse.linalg import splu
bd=np.array(sorted(R3));O=np.array(sorted(set(range(N))-set(R3)));tg=np.array([ETGT[R3.index(v)] for v in bd])
P=np.array(c.P);
P[:,0]=splu(TT.tocsc()).solve(B(TT@P[:,1:]))+DEP
P[bd]=tg
Xx,Tr,Tm,*_=limit(c,4);ee=collections.Counter(map(tuple,np.sort(np.vstack([Tr[:,[0,1]],Tr[:,[1,2]],Tr[:,[2,0]]]),axis=1)));bv=np.array(sorted({v for e,k in ee.items() if k==1 for v in e}))
Tb=Tm.tocsr()[bv];A1=Tb[:,bd].toarray();dense=resample(np.vstack([Ed,Ed[:1]]),30000);kd=cKDTree(dense);P0=P[bd].copy();lam=.05
for _ in range(80):
    cur=Tb@P;rest=cur-A1@P[bd];q=dense[kd.query(cur)[1]]
    P[bd]=np.linalg.solve(A1.T@A1+lam*np.eye(len(bd)),A1.T@(q-rest)+lam*P0);lam=max(lam*.8,.0003)
c.P=P.tolist();J.dump(c.json(),open('rib.json','w'))
if __name__=='__main__':
    print(quality(c));X,Tri,*_=limit(c);print('selfx',selfx(X,Tri))
    S2=trimesh.Trimesh(X,Tri,process=False);l2=loops(S2)[0];dd=cKDTree(resample(np.vstack([Ed,Ed[:1]]),20000)).query(l2)[0];print('gap card/rib edge',dd.max(),np.median(dd),l2[np.argsort(-dd)[:200:25]].round())
    tgt=load('doorCardLF_a.blkleather_bump_mgl',pieces=[0]);sheet([card,c],tgt,'t_rib.png',views=('right',(-1,-.5,.35)),size=(1300,560),crop=((690,170,400),620))
