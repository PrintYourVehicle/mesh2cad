from loc import *
m=load(TX,pieces=[0])
C=[];
for p in loops(m)[1:]:
    c,a,R,e=fit_circle(p);a=a*np.sign(a@N);C.append((c,a,R));print(c,a,R)
A=unit(C[0][1]);A[0]=0;A=unit(A);up=unit(np.cross(A,-EX));up=up if up[2]>0 else -up;print('A',A,'up',up)
def G(q,c):d=np.atleast_2d(q)-c;return np.c_[d@EX,d@up,d@A]
nm='water oilPress oilTemp hour fuel voltage'.split()  # guesses
cen=[c for c,_,_ in C]
from collections import defaultdict
fs=['CenterStackStructure_label_a.gauge_001','CenterStackStructure_a.plastic_embossed_002','glassGaugeCenterStack_a.gls_clear','CenterStackBezels_a.steel']+[n+'_a.gauge_needle_002' for n in 'fuel hour minute oilPress oilTemp voltage water'.split()]+['second_a.gauge_needle_002_RED','CenterStackStructure_a.blkplastic_mgl']
for f in fs:
    print('##',f)
    for q in sorted(load(f).split(only_watertight=False),key=lambda q:-q.area):
        i=int(np.argmin([np.linalg.norm(q.bounds.mean(0)-c) for c in cen]));g=G(q.vertices,cen[i]);print(' g',i,'min',g.min(0),'max',g.max(0))
        if 'needle' in f:print(g)
print('steel');[print(G(q.vertices,cen[3])) for q in load('CenterStackBezels_a.steel').split(only_watertight=False)]
al=[]
for f,c in zip(fs[:2]+fs[3:],[(.9,.5,.3),(.8,.8,.3),(.8,.3,.3)]+[(.2,.2,.8)]*7+[(1,0,0),(.6,.6,.6)]):
    q=load(f);al.append((q.vertices,q.faces,c))
ras.tile([[ras.render(al,A,(900,800),crop=(cen[i],56)) for i in(0,3,4)],[ras.render(al,A+.7*EX,(900,800),crop=(cen[i],56)) for i in(0,3,4)]]).save('g.png')
