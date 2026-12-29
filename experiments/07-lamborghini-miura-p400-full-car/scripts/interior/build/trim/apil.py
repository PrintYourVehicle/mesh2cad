from aps import *
from itk import _cp
from scipy.interpolate import UnivariateSpline
G='trim'
KG=[(684.4,-227.7,602.3),(682.9,-193.5,632.9),(673.2,-144.9,684.1),(644.1,-75.6,738.3),(603.7,3.9,799.7),(561.9,74.6,852.7)]
def isect(p,d,q,e):
    A=np.c_[d,-np.asarray(e)];s=np.linalg.lstsq(A,q-p,rcond=None)[0];return (p+d*s[0]+q+e*s[1])/2
cols=[]
# forward end
def col(E0,ap,K,b=None,E5=None,d1=9,d3=None):
    E0,ap,K=[A_(*x) for x in(E0,ap,K)];L=np.linalg.norm(K-ap);r=[E0,toward(ap,E0,d1),ap,toward(ap,K,min(6,.45*L) if d3 is None else d3),K]
    if E5 is not None:
        E5=A_(*E5);r+=[A_(*x) for x in b] if b else [K+(E5-K)/3,K+(E5-K)*2/3];r+=[E5]
    return r
cols.append(col((726.1,-508,549.2),(684.6,-521.6,547.6),(688.8,-523.2,577.8)))
for y,ex in((-420,728.),(-340,727.9),(-280,728.6)):
    p=sec(a,(0,y,0),(0,1,0))[0]
    if p[0][2]<p[-1][2]:p=p[::-1]
    z0=p[-1][2];cols.append(col((ex,y,z0),(684.,y,p[p[:,0]<692][-1][2]-.4),(np.interp(y,[-520,-242],[688.4,684.5]),y,np.interp(y,[-520,-242],[577.8,578.6]))))
cols.append(col((728.8,-236.,567.),(684.2,-236.8,566.2),(684.4,-241.6,579.),[(690.2,-243.6,598.5),(705.5,-246.5,620.5)],(722.3,-245.1,619.3)))
for (o,n),k in zip([st[i] for i in(4,5,6,7,8,9)],KG):
    p=max(sec(a,o,n),key=len);k=A_(*k)
    if np.linalg.norm(p[-1]-A_(*o))>3:p=p[::-1]
    i=np.linalg.norm(p-k,axis=1).argmin();L=resample(p[i:],60);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];T=s[-1]
    at=lambda x:np.array([np.interp(x,s,L[:,j]) for j in range(3)])
    mid=None
    if len(cols)==5:mid=[(693,-234.2,614.2),(706,-239.3,623.9)]
    if len(cols)==6:mid=[(688.5,-199.3,641.5),(697.5,-201.4,647)]
    ap=isect(at(T),unit(at(T-15)-at(T)),k,unit(at(6)-k));cols.append(col(p[-1],ap,p[i],mid,p[0]))
cols.append(col((544.2,161.8,902.6),(520.3,161.8,902.7),(521.6,149.6,905),None,(538.2,130.5,900.4),d3=5))
if __name__=='__main__':
    for x in cols:print([y.round(1).tolist() for y in x])

c5=[.6*x+.4*y for x,y in zip(cols[5],cols[6])];c5[:4]=[.85*x+.15*y for x,y in zip(cols[5][:4],cols[6][:4])]
for k in(5,6):c5[k]=_cp(a,[c5[k]])[0][0]
cols[5]=c5
nJ=4;F=np.array([x[:5] for x in cols]);U=np.array([x[5:] for x in cols[nJ:]])
# smooth every row along the spine (removes the game facets), ends and junction fixed
SM=float(sys.argv[1]) if len(sys.argv)>1 else 6.
def smooth(R,s,fix):
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=1))];w=np.ones(len(R));w[fix]=50
    return np.stack([UnivariateSpline(t,R[:,k],w=w,s=s,k=3)(t) for k in range(3)],1)
for r in range(5):F[:,r]=np.r_[smooth(F[:nJ+1,r],1.,[0,nJ]) if 0 else F[:nJ,r],smooth(F[nJ:,r],SM,[0,-1])]
for r in range(3):U[:,r]=smooth(U[:,r],SM,[0,-1])
c=Cage('a pillar trim left');I=c.grid(F);J=np.array(c.pts(U)).reshape(U.shape[:2]);c.faces(np.c_[I[nJ:,4],J])
c.crease(I[nJ+1:,4],2)  # the fold fades out into the flat foot; a crease in that last cell folds the 2 mm solid
c.orient(lambda p:(-1,.3,-1))
c.corner([I[0,0],I[0,2],I[0,4],J[0,2],J[-1,2],I[-1,0],I[-1,2],I[-1,4]])
X0=np.array(c.P)
L_=limit(c,2)[0][:len(X0)];c.P=(X0+.8*(X0-L_)).tolist();c.P[I[nJ,4]]=[684.5,-245.5,576.5]
if __name__=='__main__':
    save(c,G,mirror_copy=True,target=a,solid=2.0,material='leather',notes='Game facets on the pillar smoothed; the fold line under the windscreen edge fades out into the foot, as in the game mesh.',views=((-1,-.3,.1),(-.7,.7,-.4),(0,-1,.3)))
    sheet(c,a,'a1.png',views=((-1,-.3,.1),(-.7,.7,-.4)),crop=((690,-240,590),90));sheet(c,a,'a2.png',views=((-1,-.3,.1),(-.7,.7,-.4)),crop=((560,110,880),160))
