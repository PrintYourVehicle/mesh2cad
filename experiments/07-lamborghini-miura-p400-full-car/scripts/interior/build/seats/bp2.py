from src import *
St=load('seatBeltL_a.steel',box=B);import networkx as nx
Bt=load('seatBeltL_a.seat_belt_001',box=B)
for q in St.split(only_watertight=False):
    n=q.face_normals;e=q.face_adjacency;sm=np.degrees(q.face_adjacency_angles)<25;g=nx.Graph();g.add_nodes_from(range(len(n)));g.add_edges_from(e[sm].tolist())
    for cc_ in sorted(nx.connected_components(g),key=lambda c:-q.area_faces[list(c)].sum())[:2]:
        s=q.submesh([sorted(cc_)],append=True,repair=False);print('face',round(s.area),s.face_normals.mean(0).round(2))
        for l in loops(s):print('  loop',len(l),l.round(1).tolist())
W=[(q,(.1,.1,.4),1) for q in St.vertices[St.edges_unique]];M=[(St.vertices,St.faces,(.8,.4,.4))];M2=M+[(Bt.vertices,Bt.faces,(.5,.6,.9))]
ras.tile([[ras.render(M,(0,0,1),(800,600),crop=((422,166,132),80),lines=W),ras.render(M,(-.2,-.2,1),(800,600),crop=((250,140,138),90),lines=W),ras.render(M2,(.3,.2,-1),(800,600),crop=((422,166,132),90),lines=W)],
 [ras.render(M2,(-.2,-.2,1),(800,600),crop=((210,150,150),150),lines=W),ras.render(M2,(-.5,-1,.4),(800,600),crop=((210,150,160),150),lines=W),ras.render(M2,(.8,-.6,.3),(800,600),crop=((400,180,140),130),lines=W)]]).save('bs.png')
