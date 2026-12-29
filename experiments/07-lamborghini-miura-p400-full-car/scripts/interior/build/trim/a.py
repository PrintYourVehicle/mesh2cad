from v import *
f=load('floor_a.carpet_001');view([load('floor_a.carpet_001',pieces=[i]) for i in(0,1,2)]+[load('floor_a.metalpainted_001')],'i_floor.png',views=('front34','rear34','top','left'))
b=[load('pillarTrim_a.blkleather_mgl',pieces=[i]) for i in range(7)]
view([b[0]],'i_shelf.png')
view([b[2],b[5],load('pillarTrim_a.carpet_001',pieces=[1]),b[3]],'i_leftside.png',views=((-1,-.3,.3),(-.8,.8,.4),'top','right'))
view([b[3]],'i_apil.png',views=((-1,-.3,.3),(1,-.3,.2),'top','front'))
dump(f)
dump(load('floor_a.metalpainted_001'))
