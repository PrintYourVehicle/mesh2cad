from fr import *
np.set_printoptions(precision=2,suppress=True,linewidth=170)
for n,k in(('steeringWheel_a.chrome',1),('steeringWheel_a.lam_badge_005',0)):
    m=load(n,pieces=[k]);p=L(m.vertices);q=np.c_[np.hypot(p[:,0],p[:,1]),p[:,2]];u,i=np.unique(q.round(0),axis=0,return_index=True);print(n);print(q[i][np.argsort(q[i][:,1])]);print(p.min(0),p.max(0))
    for s in section(m,W([0,0,0]),x):print(L(s)[:,1:])
s=load('steeringWheel_a.chrome',pieces=[0]);s.update_faces(s.face_normals@ax>.9);s.remove_unreferenced_vertices();T=L(s.vertices)
from scipy.interpolate import RBFInterpolator
r=np.hypot(T[:,0],T[:,1]);k=r<155
for sm in(1,100,1000):
    f=RBFInterpolator(np.vstack([T[:,:2],T[:,:2]*[-1,1]])/100+np.random.default_rng(0).normal(0,1e-5,(2*len(T),2)),np.r_[T[:,2],T[:,2]],kernel='thin_plate_spline',smoothing=sm/1000);e=f(T[:,:2]/100)-T[:,2];print(sm,abs(e).max(),np.sqrt((e**2).mean()))
A=np.stack([r**2,r**4,r**6,r**8,T[:,1],T[:,1]*r**2,T[:,1]**2,T[:,1]**2*r**2,T[:,1]**3,np.ones(len(r))],1)/1.0;A/=abs(A).max(0)
q=np.linalg.lstsq(A,T[:,2],rcond=None)[0];e=A@q-T[:,2];print('poly',abs(e).max(),np.sqrt((e**2).mean()))
