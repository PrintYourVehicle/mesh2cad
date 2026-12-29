from fr import *
s=load('steeringWheel_a.chrome',pieces=[0]);h=load('steeringWheel_a.chrome',pieces=[1]);b=load('steeringWheel_a.lam_badge_005')
K=[(s.vertices,s.faces,(.8,.8,.8)),(h.vertices,h.faces,(.5,.6,.8)),(b.vertices,b.faces,(.8,.7,.3))]
c1=W([0,-105,0]);c2=W([0,0,0]);c3=W([0,-155,0])
k=dict(two_sided_tint=True)
ras.tile([[ras.render(K,ax,(800,700),up=y,crop=(c1,130),**k),ras.render(K,-ax+.6*x+.4*y,(800,700),up=y,crop=(c1,130),**k),ras.render(K,ax-.8*x+.3*y,(800,700),up=y,crop=(c3,70),**k)],[ras.render(K,ax-.6*y,(800,700),up=y,crop=(c2,130),**k),ras.render(K,-ax+.6*y,(800,700),up=y,crop=(c2,130),**k),ras.render(K[:1],ax-.5*y,(800,700),up=y,crop=(c2,130),**k)]]).save('l5.png')
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,A=plt.subplots(3,1,figsize=(24,14))
for m,c in((s,'k'),(h,'b'),(b,'r'),(load('steeringWheel_a.wood_001'),'g')):
    for i,(o,n) in enumerate(((0,x),(6,x),(0,None))):
        q=section(m,W([o,0,0]) if n is not None else W([0,-115,0]),x if n is not None else y)
        for p in q:
            p=L(p);A[i].plot(p[:,1 if n is not None else 0],p[:,2],c+'-o',ms=3)
for a in A:a.set_aspect('equal');a.grid()
A[0].set_xlim(-190,60);A[1].set_xlim(-190,60);A[2].set_xlim(-30,30)
plt.tight_layout();plt.savefig('l5s.png',dpi=60)
