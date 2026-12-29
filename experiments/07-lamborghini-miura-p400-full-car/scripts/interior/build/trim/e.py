from v import *
a=load('pillarTrim_a.blkleather_mgl',pieces=[3])
for p in loops(a):print('loop',len(p),p.round(1).tolist())
def pr(m,o,n,k):
    for p in section(m,o,n):print(k,o,len(p),np.asarray(p).round(1).tolist())
for y in(-500,-400,-300,-260):pr(a,(0,y,0),(0,1,0),'y')
P=np.array([[700,-240,600],[690,-180,650],[665,-90,740],[600,40,830],[530,130,890]],float)
for z in(600,620,640,660,700,750,800,850,890):pr(a,(0,0,z),(0,-.6,1),'z')
