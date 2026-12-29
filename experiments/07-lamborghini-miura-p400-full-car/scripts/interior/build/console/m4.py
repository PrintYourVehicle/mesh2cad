from itk import *
np.set_printoptions(suppress=True,linewidth=200)
L='CenterConsoleStructure_a.blkleather_mgl'
m=load(L,pieces=[1])
def seg(o,n):s=trimesh.intersections.mesh_plane(m,unit(n),np.array(o,float));return np.unique(s.reshape(-1,3).round(1),axis=0)
V=m.vertices
# rear edge silhouette of left side: section at x=123.5 (middle of rim) and outer x=131 region
p=seg((123.5,0,0),(1,0,0));print('x123.5',p[np.lexsort((p[:,1],p[:,2]))][:,1:].tolist())
p=seg((-123.5,0,0),(1,0,0));print('x-123.5',p[np.lexsort((p[:,1],p[:,2]))][:,1:].tolist())
for z in(300,350,450,550,600,610,615,620,625,630,635,640,645):
    p=seg((0,0,z),(0,0,1));p=p[p[:,0]>0];print('z',z,p[np.argsort(p[:,1])][:,:2].tolist())
p=seg((0,0,0),(1,0,0));print('x0',p[np.argsort(p[:,1])][:,1:].tolist())
for y in(-620,-560,-500,-470,-450,-400,-300,-250,-230,-220,-214,-210):
    p=seg((0,y,0),(0,1,0));p=p[(p[:,0]>0)&(p[:,2]>500)];print('y',y,p[np.argsort(p[:,0])][:,[0,2]].tolist())
