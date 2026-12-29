from v import *
def pr(m,o,n,k):
    for p in sec(m,o,n):print(k,o,len(p),p.round(1).tolist())
h=load('pillarTrim_a.fabric_001',pieces=[0])
s=load('pillarTrim_a.rubbertrim',pieces=[0]);t=load('pillarTrim_a.rubbertrim',pieces=[1])
pr(h,(1,0,0),(1,0,0),'hx');pr(h,(300,0,0),(1,0,0),'hx');pr(h,(0,400,0),(0,1,0),'hy');pr(h,(520,0,0),(1,0,0),'hx')
pr(s,(1,0,0),(1,0,0),'s');pr(t,(1,0,0),(1,0,0),'t');pr(t,(400,0,0),(1,0,0),'t');pr(s,(0,-200,0),(0,1,0),'s200');pr(s,(0,0,0),(0,1,0),'s0');pr(s,(0,-500,0),(0,1,0),'s500')
a=load('pillarTrim_a.blkleather_mgl',pieces=[3])
for y in(-500,-400,-300,-260):pr(a,(0,y,0),(0,1,0),'y')
T=np.array([-.35,.6,.55])
for o in((700,-200,630),(690,-150,670),(660,-80,730),(600,30,820),(550,110,880)):pr(a,o,(-.35,.6,.6),'z')
b=load('rearviewMirror_a.mirrorcenter')
for p in loops(b):print('mir',p.round(1).tolist())
