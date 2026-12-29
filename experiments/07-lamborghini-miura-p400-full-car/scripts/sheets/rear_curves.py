import sys;sys.path.insert(0,'..')
import os,numpy as np,trimesh,networkx as nx
os.chdir('.')
def mesh(n):
    m=trimesh.load(f'targets/{n}.obj',process=False,force='mesh');m.merge_vertices();return m
RC=mesh('rear_clam');TP=mesh('tail_panel')
def graph(m,sign=0):
    V=np.array(m.vertices);G=nx.Graph();a=np.degrees(m.face_adjacency_angles);L=lambda e:float(np.linalg.norm(V[e[0]]-V[e[1]]))
    e,c=np.unique(m.edges_sorted,axis=0,return_counts=True)
    for q,k in zip(e,c): G.add_edge(*map(int,q),weight=L(q)*(1 if k==1 else 8))
    for q,g,cv in zip(m.face_adjacency_edges,a,m.face_adjacency_convex):
        if sign and (cv!=(sign>0)): g=0
        G.add_edge(int(q[0]),int(q[1]),weight=L(q)*(1+7*(1-min(g/15,1))))
    return G
GG={}
def path(m,guides,sign=0,tag='rc'):
    k=(tag,sign)
    if k not in GG: GG[k]=graph(m,sign)
    V=np.array(m.vertices);ids=[int(np.argmin(np.linalg.norm(V-g,axis=1))) for g in guides];o=[ids[0]]
    for a,b in zip(ids[:-1],ids[1:]): o+=nx.dijkstra_path(GG[k],a,b)[1:]
    return V[o]
if __name__=='__main__':
    C=dict(crest=path(RC,[(607,835,886),(602,1100,826),(585,1661,672),(577,1800,632),(556,2160,554)],1),
     inner=path(RC,[(579,903,863),(573,1177,793),(555,1598,675)],1),
     bar1f=path(RC,[(0,885,907),(419,883,891),(550,881,876)],1),bar2f=path(RC,[(0,1624,690),(355,1624,681),(547,1624,669)],1),
     tailtop=path(RC,[(521,2167,552),(556,2163,554),(722,2156,539),(766,2113,401),(754,2092,341)],1),
     low=path(RC,[(754,2092,341),(701,2034,218),(588,2005,168)],1),
     valley=path(RC,[(515,2142,505),(742,2122,464),(754,2092,343)],-1),fold=path(RC,[(0,2104,342),(385,2098,342),(754,2092,341)],1),
     tp_top=path(TP,[(0,2186,565),(540,2170,556)],1,'tp') if 0 else None)
    for k,v in C.items():
        if v is None: continue
        print(k,len(v));print(v[::max(1,len(v)//14)].round(0).astype(int).tolist(),v[-1].round().tolist())
