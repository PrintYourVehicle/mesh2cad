"""Experiment 07: ONE cage for the whole outer skin (half + mirror). Panels are cut out of it afterwards, so body lines and
highlights run through every panel gap. The cage has no creases; body lines are three close grid lines (a real radius).
  v lines (along the car): a5..a1 above the body line | b0 body line | b1 door shoulder .. b9 bottom | e1..e4 rear valance
  u lines (across): nose columns c0..c6, the corner diagonal, rows r.. (front) , door, rear.   One pole per side, inside the headlight opening."""
import numpy as np, trimesh, json, collections
from scipy.interpolate import RBFInterpolator, CubicSpline, make_lsq_spline
from chains import chains
MESH={n:trimesh.load(f'targets/{n}.obj',process=False,force='mesh') for n in ['front_clam_sym','door_left','cabin','rear_clam']}
def pl(P):
    P=np.asarray(P,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return P,s
def at(P,q):
    P,s=pl(P);return np.stack([np.interp(q,s,P[:,k]) for k in range(3)],-1)
fc=chains('targets/front_clam_sym.obj',7,True)
crown=max((c for c in fc if c[1]>2000),key=lambda c:c[1])[0]
if crown[0][0]>crown[-1][0]: crown=crown[::-1]                       # centre -> rear
crown=crown[crown[:,1]<-560]
tail=np.array([(772,-480,612),(778,-150,611),(785,150,611),(792,420,613),(797,640,624),(799,760,640),(793,850,660),(781,950,680),(760,1100,698),(740,1300,692),(728,1500,680),(714,1700,650),(700,1900,608),(692,2050,576),(690,2160,551),(690,2215,540)],float)
B0,s0=pl(np.vstack([crown,tail]))
# smooth the body line: least-squares spline with few knots, vertices only
def fair(P,n):
    P,s=pl(P);k=np.linspace(0,s[-1],n);t=np.r_[[0]*4,k[1:-1],[s[-1]]*4]
    c=make_lsq_spline(s,P,t,3);q=np.linspace(0,s[-1],3000);return c(q)
dens=at(B0,np.linspace(0,s0[-1],800));B0=fair(dens,34);B0[0,0]=0
B0,s0=pl(B0)
s_of_x=lambda x:float(np.interp(x,B0[:700,0][np.r_[True,np.diff(B0[:700,0])>0]],s0[:700][np.r_[True,np.diff(B0[:700,0])>0]]))
iy=np.argmin(B0[:,1]);mono=np.arange(iy,len(B0));s_of_y=lambda y:float(np.interp(y,B0[mono,1],s0[mono]))
CX=[0,90,180,270,355,435,500,555]; PX,PY=600.,-1800.
RY=[-1762,-1718,-1668,-1608,-1540,-1450,-1350,-1250,-1150,-1050,-950,-850,-750,-650,-550,-460]
nose=[s_of_x(x*1.02) for x in CX]; r_far=s_of_y(-1545)
fan=np.linspace(nose[-1],r_far,7)[1:-1]                                # diag + rows 0,1,2 -> row 3 (y -1540)
diag=fan[0]; st=nose+[diag]+list(fan[1:])+[s_of_y(y) for y in RY[4:]]
DY=[-350,-240,-130,-20,90,200,310,420,530,640]; EY=[735,830,925,1020,1115,1210,1305,1400,1495,1590,1685,1780,1870,1955,2035,2100,2150,2195]
st+= [s_of_y(y) for y in DY+EY]; st=np.array(st); NU=len(st)
iD=len(CX); iR=iD+1; iA=iR+len(RY)-1; iDoor=iA+len(DY)               # indices: diagonal, first row, last A row, last door row (y=640)
Bk=at(B0,st)
# bottom line
M=np.array([(0,-1908,80),(150,-1905,80),(300,-1900,82),(420,-1890,82),(470,-1850,80),(500,-1780,66),(505,-1700,46),(508,-1600,18),(560,-1450,-10),(700,-1150,40),(800,-950,110),(835,-820,150),(838,-600,155),(838,0,160),(836,500,165),(832,800,165),(815,950,120),(740,1200,10),(620,1500,-10),(555,1680,45),(550,1800,68),(550,1900,100),(552,2010,163),(553,2060,195)],float)
Md,sM=pl(at(M,np.linspace(0,pl(M)[1][-1],2000)))
def msel(key,val,rng):                                                # M point by x (front) or y
    q=np.where(rng(Md))[0];return Md[q[np.argmin(abs(Md[q,key]-val))]]
Mk=np.zeros((NU,3))
for k in range(NU):
    b=Bk[k]
    if k<iD: Mk[k]=msel(0,b[0]*.78,lambda q:q[:,1]<-1885)
    elif b[1]<-1545:                                                  # corner: fan along the leg bottom
        t=(st[k]-st[iD-1])/(s_of_y(-1545)-st[iD-1]); s_a=np.interp(Mk[iD-1][0],Md[:600,0],sM[:600]); s_b=sM[np.argmin(np.linalg.norm(Md-[508,-1600,18],axis=1))]; Mk[k]=at(Md,s_a+t*(s_b-s_a))
    else:
        y=b[1]; y2=y-50*np.clip((-1300-y)/250,0,1)-0*y; y2=y2-np.clip((y-1700)/480,0,1)*145; Mk[k]=msel(1,y2,lambda q:q[:,0]>400 if True else 0) if y<-1500 else msel(1,y2,lambda q:(q[:,1]>-1560))
full=trimesh.util.concatenate(list(MESH.values()))
ray=trimesh.ray.ray_pyembree.RayMeshIntersector(full) if hasattr(trimesh.ray,'ray_pyembree') else full.ray
TV=np.array([0,.0,.06,.14,.25,.37,.495,.62,.75,.88,1.0]); NV=len(TV)
NF=90;H=np.full((NU,NF),np.nan);Dr=np.zeros((NU,NF,3));Oc=np.zeros((NU,3));tan=np.gradient(Bk,axis=0)
for k in range(NU):
    c=Mk[k]-Bk[k];L=np.linalg.norm(c);o=np.array([-tan[k][1],tan[k][0],0]);o=-o if o@np.array([Bk[k][0],Bk[k][1]*.4,0])<0 else o
    o-=c*(o@c)/(c@c);o/=np.linalg.norm(o);O=Bk[k]+.5*c-.30*L*o;Oc[k]=O                 # fan of rays round a point inside the body
    a0=np.arctan2((Bk[k]-O)@o,-(Bk[k]-O)@c/L);a1=np.arctan2((Mk[k]-O)@o,-(Mk[k]-O)@c/L);th=np.linspace(a0,a1,NF)
    D=np.sin(th)[:,None]*o-np.cos(th)[:,None]*0*c/L-np.cos(th)[:,None]*c/L;Dr[k]=D
    loc,ri,_=ray.intersects_location(O+D*1500,-D,multiple_hits=False);r0=np.linalg.norm(Bk[k]-O);r1=np.linalg.norm(Mk[k]-O)
    for q,i in zip(loc,ri):
        h=(q-O)@D[i]
        if .6*min(r0,r1)<h<1.9*max(r0,r1): H[k,i]=h
    H[k,0]=r0
g=np.argwhere(np.isfinite(H));f=RBFInterpolator(g*[1.,.12],H[np.isfinite(H)],smoothing=.3,kernel='thin_plate_spline',neighbors=120)
allg=np.argwhere(np.ones_like(H,bool));HH=f(allg*[1.,.12]).reshape(H.shape);Hf=np.where(np.isfinite(H),H,HH);Hf[:,0]=H[:,0]
B=np.zeros((NU,NV,3))
for k in range(NU):
    pr=Oc[k]+Hf[k][:,None]*Dr[k];pr,s_=pl(pr);L=s_[-1];yk=Bk[k][1]
    d1=14 if k<iD else np.interp(yk,[-1900,-1500,-800,-480,171,640,850,950,1100,1400,1700,1950,2150],[14,18,28,29,27,13,13,15,32,47,52,45,34])
    d=np.array(TV*L);d[1]=d1;d[2]=d1+(20 if k<iD else 28);d[3]=max(d[3],d[2]+.05*L);d[4]=max(d[4],d[3]+.07*L)
    B[k]=np.stack([np.interp(d,s_,pr[:,q]) for q in range(3)],-1)
# ---- A: hood, height field over (x, y)
V=np.array(MESH['front_clam_sym'].vertices);N=np.array(MESH['front_clam_sym'].vertex_normals)
s=(N[:,2]>.45)&(V[:,2]>300)&(V[:,0]>-60)&~((abs(V[:,0])<12)&(V[:,1]>-1915)&(V[:,1]<-735));Q=V[s]
_,u=np.unique((Q[:,:2]/12).round(),axis=0,return_index=True);Q=Q[u];zf=RBFInterpolator(Q[:,:2],Q[:,2],smoothing=30,kernel='thin_plate_spline',neighbors=120)
P=[];ID={}
def add(key,x):
    if key not in ID: ID[key]=len(P);P.append(np.asarray(x,float))
    return ID[key]
for k in range(NU):
    for j in range(NV): add(('b',k,j),B[k,j])
NA=5                                                                   # a1..a5 (a5 = the pole line)
def ain(k,inner,j):                                                   # a_j on station k: from the body line to the inner point
    b=Bk[k][:2];d=np.linalg.norm(inner-b);f1=14/d;fr=[f1,f1+(1-f1)*.17,f1+(1-f1)*.42,f1+(1-f1)*.70,1.][j-1];return b+fr*(inner-b)
ends=[]
crownx=lambda y:np.interp(y,B0[mono,1],B0[mono,0])
poly=[]
for i,y in enumerate(RY):
    w=np.clip((y-PY)/500,0,1);poly.append((PX*(1-w)+(crownx(y)-150)*w,y))
    if y>-600: poly[-1]=(crownx(y)-150,y)
polerow=[(x,PY-25*(1-(x/PX)**2)) for x in CX]
for i,k in enumerate(range(0,iD)): ends.append((k,np.array(polerow[i])))
ends.append((iD,np.array([PX,PY])))
for i in range(len(RY)): ends.append((iR+i,np.array(poly[i])))
for k in range(iA+1,iDoor+1): ends.append((k,Bk[k][:2]-[150,0]))
Z=lambda q:float(zf(np.array([q]))[0])
Ldg=lambda k,x:float(Bk[k][2]+ (Bk[k][0]-x)*.02)
for k,e in ends:
    for j in range(1,NA+1):
        q=ain(k,e,j);z=Z(q) if k<=iA else Ldg(k,q[0]); add(('b',k,-j),(q[0],q[1],z))
for i,y in enumerate(RY):                                               # sector 3 : columns c x rows r
    e=poly[i][0]
    for m,x in enumerate(CX):
        x_=x*e/PX; add(('h',m,i),(x_,y,Z((x_,y))))
# ---- C: buttress side; from the valley/body line up to the crest and 14 mm over it
crest=np.array([(640,600,960),(622,700,928),(608,770,899),(605,835,886),(604,950,862),(602,1100,826),(597,1400,748),(585,1661,672),(577,1800,632),(562,2050,570),(556,2160,554),(554,2230,546)],float)
for k in range(iDoor,NU):
    y=B[k,0][1]; c=np.array([np.interp(y,crest[:,1],crest[:,i]) for i in range(3)]); b=B[k,0]; d=c-b
    o=np.cross(d,[0,1,0]);o*=np.sign(o[0]+1e-9) if abs(o[0])>.3*np.linalg.norm(o) else np.sign(o[2]);o/=np.linalg.norm(o)
    fr=np.array([.07,.24,.48,.74,.96]);pt=b+fr[:,None]*d
    loc,ri,_=ray.intersects_location(pt+o*200,np.repeat(-o[None],5,0),multiple_hits=False);h=np.zeros(5)
    for q,i in zip(loc,ri): h[i]=np.clip((q-pt[i])@o,-30,40)
    for j in range(5): add(('c',k,j+1),pt[j]+h[j]*o)
    add(('c',k,6),c+ d/np.linalg.norm(d)*12+[-6,0,0])
# ---- E: rear valance: rows continue under the car to the centre
kE=[k for k in range(NU) if B[k,NV-1][1]>1640]
for k in kE:
    b=B[k,NV-1]
    for m,f_ in enumerate((.76,.5,.25,0)):
        x=b[0]*f_; y=b[1]+(1-f_)*np.interp(b[1],[1640,1812,2010],[70,40,10])*.7
        z=np.interp(y,[1700,1812,1862,1896,1930,1959,2010,2070],[52,65,80,93,111,128,162,205]); add(('e',k,m+1),(x,y,z))
F=[]
def quad(*k): F.append([ID[q] for q in k])
for k in range(NU-1):
    for j in range(NV-1): quad(('b',k,j),('b',k,j+1),('b',k+1,j+1),('b',k+1,j))
for k in range(iDoor):
    for j in range(NA): quad(('b',k,-j),('b',k+1,-j),('b',k+1,-j-1),('b',k,-j-1)) if j else quad(('b',k,0),('b',k+1,0),('b',k+1,-1),('b',k,-1))
def hk(m,i):                                                           # sector-3 grid with its shared borders (i = -1: pole row; m = 7: pole line)
    if i==-1: return ('b',m,-NA) if m<iD else ('b',iD,-NA)
    return ('h',m,i) if m<iD else ('b',iR+i,-NA)
for m in range(iD):
    for i in range(-1,len(RY)-1): quad(hk(m,i),hk(m+1,i),hk(m+1,i+1),hk(m,i+1))
ck=lambda k,j:('c',k,j) if j else ('b',k,0)
for k in range(iDoor,NU-1):
    for j in range(6): quad(ck(k,j),ck(k+1,j),ck(k+1,j+1),ck(k,j+1))
ek=lambda k,m:('e',k,m) if m else ('b',k,NV-1)
for k in kE[:-1]:
    for m in range(4): quad(ek(k,m),ek(k,m+1),ek(k+1,m+1),ek(k+1,m))
P=np.array(P)
# the station iDoor is shared by the hood strip (flat ledge) and C at b0 only: a slit above b0, so both sides stay free
KEYS=[None]*len(P)
for k,i in ID.items(): KEYS[i]=k
# grid lines (for fairness): lists of vertex ids
LN=[]
for j in range(-NA,NV):
    ks=range(0,NU) if j>=0 else range(0,iDoor+1)
    LN.append(('v',j,[ID[('b',k,j)] for k in ks]))
for k in range(NU):
    l=[ID[('b',k,j)] for j in range(NV)]
    if k<=iDoor: 
        up=[ID[('b',k,-j)] for j in range(1,NA+1)]
        if k<iD: up+= [ID[('h',k,i)] for i in range(len(RY))]
        elif k>=iR and k<=iA: up+=[ID[('h',m,k-iR)] for m in range(iD-1,-1,-1)]
    else: up=[ID[('c',k,j)] for j in range(1,7)]
    if k in kE: l=l+[ID[('e',k,m)] for m in range(1,5)]
    LN.append(('u',k,up[::-1]+l))
l=[ID[('c',iDoor,j)] for j in range(1,7)];LN.append(('u',iDoor,l[::-1]+[ID[('b',iDoor,j)] for j in range(NV)]))
for j in range(1,7): LN.append(('c',j,[ID[('c',k,j)] for k in range(iDoor,NU)]))
for m in range(1,5): LN.append(('e',m,[ID[('e',k,m)] for k in kE]))
for i in range(len(RY)): pass
LN.append(('a5',0,[ID[('b',iD,-NA)]]+[ID[('b',iR+i,-NA)] for i in range(len(RY))]))
if __name__=='__main__':
    # orient outward, mirror
    c=P[np.array(F)];n=np.cross(c[:,2]-c[:,0],c[:,3]-c[:,1]);cen=c.mean(1)
    cp,_,ti=trimesh.proximity.closest_point(full,cen);sg=np.einsum('ij,ij->i',n,full.face_normals[ti]);print('flip votes',(sg<0).mean())
    on=(abs(P[:,0])<1e-6)|np.array([k[0]=='b' and k[1]==0 for k in KEYS]);P[on,0]=0;nh=len(P);mir=np.arange(nh);ext=[]
    for i in range(nh):
        if not on[i]: mir[i]=nh+len(ext);ext.append(P[i]*[-1,1,1])
    PF=np.vstack([P,ext]);FF=F+[[int(mir[v]) for v in q[::-1]] for q in F]
    if (sg<0).mean()>.5: FF=[q[::-1] for q in FF]
    json.dump(dict(name='miura_skin',P=PF.tolist(),F=FF,crease=[],corners=[],crease_s=[],half=nh,mir=mir.tolist(),lines=[[a,int(b),[int(i) for i in l]] for a,b,l in LN],keys=[list(k) for k in KEYS],iD=iD,iR=iR,iA=iA,iDoor=iDoor,NU=NU,NV=NV,NA=NA),open('out/skin0.json','w'))
    print(len(PF),'pts',len(FF),'quads; stations',NU,'diag',iD,'iA',iA,'iDoor',iDoor); print(np.c_[np.arange(NU),Bk.round(),Mk.round()].astype(int).tolist())
    import viz
    X,T=PF,np.vstack([np.array(FF)[:,[0,1,2]],np.array(FF)[:,[0,2,3]]])
    L=[(X[[q[i],q[(i+1)%4]]],(30,60,220)) for q in FF for i in range(4)]
    for nme in ('nose','fq','rq'): viz.render([(X,T)],viz.camera(nme,1300,900),mode='shade',lines=L,cols=[(.85,.85,.85)],out=f'img/skin0_{nme}.png')
