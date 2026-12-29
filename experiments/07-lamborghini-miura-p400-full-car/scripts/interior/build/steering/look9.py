from fr import *
np.set_printoptions(precision=1,suppress=True,linewidth=200)
s=load('steeringColumn_a.carpet_001');st=load('steeringColumn_a.blkplastic_lgl',pieces=[1]);sm=load('steeringColumn_a.blkplastic_lgl',pieces=[0,2]);mt=load('steeringColumn_a.metalpainted_001')
q=load('steeringColumn_a.blkplastic_lgl',pieces=[0]);print('disc',fit_circle(q.vertices))
q=load('steeringColumn_a.blkplastic_lgl',pieces=[2]);print('p2',q.vertices)
for l in loops(s):print('loop',len(l),l.min(0),l.max(0))
l=loops(s);print(l[0]);
for a in l[:3]:
    try:print(fit_circle(a))
    except Exception as e:print(e)
V=s.vertices;u=np.unique(V.round(1),axis=0);print(len(u))
K=[(s.vertices,s.faces,(.8,.6,.4)),(st.vertices,st.faces,(.7,.7,.75)),(sm.vertices,sm.faces,(.4,.5,.9)),(mt.vertices,mt.faces,(.4,.8,.5))]
c=(395,-320,485)
ras.tile([[ras.render(K,v,(700,560),crop=(c,300),two_sided_tint=True) for v in((-.7,-.9,.6),(.7,.9,.6),(0,0,1))],[ras.render(K,v,(700,560),crop=(c,300),two_sided_tint=True) for v in((1,0,0),(-1,0,0),(0,0,-1))],[ras.render(K,v,(700,560),crop=((580,-290,470),90),two_sided_tint=True) for v in((0,1,.3),(0,-1,.3),(0,0,1))]]).save('l9.png')
f=[]
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,A=plt.subplots(2,6,figsize=(30,10));A=A.ravel()
a=unit([0,.9261,.3774])
for i,h in enumerate((-35,-60,-90,-120,-150,-170,-190,-205,-215,-225,-240,-250)):
    o=W([0,0,h])
    for p in section(s,o,ax):
        p=L(p);A[i].plot(p[:,0],p[:,1],'k-o',ms=2)
    A[i].set_aspect('equal');A[i].set_title(h);A[i].grid()
plt.tight_layout();plt.savefig('l9s.png',dpi=50)
p=L(V);print('local bounds',p.min(0),p.max(0))
for y0 in np.unique(V[:,1].round(0)):
    k=abs(V[:,1]-y0)<.6
    if k.sum()>15:print(y0,k.sum(),V[k].min(0),V[k].max(0))
