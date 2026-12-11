import numpy as np, trimesh, networkx as nx
from collections import Counter
m=trimesh.load('work/hood_sc.ply',process=False); V=m.vertices
ang=np.degrees(m.face_adjacency_angles); ed=m.face_adjacency_edges; cv=m.face_adjacency_convex
def chains(sel):
    G=nx.Graph(); 
    for (a,b) in ed[sel]: G.add_edge(a,b)
    out=[]
    for cc in nx.connected_components(G):
        H=G.subgraph(cc); ends=[n for n in H if H.degree(n)==1]
        out.append((len(cc),ends,sorted(cc,key=lambda i:V[i,2])))
    return out
np.set_printoptions(suppress=True,precision=1,linewidth=200)
for name,conv in [('CONVEX',True),('CONCAVE',False)]:
    sel=(ang>15)&(cv==conv)&(V[ed[:,0],0]>-1)&(V[ed[:,0],2]>1000)
    print('==',name)
    for n,ends,cc in chains(sel):
        if n<3: continue
        H=None
        print('n=%d ends=%s'%(n,[tuple(V[e][[0,2]].round(0)) for e in ends]))
