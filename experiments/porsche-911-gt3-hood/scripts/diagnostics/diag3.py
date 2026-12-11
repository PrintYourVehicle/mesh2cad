import numpy as np, pickle, sys; sys.path.insert(0,'work')
from scipy.interpolate import BSpline
from scipy.spatial import cKDTree
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']; topo=pickle.load(open('work/topology.pkl','rb'))
from build_helpers import piecewise_curve
def edgepts(n):
    P=C[n]
    if len(P)<=4: return np.linspace(P[0],P[-1],50)
    c,k,dg=piecewise_curve(P,d['corner_idx'].get(n) or [],0.5); b=BSpline(k,c,dg); return b(np.linspace(k[0],k[-1],3000))
for fname,(srf,loops) in topo['FACES'].items():
    if srf in ('S','F','Fb'):
        f=d[srf]
        for n,_ in loops[0]+sum(loops[1:],[]):
            E=edgepts(n); print('%-15s %-5s max |dy| %.3f'%(fname,n,np.abs(E[:,1]-f.ev(E[:,0],E[:,2])).max()))
    else:
        R=d[srf]; u=np.linspace(R['tu'][0],R['tu'][-1],6000); v=np.linspace(0,1,41)
        rows=[BSpline(R['tu'],R['net'][:,k],3)(u) for k in range(R['net'].shape[1])]
        if len(rows)==2: G=np.concatenate([rows[0][:,None]*(1-v[None,:,None])+rows[1][:,None]*v[None,:,None]]).reshape(-1,3)
        else:
            vv=v[:21]; G=np.concatenate([(rows[0][:,None]*(1-vv[None,:,None])+rows[1][:,None]*vv[None,:,None]).reshape(-1,3),(rows[1][:,None]*(1-vv[None,:,None])+rows[2][:,None]*vv[None,:,None]).reshape(-1,3)])
        t=cKDTree(G)
        for n,_ in loops[0]:
            dd,_=t.query(edgepts(n)); print('%-15s %-5s max dist %.3f'%(fname,n,dd.max()))
