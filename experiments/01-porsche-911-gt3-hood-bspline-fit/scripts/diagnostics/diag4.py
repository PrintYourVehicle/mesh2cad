import numpy as np, pickle, sys; sys.path.insert(0,'work')
from scipy.interpolate import BSpline
from scipy.spatial import cKDTree
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']; W=d['W']
print('net',W['net'].shape,'knots',len(W['tu']),'tv',W['tv'])
u=np.linspace(W['tu'][0],W['tu'][-1],20000)
for k in range(3):
    r=BSpline(W['tu'],W['net'][:,k],3)(u)
    for n in ['T','Bi','Bo','Of','Lci','Lco']:
        dd,_=cKDTree(r).query(C[n]); print('row',k,n,'%.3f'%dd.max(),end=' | ')
    print()
