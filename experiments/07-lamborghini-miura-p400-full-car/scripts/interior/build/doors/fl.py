from common import *
pts=[]
for z in np.arange(335,463,4.):
    s=trimesh.intersections.mesh_plane(A,(0,0,1),(0,0,z)).reshape(-1,3);s=s[(s[:,1]<405)&(s[:,1]>-70)]
    s=np.array([p for p in s if EP.buffer(-9).contains(Point(*p[1:]))]);d=s[:,0]-B(s[:,1:]);k=d>1.2
    for p,q in zip(s[k],d[k]):pts.append((*p[1:],q))
P=np.array(pts);t=P[:,0]-.51*(P[:,1]-397);o=np.argsort(t);P=P[o];t=t[o];g=np.split(np.arange(len(t)),np.where(np.diff(t)>14)[0]+1)
R=[]
for k in g:
    Q=P[k];m=np.median(Q[:,2]);a,b=np.polyfit(Q[:,1]-397,Q[:,0],1,w=Q[:,2]);print(len(k),'slope %.3f y397 %.1f depth max %.2f'%(a,b,Q[:,2].max()));R.append((a,b))
