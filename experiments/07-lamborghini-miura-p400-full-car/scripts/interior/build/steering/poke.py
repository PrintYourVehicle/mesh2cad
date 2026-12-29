from fr import *
g=lambda n,l=3:limit(json.load(open(f'/root/work/parts/steering/{n}/{n}.json')),l)
Xr,Tr,*_=g('steering_wheel_rim');Xs,Ts,*_=g('steering_wheel_spokes')
q=L(Xs);r=np.hypot(q[:,0],q[:,1]);e=np.where(r>166.2)[0];d=igl.signed_distance(Xs[e],Xr,np.asarray(Tr,np.int64))[0];print(len(e),'end face depth: outside count',(d>0).sum(),'max out',d.max(),'at',q[e][d.argmax()])
print(q[e][d>0][:12].round(1))
K=[(Xr,Tr,(.5,.3,.15)),(Xs,Ts,(.85,.85,.88))]
ras.tile([[ras.render(K,-ax-.5*y+.3*x,(800,600),crop=(W([0,-164,0]),80)),ras.render(K,-ax+.6*x,(800,600),up=y,crop=(W([-160,27,0]),80)),ras.render(K,ax-.5*x,(800,600),up=y,crop=(W([160,27,0]),80))]]).save('poke.png')
