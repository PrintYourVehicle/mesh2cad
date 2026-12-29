from itk import *
np.set_printoptions(suppress=True,linewidth=200)
def rings(m,ax,gap=.8,lab=''):
    ax=unit(ax);V=m.vertices;h=V@ax;o=np.argsort(h);cut=np.where(np.diff(h[o])>gap)[0]+1;out=[];print('##',lab)
    for g in np.split(o,cut):
        P=np.unique(V[g].round(2),axis=0)
        if len(P)>=5:c,a,R,e=fit_circle(P);print(len(P),'c',c.round(2),'n',(a*np.sign(a@ax)).round(3),'R',round(R,2),'err',round(e,2));out.append(c)
        else:print(len(P),P.tolist())
    return np.array(out)
s=load('shifterAssy_a.chrome',pieces=[1]);c=rings(s,(.09,.124,.988),lab='lever');a=unit(c[-1]-c[0]);print('axis',a)
rings(load('shifterAssy_a.chrome',pieces=[2]),(.128,.146,.981),lab='collar')
w=load('shifterAssy_a.wood_001')
# fit knob axis: minimise spread of r(h)
from scipy.optimize import minimize
V=w.vertices
def f(p,full=False):
    ax=unit((p[0],p[1],1));c0=np.array([p[2],p[3],366.]);h=(V-c0)@ax;r=np.linalg.norm(V-c0-h[:,None]*ax,axis=1);co=np.polyfit(h,r,8);e=r-np.polyval(co,h);return (h,r) if full else (e**2).mean()
x=min((minimize(f,(a[0]/a[2],a[1]/a[2],14,-140),method='Nelder-Mead',options=dict(maxiter=4000,maxfev=4000,xatol=1e-5,fatol=1e-9)) for _ in(0,)),key=lambda q:q.fun)
print('knob',x.x,unit((x.x[0],x.x[1],1)),'rms',x.fun**.5);h,r=f(x.x,True);o=np.argsort(h)
for i in range(0,len(o),6):print(h[o[i:i+6]].mean().round(1),r[o[i:i+6]].round(2))
l=load('handBrake_a.metalpainted_001',pieces=[0]);rings(l,(0,.983,-.181),lab='hb');
rings(load('handBrake_a.metalpainted_001',pieces=[2]),(0,-.992,.127),lab='hbtip')
print(load('handBrake_a.metalpainted_001',pieces=[1]).vertices.round(1))
g=load('handBrake_a.blkleather_mgl');rings(g,(0,1,0),.6,lab='gaiter')
V=g.vertices;print(np.unique(V.round(0),axis=0)[np.argsort(np.unique(V.round(0),axis=0)[:,1])].astype(int).tolist())
for n,i in(('CenterConsoleBezels_a.metalpainted_001',0),('CenterConsoleBezels_a.metalpainted_001',1),('CenterConsoleBezels_a.metalpainted_001',3),('CenterConsoleBezels_a.chrome',4)):rings(load(n,pieces=[i]),(0,.07 if i!=3 else 0,1),lab=n+str(i))
rings(load('shifterAssy_a.rubbertrim'),(0,0,1),.5,lab='rubber')
