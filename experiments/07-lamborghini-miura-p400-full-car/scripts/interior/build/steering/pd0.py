from itk import *
np.set_printoptions(precision=1,suppress=True,linewidth=220)
import glob
def P(n,k=None):
    m=load(n,pieces=k);return (m.vertices,m.faces,(.75,.7,.6))
A=[P('pedalBrake_a.metalpainted_001'),P('pedalBrake_a.metalpainted_alpha'),P('pedalClutch_a.metalpainted_001'),P('pedalClutch_a.metalpainted_alpha'),P('pedalGas_a.metalpainted_001'),P('pedalGas_a.metalpainted_alpha'),P('pedals_a.metalpainted_001'),P('pedals_a.metalpainted_alpha'),P('pedals_a.blkplastic_ridges_001')]
for i,c in((1,(.3,.3,.3)),(3,(.3,.3,.3)),(5,(.3,.3,.3)),(7,(.3,.3,.3)),(8,(.4,.4,.5))):A[i]=(*A[i][:2],c)
B=A
k=dict(two_sided_tint=True)
ras.tile([[ras.render(B,v,(800,700),crop=((335,-590,180),260),**k) for v in((-.3,1,.25),(-.6,-.8,.3),(1,.05,.1))],[ras.render(B,(-.3,1,.2),(800,700),crop=((313,-585,262),70),**k),ras.render(B,(-.4,-1,.2),(800,700),crop=((313,-585,262),70),**k),ras.render(B,(-.6,-1,.3),(800,700),crop=((330,-600,155),90),**k)],[ras.render(B,(-.3,1,.2),(800,700),crop=((235,-585,220),130),**k),ras.render(B,(-.4,-1,.2),(800,700),crop=((235,-585,220),130),**k),ras.render(B,(-.3,1,.2),(800,700),crop=((590,-585,205),150),**k)]]).save('pd0.png')
b=load('pedalBrake_a.metalpainted_001',pieces=[2]);print('brake pad');V=b.vertices;print(V[np.lexsort((V[:,0],V[:,2]))])
q=load('pedalBrake_a.metalpainted_alpha');print(q.vertices)
a=load('pedalBrake_a.metalpainted_001',pieces=[0]);V=a.vertices;print('brake arm');print(V[np.lexsort((V[:,0],V[:,2].round(0)))])
for i in(1,3):
    a=load('pedalBrake_a.metalpainted_001',pieces=[i]);V=a.vertices;print('bracket',i);print(V[np.lexsort((V[:,1],V[:,0].round(0)))])
