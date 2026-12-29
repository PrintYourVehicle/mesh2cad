from itk import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
w=load('steeringWheel_a.wood_001');ax=np.array([0,.926,.377]);ax=unit(ax)
c,_,Vt=np.linalg.svd(w.vertices-w.vertices.mean(0),full_matrices=False);ax=Vt[2]*np.sign(Vt[2][1]);print(repr(ax.tolist()))
C=w.bounds.mean(0);x=unit(np.cross((0,0,1),ax));y=np.cross(ax,x)
f,A=plt.subplots(1,3,figsize=(21,7));T=np.arange(0,360,.5);hm=[];ri=[];ro=[]
for a in T:
    d=np.cos(np.radians(a))*x+np.sin(np.radians(a))*y;n=np.cross(ax,d)
    p=np.vstack([p for p in section(w,C,n) if ((p-C)@d).mean()>0]);rr=(p-C)@d;hh=(p-C)@ax;hm.append(hh.min());ri.append(rr.min());ro.append(rr.max())
    if a in(0,45,40,42.5,47.5,50,52,55):A[0].plot(rr,hh,label=str(a))
A[0].legend();A[0].set_aspect('equal')
A[1].plot(T,hm);A[1].plot(T,np.array(ri)-175);A[1].plot(T,np.array(ro)-198);A[1].set_xlim(0,90);A[2].plot(T,hm);plt.savefig('l3.png',dpi=70)
F=np.abs(np.fft.rfft(np.array(hm)-np.mean(hm)));print('peaks',np.argsort(-F)[:6],F.max()/360)
# fit circle center to outermost vertices
V=w.vertices-C;r=np.hypot(V@x,V@y);o=V[r>184.7];P=np.c_[o@x,o@y];q=np.linalg.lstsq(np.c_[2*P,np.ones(len(P))],(P**2).sum(1),rcond=None)[0];print('centre off',q[:2],np.sqrt(q[2]+q[:2]@q[:2]))
