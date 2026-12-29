from itk import *
np.set_printoptions(suppress=True,linewidth=220)
L='CenterConsoleStructure_a.blkleather_mgl'
P=[load(L,pieces=[i]) for i in range(6)];col=[(.75,.75,.75),(.9,.5,.4),(.4,.8,.5),(.4,.5,.9),(.9,.8,.3),(.8,.4,.8)]
M=[(q.vertices,q.faces,col[i]) for i,q in enumerate(P)]
def R(M,d,c,w):return ras.render(M,d,(760,600),crop=(c,w),two_sided_tint=True)
rows=[[R(M,(-.7,-.5,.5),(-120,400,290),200),R(M,(.8,-.5,.5),(120,400,290),200),R(M,(.8,.6,.3),(130,600,560),200)],
[R(M,(-.8,.4,.4),(-120,60,280),260),R(M,(.8,-.3,.5),(-115,60,280),260),R(M,(-.8,-.4,.3),(-125,-330,300),200)],
[R(M,(.8,.4,.4),(125,-300,300),200),R(M,(.5,.7,-.3),(0,-250,560),330),R(M,(-.6,.5,.6),(120,30,280),200)]]
ras.tile(rows).save('look2.png')
l=loops(P[1])[0];print('arch loop');print(l.round(0).astype(int).tolist())
S=[ 'CenterConsoleBezels_a.chrome','CenterConsoleBezels_a.metalpainted_001','CenterConsoleBezels_a.plastic_smooth_colored','CenterConsoleStructure_a.blkplastic_lgl','CenterConsoleStructure_a.blkplastic_rough','CenterConsoleStructure_a.chrome','CenterConsoleStructure_a.exhausthole','CenterConsoleStructure_a.metalpainted_001','CenterConsoleStructure_label_a.blkplastic_ridges_001','CenterConsoleStructure_label_a.screw_002','handBrake_a.blkleather_mgl','handBrake_a.metalpainted_001','shifterAssy_a.chrome','shifterAssy_a.rubbertrim','shifterAssy_a.wood_001']
import colorsys
Q=[(lambda m:(m.vertices,m.faces,colorsys.hsv_to_rgb(i*.381%1,.45,.9)))(load(n)) for i,n in enumerate(S)]
r=[[R(Q+M,(-.3,-.8,.6),(-85,-150,265),260),R(Q+M,(0,0,1),(0,-150,265),290),R(Q+M,(.5,.6,.6),(0,-160,320),230)],
[R(Q,(-.5,-.7,.5),(-57,450,335),190),R(Q,(1,0,.1),(57,450,335),190),R(Q+M,(.8,-.5,.3),(137,-490,250),160)],
[R(Q+M,(-.6,.5,.6),(110,250,290),380),R(Q,(1,0,0),(110,250,290),380),R(Q,(0,0,1),(110,250,290),380)],
[R(Q,(-.6,-.5,.7),(85,-65,265),90),R(Q,(-.6,-.5,.7),(88,-240,270),90),R(Q,(-.6,-.5,.7),(-82,-240,270),90)],
[R(Q,(-.6,-.5,.7),(-82,-66,270),90),R(Q,(-.6,-.5,.7),(-50,-22,262),50),R(Q,(-.9,-.3,.2),(10,-150,330),150)]]
ras.tile(r).save('look3.png')
