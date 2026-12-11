import numpy as np, trimesh, json, sys
sys.path.insert(0,'work')
from objload import load
V,F=load('POR_911GT3_hood.obj')
SHIFT=np.array([-704.748779,-173.245056,0.0])-V.min(0)
V=V+SHIFT
m=trimesh.Trimesh(V,np.array(F),process=True)  # welds
print('SHIFT obj->sc',SHIFT)
print('verts',len(m.vertices),'faces',len(m.faces),'watertight',m.is_watertight,'euler',m.euler_number)
print('bbox',m.bounds.tolist(),'area',m.area)
el=m.edges_unique_length; print('edge len min/med/mean/max',el.min(),np.median(el),el.mean(),el.max())
# boundaries
from collections import Counter
e=np.sort(m.edges,axis=1); c=Counter(map(tuple,e))
b=[k for k,v in c.items() if v==1]; nm=[k for k,v in c.items() if v>2]
print('boundary edges',len(b),'nonmanifold',len(nm))
import networkx as nx
G=nx.Graph(); G.add_edges_from(b)
loops=[list(cc) for cc in nx.connected_components(G)]
for L in sorted(loops,key=len,reverse=True):
    P=m.vertices[L]; print(' loop n=%d bbox min %s max %s'%(len(L),P.min(0).round(1),P.max(0).round(1)))
# components
print('components',len(m.split(only_watertight=False)))
# dihedral
ang=np.degrees(m.face_adjacency_angles)
for t in [10,20,30,45,60]: print('dihedral >%d: %d'%(t,(ang>t).sum()))
# normals orientation
print('mean normal',m.face_normals.mean(0))
m.export('work/hood_sc.ply')
np.save('work/shift.npy',SHIFT)
