from k import *
from scipy.interpolate import LinearNDInterpolator
_X=limit(json.load(open('/root/work/parts/trim/headliner/headliner.json')),3)[0];_f=LinearNDInterpolator(_X[:,:2],_X[:,2])
def H(p):
    """height of the headliner's visible face, groove bridged"""
    p=np.atleast_2d(p)[:,:2].astype(float);z=_f(p);g=(p[:,1]>152)&(p[:,1]<186)&(abs(p[:,0])<100)
    a=_f(np.c_[p[:,0],np.full(len(p),150.)]);b=_f(np.c_[p[:,0],np.full(len(p),187.)]);return np.where(g,a+(b-a)*(p[:,1]-150)/37,z)
