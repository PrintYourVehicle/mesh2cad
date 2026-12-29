from src import *
from scipy.interpolate import splprep,splev
import sys
from zoom import zoom
Bt=load('seatBeltL_a.seat_belt_001',box=B);St=load('seatBeltL_a.steel',box=B)
T=1.5
def smooth(a,b,s,n,w=None,dens=2.5,W=None):
    """rungs a[i]-b[i] of a game ribbon -> n rungs (closer in bends) along one smooth centre line, half width smoothed"""
    a,b=np.array(a,float),np.array(b,float);k=[]      # split long straight cells, so that the spline stays straight there
    for i in range(len(a)-1):
        m=max(1,int(np.linalg.norm((a[i+1]+b[i+1]-a[i]-b[i])/2)//18));k+=[(1-q)*np.c_[a[i],b[i]]+q*np.c_[a[i+1],b[i+1]] for q in np.arange(m)/m]
    k=np.array(k+[np.c_[a[-1],b[-1]]]);a,b=k[:,:,0],k[:,:,1];C=(a+b)/2;h=(b-a)/2;t=np.gradient(C,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];h-=t*(h*t).sum(1)[:,None];wd=np.linalg.norm(h,axis=1);h/=wd[:,None]
    u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];w=np.ones(len(u)) if w is None else np.array(w,float);tc=splprep(C.T,u=u,s=s,w=w)[0];th=splprep(h.T*20,u=u,s=s*2)[0]
    q=np.linspace(0,u[-1],2000);d2=np.linalg.norm(np.array(splev(q,tc,der=2)),axis=0);w_=1+dens*np.minimum(d2*50,4);k=61;w_=np.convolve(np.pad(w_,k//2,mode='edge'),np.ones(k)/k,'valid');cs=np.r_[0,np.cumsum((w_[1:]+w_[:-1])/2)];q=np.interp(np.linspace(0,cs[-1],n),cs,q)
    C=np.array(splev(q,tc)).T;t=np.array(splev(q,tc,der=1)).T;t/=np.linalg.norm(t,axis=1)[:,None];h=np.array(splev(q,th)).T;h-=t*(h*t).sum(1)[:,None];h/=np.linalg.norm(h,axis=1)[:,None]
    hw=W(q/u[-1]) if W else np.full(n,np.median(wd));return np.stack([C-h*hw[:,None],C,C+h*hw[:,None]],1)
def ribbon(name,C,r,hw,up0,t=T,damp=2):
    """webbing from centre points C, rung directions r, half widths hw. up0: direction of the visible side at the first rung. Control points are the
    given points plus a few damped corrections (exact interpolation overshoots where long and short cells meet at a fold)."""
    C=np.array(C,float);r=np.array(r,float);r/=np.linalg.norm(r,axis=1)[:,None];hw=np.broadcast_to(hw,(len(C),))
    c=Cage(name);I=c.grid(np.stack([C-r*hw[:,None],C,C+r*hw[:,None]],1));c.corner([I[0,0],I[0,-1],I[-1,0],I[-1,-1]]);c.orient()
    P=np.array(c.P);q=P[c.F[0]]
    if np.cross(q[2]-q[0],q[3]-q[1])@np.array(up0)<0:c.F=[f[::-1] for f in c.F]
    X0=P.copy()
    for _ in range(damp):P=P+.7*(X0-limit(c,2)[0][:len(P)]);c.P=P.tolist()
    return thicken(c,t)
def foldpts(c,d,n,R,ang=(80,27,-27,-80),k=1.16):return [c+R*k*(np.cos(np.radians(t))*d+np.sin(np.radians(t))*n) for t in ang]
# ---- shoulder belt (upper / inner side of the webbing), from the top anchor down over the hip bend to the tongue
a=[(626.4,650.8,607.5),(591,502.3,557),(586.9,487.4,550.2),(582.2,474.6,541.2),(576.3,462,528.2),(570.1,451.1,513.5),(561.1,436.7,489.2),(552.9,422.9,464.7),(546.5,410.9,439.4),(541.4,399.6,413.3),(528.3,365.1,335.1),(521.9,339.1,281.1),(516.7,312,233.3),(514.2,294.2,205.8),(511.2,278,186.6),(506.8,261.6,169.9),(496.7,246.2,154.1),(485.1,231.7,145.3),(456.8,201.2,127.1),(446.5,194.2,124.9),(423.7,184.5,126.2),(368,181.7,130.6),(362.1,181.7,135.5),(365.8,178.9,140.2),(376.5,172.8,142.1),(411.5,152.1,133.5)]
b=[(591,650.8,607.5),(553.3,502.1,556.9),(549,487.2,550.1),(544.2,474.5,541.1),(538.1,462,528.1),(531.8,451.1,513.5),(523.1,436.7,489.3),(515,422.9,464.8),(508.8,410.9,439.4),(503.9,399.6,413.3),(491.5,365.1,335.1),(484.4,341.2,281.5),(479.8,317.1,232),(477.9,298.3,196.4),(475.1,286.6,181),(470.9,273.5,168.6),(466.4,265.3,161),(454.9,252.1,152.5),(426.1,222.5,130),(422.9,220.2,128.5),(418.9,218.3,127.4),(375.7,212.1,130.7),(369.8,212.1,135.6),(373.5,210.8,140.4),(384.2,205.3,142.2),(427.1,179.8,133.3)]


X=smooth(a[:21],b[:21],10,19);C1=X[:,1];r1=X[:,2]-X[:,0]
dl=unit([.871,-.491,0]);rl=np.array([.491,.871,0]);z=np.array([0,0,1.]);cf=np.array([418.5,166.3,131.9])
F1=foldpts(cf,dl,z,1.6);bk=[cf-z*1.6-dl*q for q in(6,13,20)]
loop1=[(404,199,128),(388,198,129.2),(374.5,197,130),(366.8,196.4,131.9),(364.2,196.2,135.6),(366.8,195.4,139.6),(374.5,192.3,141.9),(387,185.1,140.9),(400,177.4,137.6),(410,171.4,134.9)]
R1=[(-.02,1,0),(.08,.99,0),(.18,.98,0),(.22,.975,0),(.245,.969,0),(.27,.96,0),(.33,.94,0),(.42,.91,0),(.48,.88,0),rl]+[rl]*7
C=np.vstack([C1,loop1,F1,bk]);r=np.vstack([r1/np.linalg.norm(r1,axis=1)[:,None],R1]);hw=np.r_[np.full(19,18.2),17.8,17.2,16.6,16.2,np.full(13,15.9)]
belt=ribbon('seat belt webbing left',C,r,hw,(0,-.5,.8))
# ---- short belt on the tunnel side: one webbing from its rear anchor over the bolster, round the buckle bar and back down to its front anchor
a2=[(143.9,230,158.1),(143.9,204.7,180.2),(147.4,192.2,185.5),(164.7,176.9,191.4),(181.8,169.5,186.7),(203.8,163.2,171.1),(228.3,158.1,148.6)]
b2=[(139.5,197.1,152),(139.5,171.8,174.1),(142.9,161.9,179.4),(160.3,148.7,185.3),(177.4,139.2,186.5),(200.6,133.3,173.6),(223.8,127.3,153.8)]
b3=[(140.3,110.4,149.5),(139.7,112.9,174.6),(155.6,113.4,186.0),(174.5,117.5,185.4),(193.1,121.3,177.1),(216.6,131.2,153.3)]
a3=[(140.3,139.8,145.8),(139.7,139.8,170.9),(149.3,139.6,183.0),(173.5,143.4,184.5),(196.2,146,173.1),(220.8,157.7,147)]
U=smooth(a2,b2,3,10);L=smooth(a3,b3,3,10)
bar=np.array([.143,.977,-.165]);fd=unit([.741,-.173,-.65]);fd=unit(fd-bar*(fd@bar));fn=np.cross(fd,bar);fn*=np.sign(fn[2]);R2=4.1
top=np.array([226,142.7,151.2]);cf2=top+fd*9.5-fn*R2;F2=foldpts(cf2,fd,fn,R2)
def nrm(X):
    t=np.gradient(X[:,1],axis=0);n=np.cross(t,X[:,2]-X[:,0]);n/=np.linalg.norm(n,axis=1)[:,None];return n*np.sign(n[-1,2])
Lo=L[:,1]-(T+.6)*nrm(L);uu=lambda X:(X[:,2]-X[:,0])/np.linalg.norm(X[:,2]-X[:,0],axis=1)[:,None]
sg=lambda r:r*np.where(r[:,1]<0,-1,1)[:,None]
C2=np.vstack([U[:-1,1],top[None],F2,Lo[:-1][::-1]]);r2=np.vstack([sg(uu(U))[:-1],[bar]*5,sg(uu(L))[:-1][::-1]])
short=ribbon('seat belt buckle webbing left',C2,r2,15.8,(-.6,0,.8))
# ---- steel: tongue (two slots) and buckle plate, 1.5 mm sheet
def plate(us,vs,o,u,r,cells,skip,corners,skew=lambda a,b:b):
    u,r=unit(u),unit(r);n=np.cross(u,r);c=Cage('p');id_={}
    for i,j in cells:
        if (i,j) in skip:continue
        q=[]
        for p in((i,j),(i+1,j),(i+1,j+1),(i,j+1)):
            if p not in id_:id_[p]=c.pts([np.array(o)+u*us[p[0]]+r*skew(us[p[0]],vs[p[1]])])[0]
            q.append(id_[p])
        c.F.append(q)
    c.corner([id_[p] for p in corners]);c.orient(lambda p:n);return thicken(c,T)
us=[0,2.6,5.6,11.8,14.8,18.6,22.5,27.2,33.8,38];vs=[-20.3,-16.7,-13.5,-9.8,-4.8,4.8,9.8,13.5,16.7,20.3]
cells=[(i,j) for i in range(5) for j in range(9)]+[(i,j) for i in range(5,9) for j in(3,4,5)]
sk={(i,j) for i in(1,2,3) for j in range(1,8)}|{(7,4)}
tongue=plate(us,vs,(410.4,171.1,133.35),(.87,-.492,-.03),(.492,.871,-.002),cells,sk,[(1,1),(1,8),(4,1),(4,8),(7,4),(7,5),(8,4),(8,5)])
us=[0,3,6,13,16,20,34,48.5,52.3];vs=[-20.6,-17.5,-14,0,14,17.5,20.6]
sk={(i,j) for i in(1,2,3) for j in range(1,5)};buck=plate(us,vs,(224.9,143.25,147.15),(.945,-.178,-.262),(.131,.979,-.158),[(i,j) for i in range(8) for j in range(6)],sk,[(0,0),(0,6),(8,0),(8,6),(1,1),(1,5),(4,1),(4,5)],lambda a,b:b+.6*a/52*(1 if abs(b)>1 else .5)+(a/52*.8 if b>1 else 0))
steel=Cage('seat belt steel left');steel.add(tongue);steel.add(buck)
if 'save' in sys.argv:
    web=Cage('seat belt left');web.add(belt);web.add(short)
    save(web,'seats',target=Bt,mirror_copy=True,material='belt',views=('front34','rear34','left'),notes='Two webbings, 1.5 mm thick closed strips: shoulder belt (36 mm, narrowing to 32 mm at the tongue as in the game mesh) and short tunnel-side belt (32 mm). Both now run as one continuous strip through the slot and round the bar of the steel part; the game mesh stops or merges there. Kinked game polylines are smoothed. Ends at the anchors are simply cut, as in the game mesh.')
    save(steel,'seats',target=St,mirror_copy=True,material='chrome',views=('front34','top',(-.4,-.6,1)),notes='Tongue with two slots and buckle plate, 1.5 mm sheet; the game mesh has no further buckle detail and no anchor plates. The free end of the buckle plate is raised about 3 mm so that it lies on the fuller seat pleats instead of sinking in.')
