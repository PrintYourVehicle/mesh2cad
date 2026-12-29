from src import *
for q in sorted([trimesh.load(f'{SRC}/seatBeltL_a.{k}.obj',process=False,force='mesh') for k in('seat_belt_001','steel')],key=lambda m:0):
    pass
Bt=load('seatBeltL_a.seat_belt_001',box=B);St=load('seatBeltL_a.steel',box=B)
describe(Bt);describe(St);describe(F)
M=[(seat.vertices,seat.faces,(.8,.8,.8)),(P.vertices,P.faces,(.9,.75,.5)),(Bt.vertices,Bt.faces,(.4,.6,.9)),(St.vertices,St.faces,(.9,.3,.3)),(F.vertices,F.faces,(.4,.7,.4)),(head.vertices,head.faces,(.8,.8,.8))]
r=[ras.render(M,v,(800,640)) for v in((.8,-.6,.5),(-.7,-.6,.7),(1,0,0))]
Wl=[(q,(.1,.1,.6),1) for q in Bt.vertices[Bt.edges_unique]]+[(q,(.5,0,0),1) for q in St.vertices[St.edges_unique]]
M2=M[2:4]
r2=[ras.render(M2,v,(800,640),lines=Wl,two_sided_tint=True) for v in((.8,-.6,.5),(1,0,0),(0,-1,0))]
r3=[ras.render(M2,v,(800,640),crop=c,lines=Wl,two_sided_tint=True) for v,c in(((-.6,-.6,.6),((190,170,160),160)),((-.6,.8,.3),((190,170,160),160)),((.3,-.3,1),((422,166,133),90)))]
ras.tile([r,r2,r3]).save('lb.png')
W=[(q,(.1,.1,.6),1) for q in F.vertices[F.edges_unique]]
M3=[(F.vertices,F.faces,(.6,.8,.6))]
ras.tile([[ras.render(M3,v,(700,500),lines=W,two_sided_tint=True) for v in((.8,-.6,.5),(0,-1,.0001),(-1,0,0))]]).save('lf.png')
