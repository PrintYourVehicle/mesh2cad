import numpy as np, pickle, sys; sys.path.insert(0,'work')
from scipy.interpolate import BSpline
from scipy.spatial import cKDTree
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']; R=d['R']
b=BSpline(R['tu'],R['net'][:,1],3); u=np.linspace(R['tu'][0],R['tu'][-1],400000); Pb=b(u)
dd,ii=cKDTree(Pb).query(C['Cout']); k=np.argmax(dd)
print('worst sample',k,C['Cout'][k].round(2),'dist',dd[k].round(3),'closest row pt',Pb[ii[k]].round(2),'u',u[ii[k]])
print('neighbours',C['Cout'][k-3:k+4].round(2))
print('knots near', R['tu'][(R['tu']>u[ii[k]]-0.01)&(R['tu']<u[ii[k]]+0.01)])
print('corner idx',d['corner_idx'])
