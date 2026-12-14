import numpy as np, pickle, sys; sys.path.insert(0,'work')
d=pickle.load(open('work/model_half.pkl','rb'))
for k in ['W','L','Wb','R']:
    N=d[k]['net']
    for r in range(N.shape[1]):
        D=np.diff(N[:,r],axis=0); c=(D[:-1]*D[1:]).sum(1)/(np.linalg.norm(D[:-1],axis=1)*np.linalg.norm(D[1:],axis=1)+1e-12)
        bad=np.where(c<0)[0]
        if len(bad): print(k,'row',r,'reversals',len(bad),'at',N[bad[:6]+1,r].round(1).tolist())
import stepio
for k in ['S','F']:
    P=stepio.hf_control_net(d[k]); print(k,'HF net is monotone in x,z by construction')
