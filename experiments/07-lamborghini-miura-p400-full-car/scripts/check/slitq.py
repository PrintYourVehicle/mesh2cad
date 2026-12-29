"""slits: places where two stretches of a panel's free edge run closer than 3 mm. A slit that opens at the outline does not show up as an extra loop."""
import sys,cut,loops3,numpy as np,trimesh,networkx as nx
from scipy.spatial import cKDTree
def slits(f,w=3.,far=25):
    X,T,K=cut.tess_welded(loops3.read(f));m=trimesh.Trimesh(X,T,process=False);e=np.sort(m.edges,1);u,c=np.unique(e,axis=0,return_counts=True);b=u[c==1];g=nx.Graph(b.tolist())
    for a,d in g.edges: g[a][d]['L']=float(np.linalg.norm(X[a]-X[d]))
    P=[];S=[]
    for a,d in b:
        n=max(1,int(np.linalg.norm(X[a]-X[d])/2));t=(np.arange(n)+.5)/n
        for q in t: P.append(X[a]*(1-q)+X[d]*q);S.append((a,d,np.linalg.norm(X[a]-X[d])/n))
    P=np.array(P);k=cKDTree(P);hit=[]
    for i,nb in enumerate(k.query_ball_point(P,w)):
        if len(nb)<2: continue
        near=nx.single_source_dijkstra_path_length(g,S[i][0],cutoff=far,weight='L');z=[j for j in nb if S[j][0] not in near and S[j][1] not in near]
        if z: hit.append((i,np.linalg.norm(P[z]-P[i],axis=1).min()))
    return P,np.array([s[2] for s in S]),hit
if __name__=='__main__':
    for n in sys.argv[1:]:
        P,L,h=slits(f'out/panels/{n}.brep' if '/' not in n else n)
        i=[a for a,_ in h];print(n,'free',round(L.sum()),'slit edge length',round(L[i].sum(),1))
        if i:
            g=nx.Graph();g.add_nodes_from(range(len(i)));g.add_edges_from(cKDTree(P[i]).query_pairs(15))
            for q in nx.connected_components(g):
              q=list(q)
              if L[[i[j] for j in q]].sum()<10: continue      # single samples on long straight edges
              W=[h[j][1] for j in q];print('   ',round(L[[i[j] for j in q]].sum()/2),'mm long, width max',round(max(W),2),'from',P[i][q].min(0).round().tolist(),'to',P[i][q].max(0).round().tolist())
