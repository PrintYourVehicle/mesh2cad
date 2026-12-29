from fr import *
import networkx as nx
np.set_printoptions(precision=2,suppress=True,linewidth=170)
for n,k in(('steeringWheel_a.chrome',1),('steeringWheel_a.lam_badge_005',0)):
    m=load(n,pieces=[k]);p=L(m.vertices);q=np.c_[np.hypot(p[:,0],p[:,1]),p[:,2],np.degrees(np.arctan2(p[:,1],p[:,0]))];print(n,len(p),'open loops',[ (len(l),L(l).mean(0),L(l)[:,2].min(),L(l)[:,2].max()) for l in loops(m)])
    for t in(0,45,90,-90):
        d=abs((q[:,2]-t+180)%360-180);k=d<7;print(t);s=q[k];print(s[np.argsort(s[:,1])][:16 if t else 40])
    P=np.c_[p[:,0],p[:,1]];r=q[:,0]>q[:,0].max()-1.2;P=P[r];a=np.linalg.lstsq(np.c_[2*P,np.ones(len(P))],(P**2).sum(1),rcond=None)[0];print('centre',a[:2])
