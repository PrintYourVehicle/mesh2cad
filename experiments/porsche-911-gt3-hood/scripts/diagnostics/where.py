import numpy as np, pickle, trimesh, sys; sys.path.insert(0,'work')
d=pickle.load(open('work/model_half.pkl','rb')); S=d['S']
m=trimesh.load('work/hood_sc.ply',process=False)
pts,_=trimesh.sample.sample_surface_even(m,200000,seed=3); P=pts[pts[:,0]>=0]
r=P[:,1]-S.ev(P[:,0],P[:,2]); o=np.argsort(-np.abs(r))
np.set_printoptions(suppress=True,precision=1)
print(np.c_[P[o[:400:20]],r[o[:400:20]]])
