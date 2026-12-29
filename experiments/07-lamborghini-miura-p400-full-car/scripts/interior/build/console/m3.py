from itk import *
np.set_printoptions(suppress=True,linewidth=200)
L='CenterConsoleStructure_a.blkleather_mgl'
m=load(L,pieces=[0])
def sec(o,n,w,lab,f=None):
    s=trimesh.intersections.mesh_plane(m,unit(n),np.array(o,float));p=np.unique(s.reshape(-1,3).round(2),axis=0);q=np.c_[p[:,0],(p-np.array(o))@unit(w)];q=q[q[:,0]>85];print(lab,q[np.argsort(-q[:,1]+q[:,0]*0)].round(1).tolist())
for y in(-600,-450,-350,-250,-50,100,300,395):sec((0,y,0),(0,1,.0),(0,0,1),f'y{y}')
pr=[((0,401,263),(0,.56,.83)),((0,420,291.2),(0,.56,.83)),((0,450,335.6),(0,.56,.83)),((0,480,380),(0,.56,.83)),((0,535,475),(0,.49,.87)),((0,570,538),(0,.49,.87)),((0,593,577),(0,.7,.7)),((0,612,594),(0,.87,.49)),((0,630,601.5),(0,.93,.37))]
for o,d in pr:d=unit(d);sec(o,d,(0,-d[2],d[1]),f'{o}')
V=m.vertices;print('fold',V[(abs(V[:,1]-405)<9)&(V[:,0]>85)].round(1).tolist())
print('tray',V[(V[:,2]<225)&(V[:,2]>200)&(abs(V[:,0])<120)].round(1).tolist())
print('rim',V[(V[:,2]>255)&(V[:,2]<262.4)&(V[:,0]<-60)&(V[:,0]>-115)&(V[:,1]>0)].round(1).tolist())
