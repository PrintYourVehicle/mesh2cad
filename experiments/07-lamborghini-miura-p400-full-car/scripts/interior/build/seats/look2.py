from itk import *
from itk import _cp
B=((0,-999,-999),(999,999,999))
pal=[(.72,.72,.75),(.95,.7,.4),(.5,.75,.5),(.6,.6,.9),(.9,.5,.6)]
L=load('seatL_a.blkleather_mgl',box=B);P=load('seatL_a.blkleather_perforated',box=B);F=load('seatL_a.frame',box=B);S=load('seatL_a.screw_002',box=B)
R=load('seatL_a.blkleather_mgl',box=((-999,-999,-999),(0,999,999)))
v=R.vertices*[-1,1,1];print('mirror err',_cp(L,v)[1].max())
seat=load('seatL_a.blkleather_mgl',pieces=[1]);head=load('seatL_a.blkleather_mgl',pieces=[3]);print(seat.bounds,head.bounds)
E=lambda m,c:[(q,c,1) for q in m.vertices[m.edges_unique]]
M=[(seat.vertices,seat.faces,pal[0]),(P.vertices,P.faces,pal[1]),(F.vertices,F.faces,pal[2])]
W=E(seat,(.2,.3,.8))+E(P,(.5,.2,0))
vs=['front34',(.7,-.9,.6),'front','left','top','bottom','rear34','right']
r=[ras.render(M,VIEWS.get(v) if isinstance(v,str) else v,(900,800),lines=W,two_sided_tint=True) for v in vs]
ras.tile([r[:4]]).save('l1.png');ras.tile([r[4:]]).save('l2.png')
M=[(head.vertices,head.faces,pal[0]),(S.vertices,S.faces,pal[4])];W=E(head,(.2,.3,.8))
r=[ras.render(M,VIEWS.get(v) if isinstance(v,str) else v,(700,600),lines=W,two_sided_tint=True) for v in vs]
ras.tile([r[:4],r[4:]]).save('l3.png')
for n,m in(('seat',seat),('ins',P),('head',head)):
    for l in loops(m):print(n,'loop',len(l),l.min(0).round(1),l.max(0).round(1))
