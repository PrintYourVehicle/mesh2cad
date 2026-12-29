from itk import *
def view(ms,out,views=('front34','rear34','top','front'),size=(640,480),crop=None,wire=True,cols=None):
    C=[(.75,.7,.6),(.5,.7,.85),(.8,.5,.5),(.5,.8,.5),(.8,.8,.4),(.7,.5,.8)]
    M=[(m.vertices,m.faces,C[i%6]) for i,m in enumerate(ms)]
    L=[]
    if wire:
        for m in ms:
            for e in m.edges_unique:L.append((m.vertices[e],(.1,.1,.4),.6))
    r=[ras.render(M,VIEWS[v] if isinstance(v,str) else v,size,mode='shade',lines=L,crop=crop,two_sided_tint=True) for v in views]
    n=2;ras.tile([r[i:i+n] for i in range(0,len(r),n)]).save(out)
def dump(m):
    m=m.copy()
    print('V');
    for i,v in enumerate(m.vertices):print(i,v.round(1).tolist())
    # coplanar face groups
    print('F',m.faces.tolist())
def sec(m,o,n):
    """own plane section: ordered polylines"""
    import networkx as nx
    S=trimesh.intersections.mesh_plane(m,np.asarray(n,float),np.asarray(o,float));S=S[np.linalg.norm(S[:,0]-S[:,1],axis=1)>1e-3]
    if not len(S):return []
    P=S.reshape(-1,3);t=cKDTree(P);rep=np.arange(len(P))
    for a,b in sorted(t.query_pairs(.02)):rep[b]=min(rep[a],rep[b])
    for _ in range(4):rep=rep[rep]
    g=nx.Graph([(rep[2*i],rep[2*i+1]) for i in range(len(S)) if rep[2*i]!=rep[2*i+1]]);out=[]
    for c in nx.connected_components(g):
        q=g.subgraph(c);e=[v for v in q if q.degree(v)==1];st=min(e,key=lambda v:tuple(P[v])) if e else next(iter(q))
        o_=list(nx.dfs_preorder_nodes(q,st));out.append(P[o_+([] if e else [o_[0]])])
    return out
