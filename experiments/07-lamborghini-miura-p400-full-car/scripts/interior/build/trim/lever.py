from rr import *
G='trim';M='pillarTrim_a.metalpainted_001'
p=Cage('release lever mount');u=A_(0,.503,.864);w=A_(0,.864,-.503)
Y0=A_(0,538.15,463.85);Ln=44.7
box(p,[[[A_(x,0,0)+Y0+u*a+w*b for b in(0,3.95)] for a in(0,Ln)] for x in(634.6,659.6)])
# hub: D shaped boss, flat side on the plate, true circle
H=[(556.95,494.2),(551.0,498.0),(545.4,499.2),(540.8,498.35),(535.7,495.2),(532.1,488.9),(531.95,482.8),(533.4,478.1),(536.85,473.5),(543.,469.75)]
cc=fit_circle([(0,*q) for q in H[1:-1]]);C=A_(0,*cc[0][1:]);R=cc[2];print('hub',C,R,cc[3])
fl=lambda q:Y0+u*((q-Y0)@u)-w*.05
# circle/flat corners
h=(C-Y0)@w;hf=h+.05;ang=np.arccos(np.clip(-hf/R,-1,1)) if abs(hf)<R else 0
a_=np.pi-np.arcsin(np.sqrt(max(0,1-(hf/R)**2)))
th0=np.arccos(-hf/R)   # angle from +w at which the circle meets the plate
T=np.linspace(np.pi-(np.pi-th0),0,1)
half=np.arccos(np.clip(-hf/R,-1,1))
P=[]
tm=np.linspace(np.arccos(-hf/R),2*np.pi-np.arccos(-hf/R),11);P=[C+R*(np.cos(t)*w+np.sin(t)*u) for t in tm]
P=P+[(P[-1]+P[0])/2]                      # 12 points: 10 arc spans + flat split in two
f=1/((4+2*np.cos(tm[1]-tm[0]))/6);P=[C+(q-C)*(f if 0<k<10 else 1) for k,q in enumerate(P)]
g=np.mean(P,0);rows=[]
for x,s in((638.6,.75),(638.6,.955),(639.4,1),(652.9,1),(653.9,.955),(653.9,.75)):rows.append([A_(x,0,0)+g+(q-g)*s for q in P])
# keep the flat side straight on the plate for the side rows
I=p.grid(rows,wrap_v=True);p.cap(I[0]);p.cap(I[-1]);p.crease(I[1:5,0],10);p.crease(I[1:5,10],10)
for r in(1,2,3,4):p.crease(I[r],3 if r in(1,4) else 2,closed=True)
cyl(p,(616.1,542.55,486.9),(638.5,542.55,486.9),[(3.8,0),(5.2,0),(5.8,.6),(5.8,11),(5.8,22.4),(3.8,22.4)],n=8,sharp={4:10})
p.orient('out')
save(p,G,target=load(M,pieces=[0,1,6]),material='metal',views=((-1,-.4,.3),(-.8,-1,.6),(1,-.5,.4)),notes='Mounting plate, D-shaped boss and round pin (three solids). Only on the driver side, as in the source.')
# rod: rounded rectangle section, one bent sweep
r=Cage('release lever rod');cy=[(545.,489.6),(541.6,505.),(538.6,519.5),(540.3,528.),(545.5,537.5),(557,557),(570,578.),(577.6,590.),(585.5,597.6),(596,604.2)]
sec_=[(-6,-3.6),(-4.2,-7.3),(4.2,-7.3),(6,-3.6),(6,3.6),(4.2,7.3),(-4.2,7.3),(-6,3.6)]
I=r.tube([A_(646.7,*q) for q in cy],1,n=8,up=(1,0,0),section=[(b*1.06,a*1.06) for a,b in sec_]);
X=np.array(r.P)[I];
for e in(0,-1):
    q=X[e];j=r.pts(q.mean(0)+(q-q.mean(0))*.6);r.faces(np.array([I[e],j]),wrap_v=True);r.cap(j);r.crease(I[e],10,closed=True)
r.orient('out');save(r,G,target=load('overheadConsole_a.chrome',pieces=[2]),material='chrome',views=((-1,-.4,.3),(1,.4,.3),'front','right'),notes='Rounded-rectangle bar, smooth bends instead of mitred facets; ends closed (hidden in hub and boot).')
# rubber boot: bellows round the rod, flares onto the shelf
b=Cage('release lever boot');P0=A_(646.3,589.5,599.);P1=A_(644.3,632.,631.5);d=unit(P1-P0);sx=unit(A_(1,0,0)-d*d[0]);sy=np.cross(d,sx);n=12;t=2*np.pi*np.arange(n)/n
prof=[(0,9.5),(7,9.),(14.5,9.3),(22,14.6),(32,10.8),(43.5,15.6),(52.5,10.6)]
rows=[]
for s_,q in prof:rows.append([P0+d*s_+q*(np.cos(a)*sx+np.sin(a)*sy) for a in t])
def endring(ctr,a,bb,dirv):
    e=unit(dirv);return [A_(*ctr)+a*np.cos(x)*A_(1,0,0)+bb*np.sin(x)*e for x in t]
e1=endring((640.6,645.9,642.),17.2,19.6,(0,.262,.965));sg=1 if (np.array(e1[3])-A_(640.6,645.9,642.))@(np.array(rows[-1][3])-np.mean(rows[-1],0))>0 else -1
e1=endring((640.6,645.9,642.),17.2,19.6*sg,(0,.262,.965));mid=[A_(*x)*.45+A_(*y)*.55 for x,y in zip(rows[-1],e1)];mid=[np.mean(mid,0)+(q-np.mean(mid,0))*.93 for q in mid]
rows+=[mid,e1]
c0=np.mean(rows[0],0);c1=np.mean(e1,0);rows=[[c0+(q-c0)*.7 for q in rows[0]]]+rows+[[c1+(q-c1)*.7 for q in e1]]
I=b.grid(rows,wrap_v=True);b.crease(I[1],10,closed=True);b.crease(I[-2],10,closed=True);b.cap(I[0]);b.cap(I[-1]);b=interpolate(b);b.orient('out')
save(b,G,target=load('pillarTrim_a.rubbertrim',pieces=[2]),material='rubber',views=((-1,-.4,.3),(1,.4,.3),'front','right'),notes='Bellows made round; the game mesh is a coarse 6-8 sided shape, so deviations are facet size.')
al=load('overheadConsole_a.chrome',M,'pillarTrim_a.rubbertrim',box=((600,520,440),(670,660,670)))
sheet([p,r,b],al,'l1.png',views=((-1,-.4,.3),(-.8,-1,.6),(1,-.5,.4)))
