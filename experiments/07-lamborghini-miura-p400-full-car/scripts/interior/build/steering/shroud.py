from fr import *
np.set_printoptions(precision=1,suppress=True,linewidth=200)
s=load('steeringColumn_a.carpet_001');ls=loops(s)
c0,a,R0,e=fit_circle(ls[1]);a=unit([0,-abs(a[1]),-abs(a[2])]);c0[0]=377.48;xx=np.array([1.,0,0]);up=np.cross(xx,a);up*=np.sign(up[2])
loc=lambda V:np.stack([(np.asarray(V)-c0)@xx,(np.asarray(V)-c0)@up,(np.asarray(V)-c0)@a],-1);wor=lambda p:c0+p[...,:1]*xx+p[...,1:2]*up+p[...,2:3]*a
if __name__=='__main__':
    print('rear outline',loc(ls[0]));rod=load('steeringColumn_a.metalpainted_001',pieces=[0]);print('rod',loc(rod.vertices));V=loc(s.vertices);k=(V[:,2]>136);print(V[k][np.argsort(V[k][:,2])])
