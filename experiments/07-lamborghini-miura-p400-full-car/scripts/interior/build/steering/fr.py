from itk import *
ax=unit([0,0.9260494781415366,0.37740212510418875]);x=np.array([-1.,0,0]);y=np.cross(ax,x);C=load('steeringWheel_a.wood_001').bounds.mean(0)+.188*y;C[0]=377.45 if 0 else C[0]
W=lambda p:C+np.asarray(p,float)[...,:1]*x+np.asarray(p,float)[...,1:2]*y+np.asarray(p,float)[...,2:3]*ax
def L(V):V=np.asarray(V)-C;return np.stack([V@x,V@y,V@ax],-1)
