from itk import *
np.set_printoptions(precision=2,suppress=True,linewidth=180)
N=np.load('/root/work/build/stack/N.npy');N[0]=0;N=unit(N);UP=np.array([0,-N[2],N[1]]);H0=-523.6;EX=np.array([1.,0,0])
def L(q):q=np.atleast_2d(q);return np.c_[q@EX,q@UP,q@N-H0]
def W(q):q=np.asarray(q,float).reshape(-1,3);return q[:,:1]*EX+q[:,1:2]*UP+(q[:,2:]+H0)*N
TX='CenterStackStructure_a.blkplastic_textured_001'
