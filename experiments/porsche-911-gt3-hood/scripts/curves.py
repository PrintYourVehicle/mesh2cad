import numpy as np, trimesh, networkx as nx, pickle
from collections import Counter
from scipy.interpolate import splprep, splev
m=trimesh.load('work/hood_sc.ply',process=False); V=m.vertices
ang=np.degrees(m.face_adjacency_angles); ed=m.face_adjacency_edges; cv=m.face_adjacency_convex
def graph(sel):
    G=nx.Graph(); G.add_edges_from(map(tuple,ed[sel])); return G
def nearest(G,p):  # node in G nearest to XZ point p
    n=list(G.nodes); d=np.hypot(V[n,0]-p[0],V[n,2]-p[1]); return n[int(np.argmin(d))]
def path(G,a,b):
    s=nearest(G,a); H=G.subgraph(nx.node_connected_component(G,s)); return nx.shortest_path(H,s,nearest(H,b))
front=(V[ed[:,0],2]>1000)&(V[ed[:,0],0]>-1)
Gc=graph((ang>15)&cv&front); Gv=graph((ang>15)&~cv&front)
C={}
C['T']=V[path(Gc,(121,1127),(460,1043))]
C['Bi']=V[path(Gv,(121,1127),(115,1327))]
C['Bo']=V[path(Gv,(460,1043),(367,1298))]
C['Tb']=V[path(Gc,(0,1387),(0,1321))]
C['Bb']=V[path(Gv,(0,1319),(0,1387))]
# boundary loops
e=np.sort(m.edges,axis=1); cnt=Counter(map(tuple,e)); bnd=[k for k,v in cnt.items() if v==1]
Gb=nx.Graph(); Gb.add_edges_from(bnd)
comps=sorted(nx.connected_components(Gb),key=len,reverse=True)
outer=Gb.subgraph(comps[0]); 
# half outer path from rear centre to front centre through X>=0
H=outer.copy(); H.remove_nodes_from([n for n in H if V[n,0]<-0.5])
C['Cout']=V[path(H,(0,316),(0,1448))]
op=[c for c in comps[1:] if V[list(c),0].mean()>0][0]
cyc=nx.cycle_basis(Gb.subgraph(op))[0]; C['O']=V[cyc+[cyc[0]]]
for k,v in C.items(): print(k,len(v),v[0].round(1),v[-1].round(1))
pickle.dump(C,open('work/raw_curves.pkl','wb'))
