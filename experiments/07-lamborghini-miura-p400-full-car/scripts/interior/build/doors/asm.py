from itk import *
import json as J,sys
P=dict(card=('card.json',(.62,.45,.35)),rib=('rib.json',(.72,.55,.42)),trim=('trim.json',(.8,.82,.86)),seal=('seal.json',(.25,.25,.27)))
sys.argv=['x'];import small
M=[];Z=[]
for k,(f,c) in P.items():
    X,T,*_=limit(Cage.of(J.load(open(f))),3);M.append((X,T,c))
for k,c in dict(pocket=(.62,.45,.35),pull=(.2,.2,.22),mounts=(.8,.82,.86),crank=(.7,.72,.76),latch=(.8,.82,.86),lockplate=(.7,.72,.76),housing=(.7,.72,.76),button=(.7,.72,.76),screws=(.5,.52,.55)).items():
    q,_=small.FN[k][0]();X,T,*_=limit(q,3);M.append((X,T,c))
import pickle;pickle.dump(M,open('asm.pkl','wb'))
ras.tile([[ras.render(M,(-1,0,0),(1900,1080)),],[ras.render(M,(-.8,.75,.5),(1900,1080))]]).save('asm.png')
r=[]
for ce,w,d in [((697,-470,215),80,(-1,-.3,.25)),((690,-475,530),80,(-1,-.4,.4)),((700,-150,615),120,(-1,-.4,.6)),((570,695,858),70,(-1,-.2,-.3)),((570,695,858),70,(-1,.6,.3)),((695,370,210),90,(-1,.5,.2)),((650,600,730),160,(-1,-.6,.3)),((650,600,730),160,(-.8,.8,.3)),((685,-90,400),240,(-1,-.5,.4))]:
    r.append(ras.render(M,d,(640,480),crop=(ce,w),two_sided_tint=True))
ras.tile([r[:3],r[3:6],r[6:]]).save('asmc.png')
