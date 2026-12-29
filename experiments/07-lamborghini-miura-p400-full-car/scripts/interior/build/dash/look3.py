from dk import *
P=load('dashPad_a.blkleather_mgl');S=load('dashStructure_a.blkleather_mgl')
ploc(0,'l2.png',[(P,'k.-'),(S,'r.-')],[((s*x,0,0),(1,0,0)) for x in (106,150,220,350,500,620,690) for s in (1,-1)],(1,2))
import trimesh
m=section(P,(300,0,0),(1,0,0));print(len(m),trimesh.__version__)
