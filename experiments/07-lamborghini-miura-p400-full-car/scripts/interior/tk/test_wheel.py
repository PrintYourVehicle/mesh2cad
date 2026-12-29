from itk import *
# steering rim axis/centre from the game mesh
m=load('steeringWheel_a.wood_001');describe(m)
c,s,Vt=np.linalg.svd(m.vertices-m.vertices.mean(0),full_matrices=False);print('axis',Vt[2])
C=m.bounds.mean(0);ax=Vt[2];ax=ax*np.sign(ax[1])
V=m.vertices-C;h=V@ax;r=np.linalg.norm(V-h[:,None]*ax,axis=1);print('r',r.min(),r.max(),'h',h.min(),h.max())
R=(r.min()+r.max())/2;x=unit(np.cross((0,0,1),ax));y=np.cross(ax,x);n=24;f=circle_scale(n)
c=Cage('test rim');path=[C+f*R*(np.cos(t)*x+np.sin(t)*y) for t in 2*np.pi*np.arange(n)/n]
c.tube(path,(r.max()-r.min())/2,n=8,closed=True,up=ax);c.orient('out')
save(c,'_test',target=m,views=('rear34','rear'))
d=Cage('test sheet');X=[[(u*100,v*80,20*np.sin(u*2)) for v in range(4)] for u in range(5)];I=d.grid(X);d.corner([I[0,0],I[0,-1],I[-1,0],I[-1,-1]]);d.crease(I[2]);d.orient(lambda p:(0,0,1));d=interpolate(d);save(d,'_test',solid=3.)
e=Cage('test knob');I=e.revolve([(20,0),(20,15)],(0,0,0),(0,0,1),n=16,sharp={0:10,1:3});e.cap(I[1],dome=2);e.cap(I[0]);e.orient('out');save(e,'_test')
