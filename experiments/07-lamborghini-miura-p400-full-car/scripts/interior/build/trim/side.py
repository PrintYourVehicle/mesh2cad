from k import *
G='trim'
L='pillarTrim_a.blkleather_mgl'
# ---- sill carpet: linear loft M1 -> M2, bottom edge follows the floor's 2 deg kink
ts=lambda y:(y+611.1)/(441.9+611.1)
c=Cage('sill carpet left');rows=[M1]
for y in(-133,KY,-13):
    r=lerp(M1,M2,ts(y));b0,b1,b2=[A_(*p) for p in SIDE];r[0]=lerp([b0],[b1],(y-b0[1])/(b1[1]-b0[1]))[0] if y<=KY else lerp([A_(*b1)],[M2[0]],(y-KY)/(441.9-KY))[0]
    # keep the wall straight in section: second row follows a bit
    rows.append(r)
rows.append(M2)
c.grid(rows);c.orient(lambda p:(-1,0,1));outline_corners(c,skip=[M1[2],M2[2]])
save(c,G,mirror_copy=True,target=load('pillarTrim_a.carpet_001',pieces=[1]),solid=3.0,material='carpet',views=((-1,-.3,.6),(-.7,.8,.5),'top'))
# ---- kick panel: M1 at the bottom, up to z 368.3, outer tab to 396.4
T=[A_(629.,-617.3,368.3),A_(626.8,-548.1,368.3),A_(627.9,-519.9,368.3),A_(653.9,-515.,368.3),A_(692.8,-510.2,368.3),A_(732.8,-505.2,368.3)]
c=Cage('kick panel left');I=c.grid([M1,lerp(M1,T,.5),T]);J=c.pts([T[4]+A_(0,0,28.1),T[5]+A_(0,0,28.1)]);c.faces([[I[2,4],I[2,5]],J]);c.orient(lambda p:(-1,.3,0));outline_corners(c,skip=[M1[2],T[2]])
save(c,G,mirror_copy=True,target=load(L,pieces=[5]),solid=3.0,material='leather',views=((-1,-.3,.4),(-.7,.8,.5),'top'))
# ---- b pillar: three flat faces (wall / front / lid) with rounded folds; the three folds meet in one rounded corner
c=Cage('b pillar trim left')
K=A_(597.8,603.5,567.7);Fo=A_(678.7,603.5,567.7);Lw=A_(598.3,638.8,578.2);W0=M2[0]
e1=[M2[2],lerp([M2[2]],[K],.5)[0],toward(K,M2[2],14),K]                      # wall/front fold
e2=[K,toward(K,Lw,19),Lw];e3=[K,toward(K,Fo,20),A_(664,603.5,567.7),Fo]        # wall/lid, front/lid folds
rear=[W0,lerp([W0],[Lw],.5)[0],toward(Lw,W0,12),Lw]
c.grid(coons([M2[0],M2[1],M2[2]],[Lw,e2[1],K],rear,e1))
out=[M2[5],lerp([M2[5]],[Fo],.5)[0],toward(Fo,M2[5],14),Fo]
c.grid(coons(M2[2:],e3,e1,out))
Lb=[Lw,toward(Lw,(660,639,578.7),14),A_(662,638.6,578.7),A_(674.6,630.5,578.3)]
c.grid(coons(e3,Lb,e2,[Fo,toward(Fo,Lb[3],15),Lb[3]]))
c.weld();c.orient(lambda p:np.array([500,300,700])-p);outline_corners(c,skip=[M2[2],Lw,Fo])
save(c,G,mirror_copy=True,target=load(L,pieces=[2]),solid=3.0,material='leather',views=((-1,-.5,.4),(-.7,-.2,1),'top'))
# ---- rear shelf trim: one section, extruded across; ends slanted
S=[(646.,602.4,668.2),(638.6,606.,672.4),(638.2,614,671.7),(638.6,630,668.3),(647,656.5,660.4),(653,673.5,654.7),(666.3,705.5,644.2),(670.5,713.,641.4),(682,711.2,641.4),(697.5,711.2,629),(695.5,695,620),(694.8,672.2,611.6)]
c=Cage('rear shelf trim');c.grid([[(x*w,y,z) for x in(-1,-.33,.33,1)] for y,z,w in S]);c.orient(lambda p:(0,-1,.3))
for i in(0,len(S)-1):
    for x in(-1,1):c.corner(near(c,(x*S[i][2],S[i][0],S[i][1])))
save(c,G,target=load(L,pieces=[0]),solid=2.0,material='leather',views=((-.5,-.8,.5),(1,-.05,0),'top'))

if 1:
    import json
    from itk import ROOT
    C=[Cage.of(json.load(open(f'{ROOT}/parts/trim/{k}/{k}.json'))) for k in('sill_carpet_left','kick_panel_left','b_pillar_trim_left','floor_carpet','rear_shelf_trim')]
    tg=load('pillarTrim_a.blkleather_mgl','pillarTrim_a.carpet_001','floor_a.carpet_001')
    sheet(C,tg,'j1.png',views=((-1,-.6,.7),(-.4,-.6,1)),crop=((630,-530,170),260))
    sheet(C,tg,'j2.png',views=((-1,-.8,.5),(-.3,-.8,1)),crop=((620,600,570),200))
    sheet(C,tg,'j3.png',views=((-1,-.4,.4),(-.6,-1,.6)),crop=((600,390,150),200))
