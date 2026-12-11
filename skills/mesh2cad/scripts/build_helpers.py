import numpy as np
from scipy.interpolate import make_interp_spline
def arclen(P): return np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
def piecewise_curve(P,cidx,density=1.0):
    idx=[0]+list(cidx)+[len(P)-1]; ca=[];kn=[];off=0.0
    for a,b in zip(idx[:-1],idx[1:]):
        Q=P[a:b+1]; s=arclen(Q); n=max(6,int(s[-1]/density)+1); u=np.unique(np.r_[np.linspace(0,1,n),s/s[-1]]); u=u[np.r_[True,np.diff(u)>0.15/s[-1]]]
        q=np.array([np.interp(u,s/s[-1],Q[:,i]) for i in range(3)]).T
        sp=make_interp_spline(u,q,k=3); t=sp.t+off
        if not kn: kn=list(t[:-1]); ca=list(sp.c)
        else: kn+=list(t[4:-1]); ca+=list(sp.c[1:])
        off+=1.0
    return np.array(ca),np.array(kn+[off]),3
