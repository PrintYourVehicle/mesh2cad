from k import *
from scipy.interpolate import CubicSpline,PchipInterpolator
G='trim'
h=load('pillarTrim_a.fabric_001',pieces=[0]);V=h.vertices
# --- groove centre line (control points of a quadrant half ring): straight sides, round corners of even radius
def cornerpts(apex,u,v,d,dl):  # u,v unit directions away from the apex along both sides
    a=A_(*apex);return a+A_(*u)*d,a+unit(A_(*u)+A_(*v))*dl,a+A_(*v)*d
front=lambda x:167.6+13.*(np.abs(x)/440)**2;rear=lambda x:601.2+2.6*(np.abs(x)/447)**2
sx=lambda y:np.interp(y,[180,230,380,565,604],[438.6,440,445.3,446.6,447.2])
xs=[0,110,215,310]
Rf,Rr=46.,38.
def corner(apex,ux,uy,R):
    d=1.1*R;t=(6*(.4142*R)-2*d/np.sqrt(2))/4;return cornerpts(apex,ux,uy,d,t)
f1,f2,f3=corner((438.8,front(438)),(-1,-.05),(0.03,1),Rf);r3,r2,r1=corner((447.2,rear(447)),(0,-1),(-1,-.01),Rr)
f1[1]=front(f1[0]);r1[1]=rear(r1[0]);f3[0]=sx(f3[1]);r3[0]=sx(r3[1])
ym=np.linspace(f3[1],r3[1],4)[1:-1]
C=[A_(x,front(x)) for x in xs]+[f1,f2,f3]+[A_(sx(y),y) for y in ym]+[r3,r2,r1]+[A_(x,rear(x)) for x in xs[::-1]]
C=np.array(C);n=len(C);iF=5;iR=iF+1+len(ym)+2
N=np.zeros_like(C)
for i in range(n):
    a=C[max(i-1,0)];b=C[min(i+1,n-1)];t=unit(b-a);N[i]=(t[1],-t[0])
N[0]=(0,-1);N[-1]=(0,1);S=np.ones(n);S[[iF,iR]]=1.146
ring=lambda o:C+N*(o*S)[:,None]
# --- base height of the panel without the groove: smooth crown through the mesh points beside the groove and inside it
from matplotlib.path import Path
q=np.vstack([ring(14),(ring(14)*[-1,1])[::-1]]);o=np.vstack([ring(21),(ring(21)*[-1,1])[::-1]]);pk=np.vstack([ring(5),(ring(5)*[-1,1])[::-1]]);pi=np.vstack([ring(-5),(ring(-5)*[-1,1])[::-1]])
ins=Path(o).contains_points(V[:,:2])&~(Path(pk).contains_points(V[:,:2])&~Path(pi).contains_points(V[:,:2]))
Vs=np.vstack([V,trimesh.sample.sample_surface(h,6000,seed=2)[0]]);Vs=np.vstack([Vs,Vs*[-1,1,1]]);ins=(Path(o).contains_points(Vs[:,:2])&~Path(pk).contains_points(Vs[:,:2]))|Path(pi).contains_points(Vs[:,:2]);B=Vs[ins];mon=lambda x,y:np.stack([np.ones_like(x),y,y*y,y**3,x*x,x*x*y,x*x*y*y,x**4],-1)
nx=lambda P:(P[...,0]/450,(P[...,1]-385)/220)
co=np.linalg.lstsq(mon(*nx(B)),B[:,2],rcond=None)[0];res=mon(*nx(B))@co-B[:,2];print('crown fit residual',abs(res).max().round(2),res.std().round(2),len(B))
base=lambda P:mon(*nx(np.asarray(P,float)))@co
# --- outline (true points), rays: ring point i -> outline point i
fr=np.array([[0,86.2,928],[134.1,86.4,927],[247,88.6,925],[321.8,92.5,922.1],[410.1,102.1,915.2],[495.5,116.2,905.6],[541.1,124.6,900.7]]);re=np.array([[0,714.2,905.5],[138.9,713.4,902],[237.9,712.2,898.3],[329,711,894.2],[413.3,709.6,890.1],[495.2,707.6,883.8],[564,705.4,875.5]])
sd=np.array([[544.2,161.8,902.6],[544.6,230.6,903.2],[552,380.2,898.8],[560,549.7,887.9],[565,684.3,877.4],[565.4,705,875.3]])
ev=lambda T,x,k:np.array([x if j==k else np.interp(x,T[:,k],T[:,j]) for j in range(3)])
sm=lambda T,x,k:np.array([x if j==k else float(PchipInterpolator(T[:,k],T[:,j])(x)) for j in range(3)])
O=[sm(fr,x,0) for x in(0,140,280,412,541.1)]+[A_(521.8,161.6,902.7)]+[sm(sd,y,1) for y in(161.8,300,460,686)]+[A_(565,705.3,874.6)]+[sm(re,x,0) for x in(546,400,270,138,0)]
O=np.array(O);assert len(O)==n,(len(O),n)
c=Cage('headliner');rows=[O]
r15=ring(15);r15=np.c_[r15,base(r15)]
w=np.linalg.norm(O-r15,axis=1);rows+=[r15+(O-r15)*(20*S/w)[:,None],r15]
for o_,dz in((8,0),(0,5.2),(-8,0),(-15,0)):
    r=ring(o_);rows.append(np.c_[r,base(r)+dz])
I=c.grid(rows);J=I[-1]
# inner panel grid between front arc and rear arc
P=np.array(c.P);nx_=iF;L=J[iF:iR+1];bot=P[J[:iF+1]];top=P[J[iR:]][::-1];left=np.c_[np.zeros(len(L)),np.interp(np.linspace(0,1,len(L)),[0,1],[bot[0,1],top[0,1]])]
yy=P[L][:,1];left[:,1]=bot[0,1]+(yy-yy[0])/(yy[-1]-yy[0])*(top[0,1]-bot[0,1])
g=coons(np.c_[bot[:,:2],bot[:,0]*0],np.c_[top[:,:2],top[:,0]*0],np.c_[left,left[:,0]*0],np.c_[P[L][:,:2],P[L][:,0]*0]);g[...,2]=base(g[...,:2]);g[:,0,0]=0
c.grid(g);c.P=[[0. if abs(p[0])<1e-6 else p[0],p[1],p[2]] for p in c.P]
c.weld();c.mirror();c.orient(lambda p:(0,0,-1))
outline_corners(c,skip=[(s*565,705.3,874.6) for s in(1,-1)])
if __name__=='__main__':
    save(c,G,target=h,solid=3.0,material='fabric',views=('bottom',(.3,-.8,-1),'front34'),notes='Groove has one constant width (the mesh groove is faceted), smooth crown instead of the 4.5 mm centre-line ridge of the mesh; one constant width and depth all the way round, round corners R46 front / R38 rear.')
    sheet(c,h,'h1.png',views=('bottom',(.3,-.8,-1)),crop=((480,190,900),260));sheet(c,h,'h2.png',views=('bottom',(.3,-.8,-1)),crop=((480,620,890),260))
