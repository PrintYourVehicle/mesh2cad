from loc import *
m=load(TX,pieces=[0])
lm=trimesh.Trimesh(L(m.vertices),m.faces,process=False)
print('UP',UP)
cs=[(-75.58,365.4),(-2.46,365.4),(70.66,365.4),(-73.36,285.05),(-2.46,285.05),(68.44,285.05)]
V=lm.vertices
for h in(-.3,-1,-2,-4,-8,-12,-16,-20,-25,-29):
    for p in section(lm,(0,0,h),(0,0,1)):
        if len(p)>8 and np.ptp(p[:,0])<90:
            q=p[:,:2];a=np.linalg.lstsq(np.c_[2*q,np.ones(len(q))],(q**2).sum(1),rcond=None)[0];R=np.sqrt(a[2]+a[0]**2+a[1]**2);rr=np.hypot(*(q-a[:2]).T);print(h,'c',a[:2],'R',R,'err',abs(rr-R).max(),'ext',np.ptp(q,axis=0))
# hole circles: axis and rings
for i,p in enumerate(loops(m)[1:]):
    c,ax,R,e=fit_circle(p);print('bot',L(c)[0],'axis local',ax@EX,ax@UP,ax@N,'R',R)
print('vertical section x=70.66')
for p in section(lm,(70.5,0,0),(1,0,0)):print(p[:,1:])
print('section x=30');
for p in section(lm,(32,0,0),(1,0,0)):print(p[:,1:])
print('horiz section v=300')
for p in section(lm,(0,325,0),(0,1,0)):print(p[:,[0,2]])
s=load('CenterStackStructure_label_a.screw_002');
for q in s.split(only_watertight=False):print('screw',L(q.bounds.mean(0))[0],np.ptp(L(q.vertices),0),L(q.vertices)[:,2].min())
b=load('CenterStackBezels_a.chrome')
for q in b.split(only_watertight=False):print('switch',L(q.vertices).min(0),L(q.vertices).max(0))
q=b.split(only_watertight=False)[0];print(L(q.vertices))
q=load('CenterStackBezels_a.plastic_smooth_colored_GREEN').split(only_watertight=False)[0];print('green',L(q.vertices))
ims=[ras.render([(q.vertices,q.faces,(.7,.7,.7)) for q in[load('CenterStackBezels_a.chrome'),load('CenterStackBezels_a.steel')]]+[(q.vertices,q.faces,(.4,.7,.4)) for q in [load('CenterStackBezels_a.plastic_smooth_colored_GREEN')]]+[(m.vertices,m.faces,(.8,.7,.5))],d,(900,700),crop=(c,w)) for d,c,w in((N+.6*EX,(-35,-342,456),50),(N-.6*EX-.3*UP,(-85,-325,502),60),(EX,(35,-342,456),40))]
ras.tile([ims]).save('sw.png')
