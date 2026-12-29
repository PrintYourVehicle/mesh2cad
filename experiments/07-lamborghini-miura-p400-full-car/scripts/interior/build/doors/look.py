from itk import *
import glob
for p in ['blkleather_bump_mgl','chrome','metalpainted_001','rubbertrim','screw_002']:
    a=load('doorCardLF_a.'+p);b=load('doorCardRF_a.'+p);print('==',p);describe(a)
    b.vertices[:,0]*=-1
    d=cKDTree(b.vertices).query(a.vertices)[0];d2=cKDTree(a.vertices).query(b.vertices)[0];print('  mirror diff',d.max(),(d>.1).sum(),d2.max(),(d2>.1).sum())
    if d.max()>.1 or d2.max()>.1: print(a.vertices[d>.1].round(1).tolist()[:6],b.vertices[d2>.1].round(1).tolist()[:6]); describe(b)
A=load('doorCardLF_a.blkleather_bump_mgl')
im=ras.render([(A.vertices,A.faces,(.72,.72,.75))],(-1,0,0),(1800,1050),crop=(np.array([650,110,530.]),1220));ims=im
from PIL import Image
(Image.fromarray(im) if isinstance(im,np.ndarray) else im).save('src_leather.png')
im=ras.render([(A.vertices,A.faces,(.72,.72,.75))],(-1,0,0),(1800,1050),crop=(np.array([650,110,530.]),1220),lines=[(A.vertices[list(e)],(0,0,0),1) for e in A.edges_unique])
(Image.fromarray(im) if isinstance(im,np.ndarray) else im).save('src_wire.png')
