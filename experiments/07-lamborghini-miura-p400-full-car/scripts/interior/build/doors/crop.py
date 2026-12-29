from itk import *
A=load('doorCardLF_a.blkleather_bump_mgl')
L=[(A.vertices[list(e)],(0,0,0),1) for e in A.edges_unique]
ims=[]
for (y,z,w) in [(-95,455,110),(-85,325,110),(420,440,130),(365,320,130)]:
    ims.append([ras.render([(A.vertices,A.faces,(.72,.72,.75))],(-1,0,0),(900,600),crop=((690,y,z),w)),ras.render([(A.vertices,A.faces,(.72,.72,.75))],(-1,0,0),(900,600),crop=((690,y,z),w),lines=L)])
ras.tile(ims).save('crops.png')
