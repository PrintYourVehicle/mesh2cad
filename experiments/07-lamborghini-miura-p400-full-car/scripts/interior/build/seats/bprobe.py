from src import *
Fs=sorted(F.split(only_watertight=False),key=lambda q:q.bounds[0,0])
for q in Fs:
    for y in(-178.6,296.1):
        v=q.vertices[abs(q.vertices[:,1]-y)<1];print(y,v.round(1).tolist())
Bt=load('seatBeltL_a.seat_belt_001',box=B);St=load('seatBeltL_a.steel',box=B)
for nm,q in zip('AB',Bt.split(only_watertight=False)):
    n=q.face_normals;e=q.face_adjacency;ang=np.degrees(q.face_adjacency_angles);sm=ang<50
    import networkx as nx;g=nx.Graph();g.add_nodes_from(range(len(n)));g.add_edges_from(e[sm].tolist())
    for cc_ in sorted(nx.connected_components(g),key=len,reverse=True)[:8]:
        s=q.submesh([sorted(cc_)],append=True,repair=False);print(nm,len(cc_),'area',round(s.area),s.bounds.round(0).tolist())
        if s.area>3000 or nm=='B' and s.area>800:
            for l in loops(s):print('   loop',len(l),l.round(1).tolist())
for q in St.split(only_watertight=False):
    print('steel',q.vertices.round(1).tolist())
