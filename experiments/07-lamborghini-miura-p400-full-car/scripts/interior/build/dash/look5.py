from dk import *
P=load('dashPad_a.blkleather_mgl');S=load('dashStructure_a.blkleather_mgl');h=load('dashStructure_a.exhausthole')
ploc(0,'l5.png',[(P,'k.-'),(S,'r.-'),(h,'g.-')],[((0,0,z),(0,0,1)) for z in (576,560,543,510,476,440,400,365,340)],(0,1),cols=1,w=26,h=7)
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(2,1,figsize=(40,28))
for a,sg in zip(ax,(1,-1)):
    k=(S.triangles_center[:,0]*sg>0);m=S.submesh([np.where(k)[0]],append=True)
    a.triplot(m.vertices[:,0]*sg,m.vertices[:,2],m.faces,lw=.5)
    for p in m.vertices:a.text(p[0]*sg,p[2],f'{p[1]:.0f}',fontsize=10)
    a.set_aspect('equal')
f.tight_layout();f.savefig('l6.png',dpi=48)
for sg,m in((1,S),):
    pass
k=load('dashStructure_a.blkleather_mgl',box=((-630,-9e3,420),(-280,9e3,532)));
for i,l in enumerate(loops(k)[:3]):print(i,len(l),l.round(1)[:60].tolist())
