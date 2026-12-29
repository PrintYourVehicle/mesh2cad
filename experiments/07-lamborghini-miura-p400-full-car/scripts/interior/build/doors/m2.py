from itk import *
A=load('doorCardLF_a.blkleather_bump_mgl',pieces=[0]);V=A.vertices
c=V[np.argmin(np.hypot(V[:,1]+176,V[:,2]-391))];print('centre',c)
r=np.hypot(V[:,1]-c[1],V[:,2]-c[2]);a=np.degrees(np.arctan2(V[:,2]-c[2],V[:,1]-c[1]))%360
for lo in range(0,360,20):
    s=(a>=lo)&(a<lo+20)&(r<175);k=np.argsort(r[s]);print(lo,[(round(float(x),1),round(float(y),1),round(float(z),1)) for x,y,z in zip(r[s][k],V[s][k,0],a[s][k])])
# base plane fit on flats
p=V[(V[:,1]<-330)|((V[:,2]>490)&(V[:,2]<590)&(V[:,1]<400)&(V[:,1]>-100))]
p=p[(p[:,2]>220)&(p[:,2]<520)|(p[:,1]>-100)]
M=np.c_[np.ones(len(p)),p[:,1:]];q=np.linalg.lstsq(M,p[:,0],rcond=None)[0];print('plane',q,abs(M@q-p[:,0]).max())
np.set_printoptions(suppress=True,linewidth=200)
print('all verts not near ribs'); 
E_=collections.Counter(map(tuple,A.edges_sorted));bd={v for e,n in E_.items() if n==1 for v in e}
for l in loops(A):print('loop',len(l),l.round(1).tolist())
