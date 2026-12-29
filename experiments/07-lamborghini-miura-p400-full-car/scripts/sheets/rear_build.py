from rear_fit import *
from rear_curves import RC,TP,path
import skinlib as S
from loops import loops
VR,NR=np.array(RC.vertices),np.array(RC.vertex_normals);VT,NT=np.array(TP.vertices),np.array(TP.vertex_normals)
# corner-free vertex normals are poor at folds; the robust weights and the normal test handle the rest
def ycut(C,y): C=np.asarray(C);o=np.argsort(C[:,1],kind='stable');return np.array([np.interp(y,C[o,1],C[o,k]) for k in range(3)])
def xcut(C,x): C=np.asarray(C);o=np.argsort(C[:,0],kind='stable');return np.array([np.interp(x,C[o,0],C[o,k]) for k in range(3)])
LP=[VR[l] for l in loops(RC)]
def seg(L,a,b,test):
    """piece of a closed loop from the point nearest a to the point nearest b, the way round on which test() holds"""
    Q=L[:-1];i,j=[int(np.argmin(np.linalg.norm(Q-np.array(p),axis=1))) for p in (a,b)];n=len(Q)
    c1=Q[[(i+k)%n for k in range((j-i)%n+1)]];c2=Q[[(i-k)%n for k in range((i-j)%n+1)]];return c1 if test(c1) else c2
# ---------- curves on the skin
crest=path(RC,[(607,835,886),(602,1100,826),(585,1661,672),(577,1800,632),(556,2160,554)],1);crest=np.vstack([crest[:-1],[556,2163,554]])
crest=S.project(S.fair(crest,260))[0];S.save('rear_crest',crest)
top=path(RC,[(556,2163,554),(722,2156,539),(766,2113,401),(754,2092,341)],1);low=path(RC,[(754,2092,341),(701,2034,218),(588,2005,168)],1)
b2=next(l for l in LP if abs(l[:,1].min()-1986)<3)
val=seg(b2,(588,2005,168),(0,2010,162),lambda c:c[:,2].max()<200 and c[:,0].min()>-5)
te=np.vstack([crest[-1:],top[1:],low[1:],val[1:]]);te[-1,0]=0
raw=S.fair(te,75);q,_,d=S.project(raw);S.save('tail_edge',q);print('tail edge: skin to mesh edge distance p50/max',np.median(d).round(2),d.max().round(2),'at',raw[np.argmax(d)].round());TE=q
# ---------- rail
inner=path(RC,[(579,903,863),(573,1177,793),(555,1598,675)],1)
L0=LP[0];L1=next(l for l in LP if abs(l[:,1].min()-1671)<3)
gap=seg(L1,(548,1673,651),(521,2167,551),lambda c:c[:,0].min()>400)
Y=[835,858,881,898,960,1060,1170,1290,1410,1520,1598,1624,1648,1672,1740,1840,1940,2020,2071,2110,2140,2163];G=[]
inn=np.vstack([inner[1:],[549,1624,665],[548,1648,657.5],gap])
for y in Y:
    a=ycut(crest,min(y,crest[-1,1]))
    b=np.array([551.5,y+(-2 if y==835 else 0),884.5]) if y<870 else np.array([550,881,875.5]) if y==881 else np.array([579,898,864]) if y==898 else np.array([521,2167,551.]) if y==2163 else ycut(inn,y)
    f=(1,.62,.28,0)
    r=[b+(a-b)*t for t in f]
    if y<890: r[2]=np.array([582,b[1]*.5+a[1]*.5,ycut(crest,y)[2]-5]);r[1]=(r[0]+r[2])/2
    G.append(r)
rail=Sheet('rail',G);nr=len(Y)
ie=np.vstack([[551.5,833,884.5],[551,858,881],[550,881,875.5],[579,898,864],inn])
rail.pull('v',0,crest,60);rail.pull('v',3,ie,20);rail.corner|={(0,0),(0,3),(nr-1,0),(nr-1,3),(2,3),(3,3),(11,3),(13,3)}
for u in (0,2,3,11,13,nr-1): rail.fix[(u,3)]=G[u][3]
rail.fix[(0,0)]=crest[0];rail.fix[(nr-1,0)]=crest[-1]
def near(P,C): return cKDTree(dens(C,2)).query(P)[0]
sel=lambda V,x0,x1,y0,y1,z0,z1:(V[:,0]>=x0)&(V[:,0]<=x1)&(V[:,1]>=y0)&(V[:,1]<=y1)&(V[:,2]>=z0)&(V[:,2]<=z1)
railsel=sel(VR,515,608,834,2164,520,890)&(VR[:,0]>np.interp(VR[:,1],[834,881,898,1598,1624,1672,2071,2167],[551,551,578.5,554.5,549,547.5,518,520]))&(VR[:,2]>np.interp(VR[:,1],ie[:,1],ie[:,2])-3)&(VR[:,2]<np.interp(VR[:,1],crest[:,1],crest[:,2])+1)&(VR[:,0]<np.interp(VR[:,1],crest[:,1],crest[:,0])+.5)
rail.fit(VR[railsel],NR[railsel],lam=2e6,smooth_v=.002)
# ---------- cross bars
f1=path(RC,[(0,885,907),(419,883,891),(546,884,875)],1);f1=np.vstack([f1[f1[:,0]<515],[550,881,875.5]]);f1[:,1]=881.5;f1[:,2]+=np.where(f1[:,0]<520,1.0,0)
X=[0,140,280,410,521,550];fr=seg(L0,(0,783,924),(552,833,885),lambda c:c[:,1].max()<840)
G=[]
for i,x in enumerate(X):
    a=rail.G[0,3] if i==5 else np.array([521,786,897.]) if i==4 else xcut(fr,x);b=rail.G[2,3] if i==5 else xcut(f1,x);m=rail.G[1,3] if i==5 else (a+b)/2;G.append([a,m,b])
bar1=Sheet('front bar',G,'u0');bar1.pull('v',0,fr);bar1.pull('v',2,f1);bar1.corner|={(4,0),(5,0),(5,2)}
for j in range(3): bar1.fix[(5,j)]=G[5][j]
bar1.fix[(4,0)]=G[4][0]
s_=sel(VR,-1,546,780,882,870,930);bar1.fit(VR[s_],NR[s_],lam=2e7,smooth_v=.01)
f2=path(RC,[(0,1624,690),(355,1624,681),(544,1624,669)],1);f2=np.vstack([f2[f2[:,0]<520],rail.G[11,3]]);bk=seg(L0,(0,1671,672),(543,1671,657),lambda c:c[:,0].min()>-5) if np.min(np.linalg.norm(L0-[0,1671,672],axis=1))<15 else None
if bk is None:
    for l in LP:
        if np.min(np.linalg.norm(l-[0,1671,672],axis=1))<15: bk=seg(l,(0,1671,672),(543,1671,657),lambda c:c[:,0].min()>-5 and c[:,1].max()<1700)
bk=np.vstack([bk[bk[:,0]<535],rail.G[13,3]])
X=[0,140,280,410,548];G=[]
for i,x in enumerate(X):
    a=rail.G[11,3] if i==4 else xcut(f2,x);b=rail.G[13,3] if i==4 else xcut(bk,x);G.append([a,rail.G[12,3] if i==4 else (a+b)/2,b])
bar2=Sheet('rear bar',G,'u0');bar2.pull('v',0,f2);bar2.pull('v',2,bk);bar2.corner|={(4,0),(4,2)}
for j in range(3): bar2.fix[(4,j)]=G[4][j]
s_=sel(VR,-1,530,1625,1672,640,692);bar2.fit(VR[s_],NR[s_],lam=2e7,smooth_v=.01)
# ---------- turned-down lip round the engine opening: shares the edge points of the bars and the rail
l3=next(l for l in LP if abs(l[:,1].min()-898)<3 and abs(l[:,1].max()-1617)<3)
bot=seg(l3,(0,900,881),(0,1616,660),lambda c:c[:,0].min()>-5)
T_=[bar1.G[i,2] for i in range(6)]+[rail.G[i,3] for i in range(3,11)]+[bar2.G[i,0] for i in range(4,-1,-1)]
Bp=[]
for i,t in enumerate(T_):
    if i<5: q=bot[(bot[:,1]<935)];w=xcut(q,min(t[0]*.99,560))
    elif i==5: w=np.array([568,905,843.])
    elif i<len(T_)-5: w=ycut(bot[bot[:,0]>535],np.clip(t[1],918,1602))
    else: q=bot[bot[:,1]>1600];w=xcut(q,min(t[0],542))
    if i==len(T_)-5: w=np.array([549.5,1616.8,637.])
    Bp.append(w)
G=[[t,(t+b)/2,b] for t,b in zip(T_,Bp)];n=len(G)
lip=Sheet('opening lip',G);lip.pull('v',2,bot,15);lip.corner|={(0,0),(0,2),(n-1,0),(n-1,2),(5,0),(6,0),(n-5,0),(n-5,2)}
for i in range(n): lip.fix[(i,0)]=T_[i]
lip.fix[(0,2)]=bot[0]*[0,1,1];lip.fix[(n-1,2)]=bot[-1]*[0,1,1]
s_=(near(VR,bot)<34)&(near(VR,np.array(T_))<400)&(VR[:,0]>-1)&(VR[:,1]>880)&(VR[:,1]<1625)&(VR[:,0]<np.interp(VR[:,1],[881,898,1598,1624],[552,579.5,556,550]))&(VR[:,2]<np.interp(VR[:,1],[880,890,1610,1625],[900,1000,1000,1000]))
lip.fit(VR[s_],NR[s_],lam=2e6,smooth_v=.02)
class Mir(Sheet):
    def cage(s):
        P,F,cr,cs,co,a,b,c=super().cage();n=len(P);Q=P*[-1,1,1];return np.vstack([P,Q]),F+[[v+n for v in f[::-1]] for f in F],cr+[[x+n,y+n] for x,y in cr],cs+cs,co+[x+n for x in co],a,b,c
def both(s): m=Mir.__new__(Mir);m.__dict__=s.__dict__;return m
join('rear_frame',[both(rail),bar1,bar2,both(lip)],'sec/rear_frame.json',RC)
# ---------- rear face
fold=path(RC,[(0,2104,342),(385,2098,342),(750,2092,341)],1)
i_=int(np.argmin(np.linalg.norm(TE-[754,2092,341],axis=1)));corner=TE[i_]
fold=np.vstack([fold[fold[:,0]<735],corner])
val_=path(RC,[(515,2142,505),(742,2122,464),(754,2092,343)],-1)
seam=seg(L1,(0,2160,517),(515,2142,505),lambda c:c[:,0].min()>-5 and c[:,2].max()<530)
# inner edge of the bevel: from the tail-panel gap, round the outer corner, down to the end of the tail edge
vv=np.array([(515,2142.5,506),(560,2141.5,506.5),(610,2140,506),(655,2138,503.5),(693,2134,496),(722,2128,481),(741,2122,461),(752,2115.5,436),(757,2107,404),(757,2099,374),corner])
vv=S.fair(vv,90)
cols=[0,130,260,390,515,600,675]
sd=dens(vv,1);ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(sd,axis=0),axis=1))]
upper=[xcut(seam,x) if x<515 else sd[np.argmin(abs(sd[:,0]-x)+(sd[:,2]<470)*999)] for x in cols]+[sd[np.argmin(abs(sd[:,2]-486)+(sd[:,0]<690)*999)]]
cu=ln[np.argmin(np.linalg.norm(sd-upper[-1],axis=1))]
right=[sd[np.argmin(abs(ln-(cu+(ln[-1]-cu)*t)))] for t in (0,.34,.67,1)]
lowx=[0,130,260,390,515,600,680];lower=[xcut(fold,x) for x in lowx]+[corner]
G=[[u+(l-u)*t for t in (0,.34,.67,1)] for u,l in zip(upper,lower)];G[-1]=right
face=Sheet('face',G,'u0');nf=len(G)-1
face.pull('v',0,np.vstack([seam[seam[:,0]<510],vv]),20);face.pull('v',3,fold,20);face.pull('u',nf,vv,20);face.corner|={(nf,3)};face.fix[(nf,3)]=corner
tl=next(l for l in LP if abs(l[:,1].min()-2100)<3 and l[:,0].min()>470);from scipy.interpolate import splprep,splev
_t=dens(tl,2.);_k=splprep(_t[:-1].T.tolist()+[] if False else np.vstack([_t[:-1],_t[:1]]).T.tolist(),per=1,s=len(_t)*.45,quiet=1)[0];OV=np.array(splev(np.arange(300)/300,_k)).T
_d1=np.gradient(OV,axis=0);_d2=np.gradient(_d1,axis=0);print('taillight curvature sign changes',int((np.diff(np.sign(np.cross(_d1,_d2)[:,1][5:-5]))!=0).sum()))
s_=sel(VR,-1,757,2085,2162,343,518)&(near(VR,OV)>9);from_=__import__('shapely.geometry',fromlist=['x']);pg=from_.Polygon(np.vstack([dens(vv,5)[:,[0,2]],[[0,341],[0,520],[515,520]]])).buffer(0);s_&=np.array([pg.contains(from_.Point(v[0],v[2])) for v in VR])
ps,fi=trimesh.sample.sample_surface(RC,60000,seed=2);nn=RC.face_normals[fi]
q_=sel(ps,-1,752,2085,2162,346,512)&(nn[:,1]>.8)&(near(ps,OV)>6)&np.array([pg.contains(from_.Point(v[0],v[2])) for v in ps]);print('face samples',q_.sum())
face.fit(np.vstack([VR[s_],ps[q_]]),np.vstack([NR[s_],nn[q_]]),lam=2e8,smooth_v=1,wd=.3)
ft=viz.limit(dict(P=face.cage()[0].tolist(),F=face.cage()[1],crease=[],corners=face.cage()[4]),5);fm=trimesh.Trimesh(ft[0],ft[1],process=False)
OVp=trimesh.proximity.closest_point(fm,OV)[0];S.save('taillight',OVp,True);print('taillight outline: smooth vs mesh p50/max',np.percentile(cKDTree(dens(np.vstack([OV,OV[:1]]),.5)).query(tl)[0],[50,100]).round(2),'moved to face by max',np.linalg.norm(OVp-OV,axis=1).max().round(2))
# bevel between the tail edge and the face
seg_te=TE[:i_+1];st=np.vstack([[521,2167,551.5],[538,2165.5,553.5],seg_te]);sl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(st,axis=0),axis=1))]
inn_=np.array([face.G[i,0] for i in range(4,nf+1)]+[face.G[nf,j] for j in (1,2,3)])
G=[]
for i,p in enumerate(inn_):
    if i==0: o=np.array([521,2167,551.])
    elif i==len(inn_)-1: o=corner
    else:
        dirn=[None,(600,2162,551),(680,2160,548),(738,2151,519),(767,2126,440),(766,2112,398)][i];o=st[np.argmin(np.linalg.norm(st-dirn,axis=1))]
    G.append([o,(o+p)/2,p])
bev=Sheet('bevel',G);nb=len(G)-1
bev.pull('v',0,st,40);bev.corner|={(0,0),(0,2),(nb,0),(nb,2)}
for i in range(nb+1): bev.fix[(i,2)]=inn_[i]
bev.fix[(0,0)]=np.array([521,2167,551.])
s_=(near(VR,st)<48)&(near(VR,vv)<50)&(VR[:,0]>520)&(VR[:,2]>345)&(near(VR,OV)>12)&(near(VR,st)>1.5)&(NR[:,1]>.45);s_&=~np.array([pg.contains(from_.Point(v[0],v[2])) for v in VR]);bev.fit(VR[s_],NR[s_],lam=3e6,smooth_v=.05)
# lower return flange, and the turned-in lip of the side skin below it
rb=seg(b2,(0,2073,339),(746,2061,336),lambda c:c[:,2].min()>330)
G=[[face.G[i,3],xcut(rb,min(face.G[i,3][0],742))] for i in range(nf+1)]
ret=Sheet('lower return',G,'u0');ret.pull('v',1,rb,15);ret.corner|={(nf,0),(nf,1)}
for i in range(nf+1): ret.fix[(i,0)]=face.G[i,3]
ret.fit(np.zeros((0,3)),np.zeros((0,3)),lam=1e6)
sg_=seg(b2,(746,2061,336),(590,1988,171),lambda c:c[:,0].min()>585)
i2=int(np.argmin(np.linalg.norm(TE-[588,2005,168],axis=1)));lo=TE[i_:i2+1];ns=8;q=np.linspace(0,1,ns)
a_=dens(lo,1);b_=dens(sg_,1);G=[[a_[int(t*(len(a_)-1))],b_[int(t*(len(b_)-1))]] for t in q]
sl_=Sheet('lower side lip',G);sl_.pull('v',0,lo,40);sl_.pull('v',1,S.fair(sg_,90),20);sl_.corner|={(0,0),(0,1),(ns-1,0),(ns-1,1)}
for u in (0,ns-1):
    for j in (0,1): sl_.fix[(u,j)]=G[u][j]
sl_.fit(np.zeros((0,3)),np.zeros((0,3)),lam=1e5)
join('rear_face',[face,both(bev),ret,both(sl_)],'sec/rear_face.json',RC)
# ---------- tail panel
lt=VT[loops(TP)[0]];side=seg(lt,(541,1680,649),(514,2169,554),lambda c:c[:,0].min()>300)
frt=seg(lt,(0,1680,668),(541,1680,649),lambda c:c[:,1].max()<1700)
bt=seg(lt,(0,2164,524),(508,2149,516),lambda c:c[:,1].min()>2100 and c[:,2].max()<530)
s200=np.unique(trimesh.intersections.mesh_plane(TP,[1,0,0],[200,0,0]).reshape(-1,3).round(2),axis=0)
Xc=[0,180,350,1e3]
vl=np.array([(0,2076,535.8),(122,2076,535.8),(243,2074,534.8),(355,2072,533),(434,2070,531),(512,2068,528.5)]);ed=path(TP,[(0,2186,566),(243,2181,564),(514,2169,554)],1,'tp')
print('tail top edge',ed.round().tolist())
end=lambda y:ycut(side,y);G=[]
for i,x in enumerate(Xc):
    e=i==3;f=end(1680) if e else xcut(frt,x);v=end(2069) if e else xcut(vl,x);t=ed[-1] if e else xcut(ed,x);b=np.array([508,2149,516.]) if e else xcut(bt,x)
    G.append([f,f+(v-f)*.33,f+(v-f)*.67,v,(v+t)/2,t,b])
if True:
    for j,k in ((1,.33),(2,.67)): G[3][j]=end(1680+k*389)
tail=Sheet('tail panel',G,'u0');tail.crease=[('v',3,3.0),('v',5,3.0)]
tail.pull('v',0,frt,20);tail.pull('u',3,np.vstack([side,bt[-1:]]),20);tail.pull('v',6,bt,20);tail.corner|={(3,0),(3,5),(3,6)}
for j,x in ((0,side[0]),(5,ed[-1]),(6,bt[-1])): tail.fix[(3,j)]=x
ps,fi=trimesh.sample.sample_surface(TP,1500,seed=2);q_=ps[:,0]>-1;s_=(VT[:,0]>-1)
tail.fit(np.vstack([VT[s_],ps[q_]]),np.vstack([NT[s_],TP.face_normals[fi][q_]]),lam=2e6,smooth_v=.3,wd=.5)
join('tail_panel',[tail],'sec/tail_panel.json',TP)
