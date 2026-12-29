from v import *
s=load('pillarTrim_a.rubbertrim',pieces=[0]);t=load('pillarTrim_a.rubbertrim',pieces=[1])
def pr(m,o,n):
    n=unit(n)
    for p in sec(m,o,n):
        if p[:,0].mean()<-1:continue
        i=p[0];o_=p[-1]
        if i[2]>o_[2]:p=p[::-1];i=p[0];o_=p[-1]
        a=unit(o_-i);v=np.cross(n,a);print(np.round(o,0),'I',i.round(1),'O',o_.round(1),'uv',[((q-i)@a).round(1) for q in p],[((q-i)@v).round(1) for q in p])
pr(s,(1,-625,620),(1,0,0));pr(s,(300,-600,620),(1,.15,0));pr(s,(560,-510,620),(.6,.8*.9,0));pr(s,(690,-390,620),(.4,.9,0));pr(s,(719,-300,620),(0,1,0))
nP=unit((-.35,.62,.62))
for o in((715,-200,660),(680,-120,720),(630,-20,800),(570,80,870)):pr(s,o,nP)
for x,n in((1,(-1,0,0)),(250,(-1,-.03,.03)),(400,(-1,-.13,.1)),(500,(-1,-.18,.12))):pr(t,(x,80,925),n)
for p in loops(t):q=p[p[:,0]>-1];print('t',q.round(1).tolist())
P=loops(s)[0];q=P[P[:,0]>-1];print('s',q.round(1).tolist()[60:])
