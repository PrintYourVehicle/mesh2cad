import numpy as np, pickle, sys; sys.path.insert(0,'work')
from scipy.interpolate import BSpline
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']; topo=pickle.load(open('work/topology.pkl','rb'))
for fname,(srf,loops) in topo['FACES'].items():
    if srf in ('S','F','Fb'):
        f=d[srf]; lo=(f.tx[3],f.tz[3]); hi=(f.tx[-4],f.tz[-4])
        for lp in loops:
            for n,_ in lp:
                P=C[n]; out=(P[:,0]<lo[0]-1e-9)|(P[:,0]>hi[0]+1e-9)|(P[:,2]<lo[1]-1e-9)|(P[:,2]>hi[1]+1e-9)
                dev=np.abs(P[:,1]-f.ev(P[:,0],P[:,2])).max()
                if out.any() or dev>1e-3: print('%s edge %s: outside-domain pts %d, max |dy| %.4f'%(fname,n,out.sum(),dev))
# ruled rows vs edge samples
def rows(R):
    return BSpline(R['tu'],R['net'][:,0],3),BSpline(R['tu'],R['net'][:,1],3)
from scipy.spatial import cKDTree
for srf,(top,bot) in [('W',('T',None)),('Wb',('Tb',None)),('R',('Cin','Cout'))]:
    a,b=rows(d[srf]); u=np.linspace(d[srf]['tu'][0],d[srf]['tu'][-1],20000)
    for nm,row in [(top,a),(bot,b)]:
        if nm is None: continue
        dd,_=cKDTree(row(u)).query(C[nm]); print(srf,nm,'samples->row max %.4f'%dd.max())
a,b=rows(d['R']); u=np.linspace(d['R']['tu'][0],d['R']['tu'][-1],200000)
dd,_=cKDTree(b(u)).query(C['Cout']); i=np.argsort(-dd)[:5]; print('Cout worst at',C['Cout'][i].round(1),dd[i].round(3))
print('corner idx',d['corner_idx'])
