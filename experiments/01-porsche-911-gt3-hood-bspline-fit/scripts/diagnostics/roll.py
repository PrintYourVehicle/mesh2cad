import numpy as np, trimesh, pickle, sys; sys.path.insert(0,'work')
import networkx as nx
from collections import Counter
m=trimesh.load('work/hood_sc.ply',process=False); V=m.vertices
e=np.sort(m.edges,axis=1); c=Counter(map(tuple,e)); bnd=[k for k,v in c.items() if v==1]
G=nx.Graph(); G.add_edges_from(bnd); loops=sorted([list(nx.cycle_basis(G.subgraph(cc))[0]) for cc in nx.connected_components(G)],key=len,reverse=True)
outer=loops[0]; P=V[outer]; print('outer loop',len(outer))
bset=set(np.array(bnd).ravel())
# neighbours of boundary vertices that are not boundary
nb=m.vertex_neighbors
rows=[]
for i in outer:
    if V[i,0]<0: continue
    ns=[j for j in nb[i] if j not in bset]
    if not ns: continue
    d=V[ns]-V[i]; h=np.hypot(d[:,0],d[:,2]); k=np.argmin(h)
    rows.append((V[i,0],V[i,2],h[k],d[k,1],len(ns)))
rows=np.array(rows); np.set_printoptions(suppress=True,precision=1,linewidth=150)
o=np.argsort(rows[:,1]); print(rows[o][::2])
