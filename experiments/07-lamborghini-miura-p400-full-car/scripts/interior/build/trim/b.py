from v import *
f=lambda i:load('pillarTrim_a.fabric_001',pieces=[i])
view([f(0)],'i_head.png',views=('front34',(0,-.6,-1),'bottom','front'))
view([f(1)]+[load('pillarTrim_a.metalpainted_001',pieces=[i]) for i in(3,4,7,9)],'i_visor.png',views=('bottom','top',(-.3,-1,-.5),'front'))
m=[load('pillarTrim_a.metalpainted_001',pieces=[i]) for i in(0,1,6)]
view(m+[load('overheadConsole_a.chrome',pieces=[2]),load('pillarTrim_a.rubbertrim',pieces=[2])],'i_bhw.png',views=((-1,-.4,.3),(1,.4,.3),'front','right'))
s=load('pillarTrim_a.rubbertrim',pieces=[0]);view([s,load('pillarTrim_a.rubbertrim',pieces=[1])],'i_seal.png')
O='overheadConsole_a.'
o=[load(O+'blkleather_mgl'),load(O+'chrome',pieces=range(3,9)),load(O+'metalpainted_001_GREY'),load(O+'metalpainted_001_LIGHT')]
view(o,'i_oc.png',views=('bottom',(-.4,1,-.6),(-.6,-1,-.5),'left'))
r=[load('rearviewMirror_a.blkplastic_lgl',pieces=[0]),load('rearviewMirror_a.blkplastic_lgl',pieces=[1]),load('rearviewMirror_a.mirrorcenter'),load('rearviewMirrorBase_a.blkplastic_lgl')]
view(r,'i_mir.png',views=((.2,1,0),(-.4,-1,.3),'top','left'))
