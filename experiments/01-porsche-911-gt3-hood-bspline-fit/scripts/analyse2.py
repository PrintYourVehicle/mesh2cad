import numpy as np, trimesh, sys
sys.path.insert(0,'work'); from render import render
m=trimesh.load('work/hood_sc.ply',process=False)
# symmetry
from scipy.spatial import cKDTree
mir=m.vertices*[-1,1,1]; d,_=cKDTree(m.vertices).query(mir)
print('mirror sym vertex dev max %.3f mean %.3f'%(d.max(),d.mean()))
# sharp edges
ang=np.degrees(m.face_adjacency_angles); ed=m.face_adjacency_edges
segs={}
for lo,hi,col in [(20,45,'orange'),(45,200,'red')]:
    sel=(ang>lo)&(ang<=hi); segs[col]=m.vertices[ed[sel]]
b=[]
from collections import Counter
e=np.sort(m.edges,axis=1); c=Counter(map(tuple,e)); bnd=np.array([k for k,v in c.items() if v==1])
render(m,'log_img/01_mesh_views.png',[(90,-90,'top (looking -Y)'),(20,-60,'iso'),(0,0,'side (looking -X)')],'Reference mesh (SolidCraft coords)')
render(m,'log_img/02_sharp_edges.png',[(90,-90,'top'),(20,-60,'iso')],'Feature edges: orange 20-45 deg, red >45 deg, blue boundary',
       edges=[(segs['orange'],'orange'),(segs['red'],'red'),(m.vertices[bnd],'blue')])
