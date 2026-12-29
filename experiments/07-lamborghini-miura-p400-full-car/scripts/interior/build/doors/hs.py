from itk import *
H=load('doorCardLF_a.blkleather_bump_mgl',pieces=[2]);v=H.vertices
A=np.array([7.3,355.8]);B=np.array([-76.7,455.7]);e=(B-A)/np.hypot(*(B-A));s=(v[:,1:]-A)@e;t=(v[:,1:]-A)@np.array([-e[1],e[0]])
print('len',np.hypot(*(B-A)));o=np.argsort(s);print(np.c_[s,t,v[:,0]][o].round(1).tolist())
