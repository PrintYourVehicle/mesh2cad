from geo import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
B=trimesh.util.concatenate([load('dashPad_a.blkleather_mgl',pieces=[2]),load('dashPad_a.blkleather_mgl',pieces=[3])]);print(B.bounds)
v=np.unique(np.c_[abs(B.vertices[:,0]),B.vertices[:,1:]].round(1),axis=0)
print(v[np.lexsort((v[:,1],v[:,0]))].tolist())
def T(x,y,d=4):return np.stack([((x-150)/60)**i*((y+540)/60)**j for i in range(d+1) for j in range(d+1-i)],1)
for d in (3,4,5):
    M=T(v[:,0],v[:,1],d);c=np.linalg.lstsq(np.vstack([M,.02*np.eye(M.shape[1])]),np.r_[v[:,2]-590,np.zeros(M.shape[1])],rcond=None)[0];e=M@c+590-v[:,2];print(d,np.sqrt((e**2).mean()),abs(e).max())
G=load('gaugePod_a.blkleather_mgl')
ploc(0,'l7.png',[(G,'k.-'),(DRV,'r.-')],[((377,0,0),(1,0,0)),((264,0,0),(1,0,0)),((491,0,0),(1,0,0)),((0,0,553),(0,0,1))],(1,2))
ploc(0,'l8.png',[(G,'k.-'),(DRV,'r.-')],[((0,y,0),(0,1,0)) for y in(-310,-340,-400,-440,-480,-520)],(0,2))
