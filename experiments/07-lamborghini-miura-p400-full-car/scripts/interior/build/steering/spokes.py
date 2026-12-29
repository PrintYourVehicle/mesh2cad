from fr import *
import sys
from scipy.interpolate import RBFInterpolator,CubicSpline,splprep,splev
FAST='fast' in sys.argv
mesh=load('steeringWheel_a.chrome',pieces=[0]);s=mesh.copy();s.update_faces(s.face_normals@ax>.9);s.remove_unreferenced_vertices();T=L(s.vertices)
out=L(loops(s)[0])[:-1]
# ---- spoke frames (origin, u, v): v outward along the spoke
def line(p,q):p,q=np.array(p,float),np.array(q,float);return p,unit(q-p)
p1,d1=line((62.78,32.01),(144.22,37.58));p2,d2=line((86.92,-.95),(148.94,11.62));dv=unit(d1+d2)
# point on the bisector: equal distance to both lines
n1=np.array([-d1[1],d1[0]]);n2=np.array([d2[1],-d2[0]]);A=np.array([n1-n2,dv]);o=np.linalg.solve(A,[n1@p1-n2@p2,0.]);print('side spoke direction',np.degrees(np.arctan2(dv[1],dv[0])),'offset',o,'half width at 100',(p1-(o+100*dv))@n1/(1),)
FB=(np.zeros(2),np.array([1.,0]),np.array([0,-1.]));FR=(o,np.array([-dv[1],dv[0]]),dv)     # bottom: +u = right side (+x); right: +u = upper side
# ---- height of the front face: every spoke is a clean extruded profile h(v); the hub field is a low-order symmetric polynomial
from scipy.interpolate import make_lsq_spline,make_smoothing_spline
def prof(F):
    q=T[:,:2]-F[0];u=q@F[1];v=q@F[2];k=(abs(u)<40)&(v>45)&~((abs(u)<12)&(v>120)&(v<136));o=np.argsort(v[k]);vv=v[k][o];hh=T[k,2][o];vb=np.unique(vv.round(0));hm=np.array([hh[vv.round(0)==b].mean() for b in vb]);vm=np.array([vv[vv.round(0)==b].mean() for b in vb]);return make_smoothing_spline(vm,hm,lam=14.)
hB,hR=prof(FB),prof(FR)
rr=np.hypot(T[:,0],T[:,1]);kc=rr<78;PX=lambda p:np.stack([p[:,0]**i*p[:,1]**j/60.**(i+j) for i in(0,2,4) for j in range(5) if i+j<=4],1)
pc=np.linalg.lstsq(PX(T[kc]),T[kc,2],rcond=None)[0]
def H(p):
    p=np.asarray(p,float)[:,:2];h=PX(p)@pc
    sm=lambda t:(lambda t:t**3*(10-15*t+6*t*t))(np.clip(t,0,1))
    for F,f,m in((FB,hB,1),(FR,hR,1),(FR,hR,-1)):
        q=p*[m,1]-F[0];u=q@F[1];v=q@F[2];w=sm((v-48)/24)*(abs(u)<v*.75);h=h*(1-w)+w*f(np.clip(v,46,167))
    return h
e=H(T)-T[:,2];print('height field error max',abs(e).max(),'rms',np.sqrt((e**2).mean()),'worst',T[np.argsort(-abs(e))[:4]].round(1).tolist())
SL=.0644;HW=lambda v:17.48-SL*(v-84.72)
# ---- slot: tapered, both ends full round
UI=3.06;dl=np.arctan((11.61-7.13)/(132.59-53.79));UO=lambda v:11.61-np.tan(dl)*(v-53.79)
def endc(end,sg):
    from scipy.optimize import brentq
    f=lambda R:(UO(end+sg*R)-UI-R)*np.cos(dl)-R;R=brentq(f,.5,6);return R,end+sg*R
Ra,va=endc(54.3,1);Rb,vb=endc(132.5,-1);print('slot end radii',Ra,Rb)
rowsv=[52.5]+[va]+[va+3.4]+list(np.linspace(va+3.4,vb-1.8,5)[1:-1])+[vb-1.8,vb]+[134.4];m0=len(rowsv)
def arc(uc,vc,R,a):return [uc+R*np.cos(a),vc+R*np.sin(a)]
# ring points matching rows 0..m0-1; side 'i' (towards the middle), 'o' (outer), 'm' ends
def slot(off):                                             # ring offset outwards by off
    ra,rb_=Ra+off,Rb+off;I=[];O=[]
    aa=np.linspace(np.pi,2*np.pi-0+0,5)                    # inner end arc goes from the inner tangent through the end to the outer tangent
    A1=[np.pi,None,None,None,2*np.pi+dl];A1=np.linspace(np.pi,2*np.pi+dl,5);B1=np.linspace(np.pi,dl,5)
    pa=[arc(UI+Ra,va,ra,a) for a in A1];pb=[arc(UI+Rb,vb,rb_,a) for a in B1]
    I=[pa[1],pa[0]]+[[UI-off,v] for v in rowsv[2:m0-2]]+[pb[0],pb[1]]
    O=[pa[3],pa[4]]+[[UO(v)+off/np.cos(dl),v] for v in rowsv[2:m0-2]]+[pb[4],pb[3]]
    return np.array(I),np.array(O),pa[2],pb[2]
# ---- outline beyond the slots: straight, fillet R7, flare, end on a true circle
RE=166.3
e1=np.array([-SL,1.]);e1/=np.linalg.norm(e1);e2=unit([11.25,7.14]);k=np.linalg.solve(np.c_[e1,-e2],np.array([15.91,156.78])-np.array([17.48,84.72]));X0=np.array([17.48,84.72])+k[0]*e1
RF=7.;ang=np.arccos(e1@e2);tl=RF*np.tan(ang/2);t1=X0-e1*tl;t2=X0+e2*tl;nc=np.array([e1[1],-e1[0]]);cc_=t1+nc*RF;a0=np.arctan2(*(t1-cc_)[::-1]);a1=np.arctan2(*(t2-cc_)[::-1]);a1=(a1-a0+np.pi)%(2*np.pi)-np.pi+a0
fl=[[HW(v),v] for v in(141.,147.)]+[list(cc_+RF*np.array([np.cos(a),np.sin(a)])) for a in np.linspace(a0-.08,a1+.08,4)]
k=[k for k in np.linspace(0,30,3001) if np.hypot(*(t2+k*e2))>RE][0];tip=t2+k*e2;fl+=[list(t2+e2*k*.5),list(tip)];fl=fl0=np.array(fl)
ED=.9
# ---- smooth outline curves near the hub
def curve(P):
    P=np.array(P);tck,u=splprep(P.T,s=len(P)*.012,k=3);return np.array(splev(np.linspace(0,1,4000),tck)).T
g=lambda F,u,v:F[0]+u*F[1]+v*F[2]
i0=[i for i,q in enumerate(out) if q[0]>0]
def near(p):return int(np.argmin(np.linalg.norm(out[:,:2]-p,axis=1)))
a,b=near((18.81,-67.05)),near((69.73,-4.84));lo=out[min(a,b):max(a,b)+1,:2];lo=lo if lo[0][1]<lo[-1][1] else lo[::-1]
C_BR=curve([g(FB,HW(v),v) for v in(115,100,85)]+list(lo)+[g(FR,-HW(v),v) for v in(85,100,115)])
a,b=near((62.78,32.01)),near((-62.78,32.01));n_=len(out);up=out[[(j)%n_ for j in range(min(a,b),max(a,b)+1)],:2];up=up if up[:,1].min()>25 else out[[(max(a,b)+j)%n_ for j in range((min(a,b)-max(a,b))%n_+1)],:2]
up=(up+(up[::-1]*[-1,1]))/2;up=up if up[0][0]>0 else up[::-1]
C_RL=curve([g(FR,HW(v),v) for v in(115,100,85)]+list(up)+[g(FR,HW(v),v)*[-1,1] for v in(85,100,115)])
def at_v(C,F,sgn,v):
    if v>95:return g(F,sgn*HW(v),v)
    return at_c(C,F,sgn,v)
def at_c(C,F,sgn,v):                                      # point of an outline curve at height v of a spoke
    q=C-F[0];vv=q@F[2];uu=(q@F[1])*sgn;k=np.where((uu>0)&(uu<60)&(abs(vv-v)<2))[0];k=k[np.argsort(vv[k])];return np.array([np.interp(v,vv[k],C[k,j]) for j in(0,1)])
c=Cage("steering wheel spokes");P2=lambda X:np.c_[np.asarray(X,float).reshape(-1,2),np.zeros(len(np.asarray(X).reshape(-1,2)))]
def add(p):return c.pts(P2([p]))[0]
SO=1.7;IN=.85;n=6
Ii,Oi,Ea,Eb=slot(IN);Is,Os,Ea0,Eb0=slot(0.)
spokes={}
def inset(C,p,d):                                         # inset of an outline point, towards the material
    j=np.argmin(np.linalg.norm(C-p,axis=1));t=unit(C[min(j+3,len(C)-1)]-C[max(j-3,0)]);return t,j
holes=[]
def build(F,edge,sx=1):
    """edge[sgn](v) -> outline point for the slot rows. returns ids[(sgn)][row][col 0..5]"""
    f=lambda u,v:g(F,u,v)*[sx,1]
    fl=fl0;M=[add(f(0,v)) for v in rowsv]+[add(f(0,v)) for v in fl[:-1,1]]+[add(f(0,RE_v(F)))]
    G={}
    for sg in(1,-1):
        R=[]
        for i,v in enumerate(rowsv):
            e=edge[sg](v);eu=(e-F[0])@F[1]*sg;j=1.0
            e2_=edge[sg](v+.5);e1_=edge[sg](v-.5);t=unit(e2_-e1_);nn=np.array([-t[1],t[0]]);nn=nn if (nn@F[1])*sg<0 else -nn;l1=e+ED*nn
            sm=(UI+UO(v))/2 if 0<i<m0-1 else (Ea[0] if i==0 else Eb[0]);sa=UO(v)+SO;sb=UI-SO
            R.append([add(e*[sx,1]),add(l1*[sx,1]),add(f(sg*sa,v)),(add(f(sg*sm,v)) if i in(0,m0-1) else -1),add(f(sg*sb,v)),M[i]])
        kk=np.linspace(0,40,8001);qq=t2+kk[:,None]*e2;ke=kk[np.argmax(np.linalg.norm(g(F,sg*qq[:,:1],qq[:,1:]),axis=1)>RE)];fl=np.vstack([fl0[:-2],t2+e2*ke*.5,t2+e2*ke])
        for i,(u,v) in enumerate(fl):
            t=unit(fl[min(i+1,len(fl)-1)]-fl[i-1]) if 0<i<len(fl)-1 else (e1 if i==0 else e2);nn=np.array([-t[1],t[0]]);z=np.array([u,v])+ED*nn
            fr=[ (UO(134.4)+SO)/HW(134.4)*u, .47*u*.75, (UI-SO)/HW(134.4)*u]
            if i==len(fl)-1:
                vz=lambda u:np.sqrt(RE**2-0*u-(u)**2);loc=lambda u:end_v(F,u*sg)
                k_=u-2.4;R.append([add(f(sg*u,end_v(F,u*sg))),add(f(sg*k_,end_v(F,k_*sg)))]+[add(f(sg*q,end_v(F,q*sg))) for q in fr]+[M[m0+i]])
            else:R.append([add(f(sg*u,v)),add(f(sg*z[0],z[1]))]+[add(f(sg*q,v)) for q in fr]+[M[m0+i]])
        R=np.array(R)
        skip={(i,j) for i in range(m0-1) for j in(2,3)}
        c.faces(R,skip=skip)
        # slot rings
        S=[R[0][3],*[R[i][2] for i in range(m0)],R[m0-1][3],*[R[i][4] for i in range(m0-1,-1,-1)]]
        def ring(I,O,ea,eb):return [add(f(sg*q[0],q[1])) for q in [ea,*O,eb,*I[::-1]]]
        r1=ring(Ii,Oi,Ea,Eb);r2=ring(Is,Os,Ea0,Eb0);c.faces([S,r1,r2],wrap_v=True);holes.append((r1,r2));G[sg]=R
    return G
def end_v(F,u):                                           # v on the end circle about the wheel axis
    p=F[0]+u*F[1];b=p@F[2];return -b+np.sqrt(b*b-p@p+RE**2)
RE_v=lambda F:end_v(F,0)
GB=build(FB,{1:lambda v:at_v(C_BR,FB,1,v),-1:lambda v:at_v(C_BR*[-1,1],FB,-1,v)})
GR=build(FR,{1:lambda v:at_v(C_RL,FR,1,v),-1:lambda v:at_v(C_BR,FR,-1,v)})
GL=build(FR,{1:lambda v:at_v(C_RL,FR,1,v),-1:lambda v:at_v(C_BR,FR,-1,v)},sx=-1)
# ---- hub field: three flows meeting at the centre
ctr=add((0,2.));P=lambda i:np.array(c.P[i])[:2]
def mline(G):q=P(G[1][0][5]);return [int(G[1][0][5])]+[add(q+(P(ctr)-q)*k/n) for k in range(1,n)]+[ctr]
MB,MR,ML=mline(GB),mline(GR),mline(GL)
fix=set(range(len(c.P)))-{ctr}
def flow(A,Ma,B,Mb,C):
    ea,eb=P(A[0]),P(B[0]);ja,jb=[int(np.argmin(np.linalg.norm(C-e,axis=1))) for e in(ea,eb)];E=resample(C[min(ja,jb):max(ja,jb)+1],2*n+1);E=E if ja<jb else E[::-1]
    mid=Ma+Mb[:-1][::-1];G=[list(A)]
    for i in range(1,2*n):
        t=unit(E[i+1]-E[i-1]);m=P(mid[i]);nn=np.array([-t[1],t[0]]);nn=nn if nn@(m-E[i])>0 else -nn;w=min(i,2*n-i)/n
        l0,l1=add(E[i]),add(E[i]+ED*nn);fix.update((l0,l1));cols=[]
        fa=np.array([np.linalg.norm(P(A[j])-P(A[0]))/np.linalg.norm(P(A[5])-P(A[0])) for j in(2,3,4)]);ft=(1-w)*fa+w*np.array([.28,.52,.76])
        G.append([l0,l1]+[add(E[i]*(1-q)+m*q) for q in ft]+[mid[i]])
    G.append(list(B));c.faces(G);return G
g1=flow(GB[1][0],MB,GR[-1][0],MR,C_BR);g2=flow(GR[1][0],MR,GL[1][0],ML,C_RL);g3=flow(GL[-1][0],ML,GB[-1][0],MB,C_BR*[-1,1])
nb=collections.defaultdict(set)
for q in c.F:
    for a,b in zip(q,q[1:]+q[:1]):nb[a].add(b);nb[b].add(a)
free=[i for i in range(len(c.P)) if i not in fix];A=np.array(c.P)
for _ in range(60):
    B=A.copy()
    for i in free:B[i]=A[list(nb[i])].mean(0)
    A=(A+B)/2
A[:,2]=H(A);c.P=A.tolist();c.orient(lambda p:(0,0,1))
tips=[int(G[sg][-1][0]) for G in(GB,GR,GL) for sg in(1,-1)];c.corner(tips)
# ideal outline as dense polylines (slots + three outer curves + three end circles)
ide=[]
def dens(P):P=np.array(P);return resample(P,int(np.linalg.norm(np.diff(P,axis=0),axis=1).sum()/.05)+2)
aa=np.linspace(np.pi,2*np.pi+dl,200);ab=np.linspace(np.pi,dl,120)
slo=[arc(UI+Ra,va,Ra,a) for a in aa]+[arc(UI+Rb,vb,Rb,a) for a in ab[::-1]];slo=dens(slo+slo[:1])
af=np.linspace(a0,a1,200);fla=dens([[HW(v),v] for v in(80,100,120,140)]+[list(cc_+RF*np.array([np.cos(a),np.sin(a)])) for a in af]+[list(tip+e2*2)])
al=np.radians(np.linspace(0,360,20000));circ=RE*np.c_[np.cos(al),np.sin(al)]
for F,m in((FB,1),(FR,1),(FR,-1)):
    for sg in(1,-1):
        for q in(slo,fla):ide.append(np.array([g(F,sg*q[:,0][:,None],q[:,1][:,None])*[m,1]])[0])
def cut(C,F1,F2):return C[[i for i in range(len(C)) if (C[i]-F1[0])@F1[2]<86 and ((C[i]-F2[0])@F2[2]<86)]]
cb=dens(cut(C_BR,FB,FR));cr=C_RL[abs(C_RL[:,0])<86];cr=dens(cr);ide+=[cb,cb*[-1,1],cr]
IP=np.vstack(ide+[circ]);IT=np.vstack([np.gradient(q,axis=0) for q in ide+[circ]]);IT/=np.linalg.norm(IT,axis=1)[:,None]+1e-12;lab=np.r_[np.zeros(sum(map(len,ide))),np.ones(len(circ))]
oX,oTri,oT,oC,oQ,oroot=limit(c,4);be=collections.Counter(tuple(sorted(e)) for q in oQ for e in zip(q,np.roll(q,-1)));bl=np.array(sorted({v for e,k in be.items() if k==1 for v in e}))
Ec=collections.Counter(tuple(sorted(e)) for q in c.F for e in zip(q,q[1:]+q[:1]));bv=np.array(sorted({v for e,k in Ec.items() if k==1 for v in e}));Tb=oT.tocsr()[bl][:,bv].toarray()
endv={int(q) for G in(GB,GR,GL) for sg in(1,-1) for q in G[sg][-1]};wend=np.array([v in endv for v in bv])
isend=Tb[:,wend].sum(1)>.999;kt=[cKDTree(IP[lab==k]) for k in(0,1)];B0=A[bv][:,:2].copy();Bn=B0.copy();pin=np.array([v in tips for v in bv])
nbd=len(bv);
for it in range(25):
    S=Tb@Bn;d0,j0=kt[0].query(S);d1,j1=kt[1].query(S);j=np.where(isend,j1+int((lab==0).sum()),j0);nn=np.c_[-IT[j][:,1],IT[j][:,0]];res=((IP[j]-S)*nn).sum(1)
    M=np.vstack([np.hstack([Tb*nn[:,:1],Tb*nn[:,1:]]),.12*np.eye(2*nbd),np.hstack([np.diag(pin*100.),np.zeros((nbd,nbd))]),np.hstack([np.zeros((nbd,nbd)),np.diag(pin*100.)])])
    rhs=np.r_[res,.12*(B0-Bn).T.ravel(),np.zeros(2*nbd)];dx=np.linalg.lstsq(M,rhs,rcond=None)[0] if 0 else np.linalg.solve(M.T@M,M.T@rhs);Bn=Bn+dx.reshape(2,-1).T
print('worst at',S[np.argsort(-abs(res))[:5]].round(1).tolist());print('outline error (mm) max',abs(res).max(),'rms',np.sqrt((res**2).mean()),'largest control shift',np.linalg.norm(Bn-B0,axis=1).max())
A0=A.copy();A[bv,:2]=Bn
for i,v in enumerate(bv):                                  # inset ring moves with its edge point
    if v in endv:continue
    for w in nb[v]:
        if w not in set(bv.tolist()) and w not in endv:A[w,:2]+=Bn[i]-B0[i]
Tv=oT.tocsr()[:len(A)].tocsc();A[:,2]=spsolve(Tv,H(Tv@A));sh=Cage.of(c.json());sh.P=A.tolist()
# ---- closed plate: front, back 6.9 mm behind, rounded edges (support rings 0.85 mm), sharp only at the hidden rim ends
TH=6.9;D=.85;N=len(sh.P);F0=[list(q) for q in sh.F];Q=np.array(sh.P);sol=Cage('steering wheel spokes');sol.P=Q.tolist();sol.F=list(F0);bk=sol.pts(Q-[0,0,TH]);sol.F+=[[v+N for v in q[::-1]] for q in F0]
E=collections.Counter(tuple(sorted(e)) for q in F0 for e in zip(q,q[1:]+q[:1]));bv=sorted({v for e,k in E.items() if k==1 for v in e});u1={v:i for v,i in zip(bv,sol.pts(Q[bv]-[0,0,D]))};u2={v:i for v,i in zip(bv,sol.pts(Q[bv]-[0,0,TH-D]))}
for q in F0:
    for a,b in zip(q,q[1:]+q[:1]):
        if E[(min(a,b),max(a,b))]==1:sol.F+=[[b,a,u1[a],u1[b]],[u1[b],u1[a],u2[a],u2[b]],[u2[b],u2[a],a+N,b+N]]
for G in(GB,GR,GL):
    row=[int(q) for q in G[1][-1]]+[int(q) for q in G[-1][-1][:-1][::-1]];a,b=row[0],row[-1]
    sol.crease(row+[u1[b],u2[b]]+[q+N for q in row[::-1]]+[u2[a],u1[a]],closed=True)
sol.P=W(np.array(sol.P)).tolist();sol.orient('out')
print(quality(sol))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,axs=plt.subplots(1,3,figsize=(33,12))
from matplotlib.collections import LineCollection
LX=limit(sh,3);o3=LX[0];
for a,(cx,cy,wd) in zip(axs,((0,0,130),(0,-70,75),(115,25,75))):
    a.add_collection(LineCollection([A[[p,q],:2] for p in nb for q in nb[p] if p<q],colors='b',lw=.6));ps=[v for v in nb if len(nb[v])!=4 and v not in bv];a.plot(A[ps,0],A[ps,1],'ro',ms=4)
    be=collections.Counter(tuple(sorted(e)) for q in LX[4] for e in zip(q,np.roll(q,-1)));a.add_collection(LineCollection([o3[list(e),:2] for e,k in be.items() if k==1],colors='k',lw=1))
    for l in loops(s):l=L(l);a.plot(l[:,0],l[:,1],'r-',lw=.5)
    a.set_xlim(cx-wd,cx+wd);a.set_ylim(cy-wd*.75,cy+wd*.75);a.set_aspect('equal')
plt.tight_layout();plt.savefig('sp2d.png',dpi=60)
fig,axs=plt.subplots(1,3,figsize=(33,11))
for a,(cx,cy,wd) in zip(axs,((7,-60,8),(5,-130,6),(150,27,30))):
    a.add_collection(LineCollection([A[[p,q],:2] for p in nb for q in nb[p] if p<q],colors='b',lw=.6));a.add_collection(LineCollection([o3[list(e),:2] for e,k in be.items() if k==1],colors='k',lw=1.5));ps=[v for v in nb if len(nb[v])!=4 and v not in bv]
    PP=np.array(sh.P);a.plot(PP[bv,0],PP[bv,1],'gx');a.plot(A[bv,0],A[bv,1],'k.')
    a.set_xlim(cx-wd,cx+wd);a.set_ylim(cy-wd,cy+wd);a.set_aspect('equal')
plt.tight_layout();plt.savefig('sp2z.png',dpi=55)
if '2d' in sys.argv:sys.exit()
V=(ax,ax*.6-.9*y+.3*x,-ax+.4*x+.3*y)
if FAST:
    sheet(sol,mesh,'sp.png',views=V)
else:save(sol,'steering',target=mesh,material='chrome',views=V,notes='One plate, 6.9 mm thick, edges rounded ~0.6 mm. The game wheel has 2 slots per spoke (not 3); their slanted square ends are drawn as full rounds. The rim ends of the spokes sit inside the wood.')
sheet(sol,mesh,'sp_c1.png',views=(ax,ax-.8*y+.4*x,-ax+.4*x),crop=(W([0,-105,0]),130))
if FAST:sheet(sol,mesh,'sp_c2.png',views=(ax,ax-.8*y,-ax),crop=(W([0,5,0]),130))
