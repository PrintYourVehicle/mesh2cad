from itk import *
from itk import _cp
B=((0,-999,-999),(999,999,999));CX=375.88
seat=load('seatL_a.blkleather_mgl',pieces=[1]);P=load('seatL_a.blkleather_perforated',box=B);head=load('seatL_a.blkleather_mgl',pieces=[3]);F=load('seatL_a.frame',box=B);S=load('seatL_a.screw_002',box=B)
def section(m,o,n):
    s=trimesh.intersections.mesh_plane(m,np.asarray(n,float),np.asarray(o,float));return list(s)
def chain(segs,tol=.02):
    """ordered longest polyline of plane-section segments"""
    S=np.array(segs);A=S.reshape(-1,3);t=cKDTree(A);pr=np.array(sorted(t.query_pairs(tol)));from scipy.sparse.csgraph import connected_components as CCO
    _,L0=CCO(sp.csr_matrix((np.ones(len(pr)),pr.T),shape=(len(A),)*2),directed=False);first={};lab=np.array([first.setdefault(l,i) for i,l in enumerate(L0)])
    import networkx as nx;g=nx.Graph();[g.add_edge(int(lab[2*i]),int(lab[2*i+1])) for i in range(len(S)) if lab[2*i]!=lab[2*i+1]]
    c=g.subgraph(max(nx.connected_components(g),key=len));e=[v for v in c if c.degree(v)==1]
    p=nx.shortest_path(c,e[0],e[1]) if len(e)>=2 else [a for a,b in nx.find_cycle(c)];return A[p]
