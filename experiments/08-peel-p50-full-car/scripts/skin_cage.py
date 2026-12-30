"""Quad cage for the whole P50 outer skin: one closed body, box topology (8 three-edge points: 4 on the roof, 4 on the floor).
Rows run round the car, columns run from the floor over belt, shoulder and roof edge. All hand-picked numbers are here."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import json,trimesh.ray
NF,NS=5,13; NC=2*NF+NS
C=[('F',.24),('F',.35),('F',.7),('F',1.),('CF',22.5),('CF',45),('CF',67.5)]
C+=[('S',t) for t in np.linspace(0,1,NC+1-14)]+[('CR',67.5),('CR',45),('CR',22.5),('R',1.),('R',.7),('R',.35),('R',0)]
assert len(C)==NC+1
def beltz(y):return 365+(y+635)/1330*47.
b=obj(BODY[0]);h=obj(BODY[1]);door=obj(BODY[2])
ALL=trimesh.util.concatenate([b,h,door]+[obj(n) for n in('glassF_a_LODS0 gls_windsheild','glassLF_a_LODS0 gls_windsheild','glassRF_a_LODS0 gls_windsheild','glassR_a_LODS0 gls_windsheild')])
ray=trimesh.ray.ray_triangle.RayMeshIntersector(ALL)
def cast(o,d):
    loc,ri,_=ray.intersects_location([o],[d],multiple_hits=True)
    return loc[np.argmin(np.linalg.norm(loc-o,axis=1))] if len(loc) else np.full(3,np.nan)
def cast2(o,d):
    a=cast(o,d);q=np.array([-1,1,1.]);c=cast(np.array(o)*q,np.array(d)*q)*q
    if np.isnan(a[0]):return c
    if np.isnan(c[0]):return a
    return a if np.linalg.norm(a-o)<np.linalg.norm(c-o) else c
def outline(z,cf,cr,wf,wr):
    out=[]
    for k,t in C:
        if k=='F':o,d=(t*wf,-1500,z),(0,1,0)
        elif k=='R':o,d=(t*wr,1500,z),(0,-1,0)
        elif k=='S':o,d=(1500,cf+t*(cr-cf),z),(-1,0,0)
        else:
            a=np.radians(t);sg=-1 if k=='CF' else 1;c=np.array([wf if sg<0 else wr,cf if sg<0 else cr,z]);dd=np.array([np.sin(a),sg*np.cos(a),0]);o,d=c+dd*1200,-dd
        out.append(cast2(o,d))
    p=np.array(out)
    # throw out rays that slipped through a window seam, fill from the neighbours in the row
    for _ in range(3):
        i=np.arange(len(p));ok=~np.isnan(p[:,0])
        for j in range(1,len(p)-1):
            if ok[j] and ok[j-1] and ok[j+1] and np.linalg.norm(p[j]-(p[j-1]+p[j+1])/2)>90:ok[j]=False
        ok&=~((p[:,0]<-5));K=np.array([c[0] for c in C])
        with np.errstate(invalid='ignore'):
            ok&=~((K=='F')&(p[:,1]>np.nanmin(p[:,1])+70));ok&=~((K=='R')&(p[:,1]<np.nanmax(p[:,1])-70));ok&=~((K=='S')&(p[:,0]<.72*np.nanmax(p[:,0])))
        for a in range(3):p[:,a]=np.interp(i,i[ok],p[ok,a])
    return p
R={}
for n,z,a,c,wf,wr in [('u0',455,-515,580,380,305),('u1',505,-500,575,370,300),('u2',555,-480,570,350,295),('u3',597,-455,565,322,288),
   ('g1',800,-275,570,290,290),('g2',900,-218,560,280,280),('g3',1000,-160,545,268,268),('g4',1080,-112,530,256,255),('g5',1135,-72,515,238,240),('g6',1175,-28,490,212,220)]:R[n]=outline(z,a,c,wf,wr) if 0 else outline(z,a,c,wf,wr)
# shoulder: section of the mesh between u3 and g1, cut at the inside corner
cr=[];sh=[]
from scipy.ndimage import gaussian_filter1d
for j in range(NC+1):
    p,q=R['u3'][j],R['g1'][j];d=(q-p)*[1,1,0];L=np.linalg.norm(d);d/=L;n=np.cross(d,[0,0,1])
    best=None
    for mir in((-1,) if j>=6 else (1,-1)):
        P_=p*[mir,1,1];d_=d*[mir,1,1];s=ALL.section(plane_origin=P_,plane_normal=np.cross(d_,[0,0,1]));pts=[]
        for e in s.entities:
            v=s.vertices[e.points]
            for i in range(len(v)-1):
                m=max(2,int(np.linalg.norm(v[i+1]-v[i])/2)+1);pts.append(np.linspace(v[i],v[i+1],m))
        v=np.vstack(pts);u=(v-P_)@d_;z=v[:,2]
        # height field from above and outside: walk by angle around a point inside (L*1.0 , 560)
        c=np.array([L+60,560.]);w=np.c_[u,z]-c;ang=np.arctan2(w[:,1],-w[:,0]);r=np.hypot(*w.T);k=(r<420)&(u>-60)&(u<L+60);bins=np.linspace(np.arctan2(p[2]-c[1],c[0]),np.arctan2(q[2]-c[1],c[0]-L),90)
        rr=np.full(90,np.nan);ix=np.clip(np.round((ang-bins[0])/(bins[1]-bins[0])).astype(int),-1,90)
        for i in range(90):
            g=r[k&(ix==i)]
            if len(g):rr[i]=g.max()
        if best is None:best=rr
        else:best=np.fmax(best,rr) if j>4 else np.where(np.isnan(best),rr,best)
    if np.isnan(best).all():print(j,p,q,L)
    ok=~np.isnan(best);rr=np.interp(bins,bins[ok],best[ok]);uu=c[0]-rr*np.cos(bins);zz=c[1]+rr*np.sin(bins);S_=np.r_[0,np.cumsum(np.hypot(np.diff(uu),np.diff(zz)))]
    s2=np.arange(0,S_[-1],2.);uu=np.interp(s2,S_,uu);zz=np.interp(s2,S_,zz);us,zs=gaussian_filter1d(uu,4),gaussian_filter1d(zz,4);th=np.unwrap(np.arctan2(np.gradient(zs),np.gradient(us)));kk=np.gradient(th)
    zp=np.interp(j,[0,2,3,5,7,8,9,11,14,16,23],[680,674,667,658,663,670,676,685,690,694,696]);m=abs(zs-zp)<9;i=np.where(m)[0][np.argmax(kk[m])] if m.any() else len(s2)//2
    cr.append(s2[i]);sh.append((s2,uu,zz,p,d))
cr=np.array(cr);np.set_printoptions(linewidth=250);print('crease arc',np.round(cr),'z',[round(float(np.interp(c,s[0],s[2]))) for c,s in zip(cr,sh)])
json.dump([[s[0].tolist(),s[1].tolist(),s[2].tolist()] for s in sh],open(W+'/shoulder.json','w'))
from scipy.signal import medfilt
cr=medfilt(cr,5)
def at(j,s):s2,uu,zz,p,d=sh[j];u=np.interp(s,s2,uu);return np.array([p[0]+d[0]*u,p[1]+d[1]*u,np.interp(s,s2,zz)])
RG={0:58,1:58,2:50,3:42}                     # arc length of the hood's front edge (a crisp line that fades round the corner)
print(np.round(cr))
def arcs(j):
    c,e=cr[j],sh[j][0][-1];g=RG.get(j,c*.32);w=14 if j<3 else (17 if j==3 else c*.14)
    return dict(s1=g-w,s2=g,s3=g+w,s4=g+w+(c-20-g-w)*.5,s5=c-20,s6=c,s7=c+20,s8=c+.5*(e-c)+8)
for n in ['s%d'%i for i in range(1,9)]:R[n]=np.array([at(j,arcs(j)[n]) for j in range(NC+1)])
# roof: inset rings then the cap
X0,Y0,Y1=165,65,425
def cap_xy():
    cx=np.array([0,.2,.4,.6,.8,1.])*X0; return cx,np.linspace(Y0,Y1,NS+1)
cx,cy=cap_xy();ring=[]
for j in range(NC+1):
    if j<=NF:ring.append((cx[j],Y0))
    elif j<=NF+NS:ring.append((X0,cy[j-NF]))
    else:ring.append((cx[NC-j],Y1))
ring=np.array(ring)
top=lambda x,y:cast2((x,y,2000.),(0,0,-1.))
for n,f in [('r1',.22),('r2',.55)]:R[n]=np.array([top(*(R['g6'][j,:2]*(1-f)+ring[j]*f)) for j in range(NC+1)])
capT=np.array([[top(x,y) for y in cy] for x in cx])           # [half x][y]
# ---------------- below the belt -------------------
R['belt']=outline(410,-520,585,385,310)
BZ=np.array([beltz(p[1]) for p in R['belt']])
R['belt'][:,2]=BZ;R['belt'][:,:2]=(R['belt'][:,:2]+R['u0'][:,:2])/2+0.0
o1=outline(330,-520,585,385,310)
# left side profile, front to rear stations: (y, x at z=290, zbottom, x bottom outer, x bottom inner, x inner wall)
ST=np.array([[-560,478,185,425,350,322],[-270,476,150,420,348,322],[-100,464,152,412,344,319],[0,452,160,402,340,315],[150,437,170,395,338,309],[300,424,205,385,338,300],[450,410,232,373,325,292],[600,392,245,350,300,270],[660,380,255,340,290,260]])
fl=lambda y:np.interp(y,[-640,-560,0,600,700],[229,232,242,270,276])
st=lambda y,i:np.interp(y,ST[:,0],ST[:,i])
def lower(kind,j):
    k,t=C[j];y=R['u0'][j,1]
    if k=='S':
        x290,zb,xo,xi,xw=[st(y,i) for i in range(1,6)]
        return [(o1[j,0],y,330),(x290,y,285),((x290+xo)/2+8,y,zb+28),((xo+xi)/2+22,y,zb),((xo+xi)/2-28,y,zb+2),(xw,y,(zb+fl(y))/2),(xw-14,y,fl(y)-3),(xw-55,y,fl(y))]
    if k in 'FR':
        w=t;f=k=='F';x=[o1[j,0],w*(300 if f else 300),w*285,w*275,w*265,w*250,w*235,w*215]
        yy=[-633,-626,-622,-612,-592,-568,-540,-505] if f else [684,676,664,646,622,594,564,530]
        zz=[330,285,250,228,229,230,231,232] if f else [330,302,284,277,274,271,270,269]
        return list(zip(x,yy,zz))
rows=['l1','l2','l3','l4','l5','l6','l7','l8'];LW=[lower(None,j) for j in range(NC+1)]
def fan(j0,j1,js):     # rounded corner between the last front/rear column j0 and the first side column j1
    for j in js:
        t=(j-j0)/(j1-j0);LW[j]=[]
        for r in range(8):
            a=np.array(LW[j0][r],float);c=np.array(LW[j1][r],float);k=np.array([c[0],a[1],(a[2]+c[2])/2]);q=(1-t)**2*a+2*t*(1-t)*k+t*t*c;s=np.clip(1-r/5,0,1)*.35;LW[j].append(q*(1-s)+s*(a*(1-t)+c*t)*[1,1,1])
fan(3,7,[4,5,6]);fan(NC-3,NC-7,[NC-4,NC-5,NC-6])
for r,n in enumerate(rows):R[n]=np.array([LW[j][r] for j in range(NC+1)],float)
ar=(R['belt'][:,1]<-240)&(R['belt'][:,0]>300)
R['l1'][:,:2]=np.where(ar[:,None],R['belt'][:,:2]*[.992,.996],o1[:,:2]);R['l1'][:,2]=BZ-62
bx=np.array([0,.2,.4,.6,.8,1.]);capB=np.zeros((NF+1,NS+1,3))
ly=np.linspace(-455,480,NS+1)
for i in range(NF+1):
    for k in range(NS+1):capB[i,k]=(bx[i]*np.interp(ly[k],[-455,480],[205,185]),ly[k],fl(ly[k]))
order=['l8','l7','l6','l5','l4','l3','l2','l1','belt','u0','u1','u2','u3','s1','s2','s3','s4','s5','s6','s7','s8','g1','g2','g3','g4','g5','g6','r1','r2']
# ---- mesh ----
P=[];F=[];key={}
def add(k,p):
    if k not in key:key[k]=len(P);P.append([float(x) for x in p])
    return key[k]
N=2*NC
def col(c):   # full ring index 0..N-1 ; 0 front centre, goes round the LEFT (+x) to the rear, back on the right
    c%=N;return (c,1) if c<=NC else (N-c,-1)
def pt(r,c):
    j,s=col(c);p=R[r][j].copy();p[0]=0 if j in(0,NC) else p[0]*s;return add((r,c%N),p)
for a,b_ in zip(order,order[1:]):
    for c in range(N):F.append([pt(a,c),pt(a,c+1),pt(b_,c+1),pt(b_,c)])
def capnode(tag,cap,i,k,r):  # i -NF..NF , k 0..NS
    if abs(i)==NF or k in(0,NS):   # border = extra ring
        pass
    p=cap[abs(i),k].copy();p[0]=0 if i==0 else abs(p[0])*np.sign(i);return add((tag,i,k),p)
def capring(c):
    j,s=col(c)
    if j<=NF:return s*j,0
    if j<=NF+NS:return s*NF,j-NF
    return s*(NC-j),NS
for tag,cap,r,up in(('T',capT,'r2',1),('B',capB,'l8',0)):
    for c in range(N):
        i0,k0=capring(c);i1,k1=capring(c+1);q=[pt(r,c),pt(r,c+1),capnode(tag,cap,i1,k1,r),capnode(tag,cap,i0,k0,r)];F.append(q if up else q[::-1])
    for i in range(-NF,NF):
        for k in range(NS):
            q=[capnode(tag,cap,i,k,r),capnode(tag,cap,i+1,k,r),capnode(tag,cap,i+1,k+1,r),capnode(tag,cap,i,k+1,r)];F.append(q if up else q[::-1])
P=np.array(P);m=trimesh.Trimesh(P,np.vstack([np.array(F)[:,[0,1,2]],np.array(F)[:,[0,2,3]]]),process=False)
print(len(P),'pts',len(F),'quads watertight',m.is_watertight,'vol',m.volume/1e9)
if m.volume<0:F=[q[::-1] for q in F]
mir=[0]*len(P)
for k,v in key.items():mir[v]=key[(k[0],-k[1],k[2])] if len(k)==3 else key[(k[0],(N-k[1])%N)]
K={str(k):v for k,v in key.items()}
json.dump(dict(mir=mir,P=P.tolist(),F=F,crease=[],corners=[],crease_s=[],name='Peel P50 outer skin',keep=[key[(r,c)] for r in('s5','s6','s7') for c in range(N)]+[key[(r,c)] for r in('s1','s2','s3') for c in range(N) if min(c,N-c)<=3],rows={r:[key[(r,c)] for c in range(N)] for r in order}),open(W+'/skin0.json','w'))
from rq import *
Q=np.array(F);T=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]);E=[P[[q[0],q[1],q[2],q[3],q[0]]] for q in F]
s=Scene((1000,900));s.add(P,T,(.6,.75,.95),feat=1);s.lines(E,(0,0,0),1.5)
sheet([s.shot(d,up=(0,1,0) if abs(d[2])==1 else (0,0,1)) for d in[(1,-1,.6),(1,1,.5),(1,-1,-.8),(1,0,0),(0,0,1),(0,0,-1)]],3,W+'/cage.png')
