from v import *
np.set_printoptions(suppress=True,precision=1,linewidth=180)
h=load('pillarTrim_a.fabric_001',pieces=[0])
for p in loops(h):print('headloop',len(p));print(p.round(1).tolist())
def pr(m,o,n,k):
    for p in section(m,o,n):print(k,o,len(p),np.asarray(p)[:].round(1).tolist())
pr(h,(1,0,0),(1,0,0),'hx');pr(h,(300,0,0),(1,0,0),'hx');pr(h,(0,400,0),(0,1,0),'hy');pr(h,(520,0,0),(1,0,0),'hx')
s=load('pillarTrim_a.rubbertrim',pieces=[0]);t=load('pillarTrim_a.rubbertrim',pieces=[1])
for i,p in enumerate(loops(s)):print('sealloop',len(p));print(p[p[:,0]>-1].round(1).tolist()[:60])
pr(s,(1,0,0),(1,0,0),'s');pr(t,(1,0,0),(1,0,0),'t');pr(s,(400,0,0),(1,0,0),'s');pr(t,(400,0,0),(1,0,0),'t');pr(s,(0,-200,0),(0,1,0),'s');pr(s,(0,0,750),(0,0,1),'s');pr(s,(0,-500,0),(0,1,0),'s')
