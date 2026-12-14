import numpy as np, trimesh, sys, pickle, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'work'); from bsfit import HF, clamped
from collections import Counter
m=trimesh.load('work/hood_sc.ply',process=False)
V=m.vertices
# boundary distance for roll exclusion
e=np.sort(m.edges,axis=1); c=Counter(map(tuple,e)); bnd=np.array([k for k,v in c.items() if v==1])
B=[]
for a,b in bnd:
    for t in np.linspace(0,1,12): B.append(V[a]*(1-t)+V[b]*t)
B=np.array(B); from scipy.spatial import cKDTree; bt=cKDTree(B)
pts,_=trimesh.sample.sample_surface_even(m,150000,seed=2)
P=np.vstack([pts,V]); P=P[P[:,0]>=0]
d,_=bt.query(P); 
def knots(lo,hi,base,bands):
    k=set(np.arange(lo,hi+1e-6,base).round(3))
    for a,b,s in bands: k|=set(np.arange(a,b+1e-6,s).round(3))
    k=np.array(sorted(k)); out=[k[0]]
    for v in k[1:]:
        if v-out[-1]>=min(2.5,base)-1e-9: out.append(v)
    if out[-1]!=hi: out[-1]=hi
    return np.array(out)
def run(roll_excl, base, lam, tag):
    sel=d>roll_excl; Q=P[sel]
    kx=knots(0,730,base,[(90,190,5),(340,440,6),(0,60,6)])
    kz=knots(-20,1480,base,[(1120,1460,6)])
    f=HF(clamped(kx),clamped(kz)).fit(Q[:,0],Q[:,2],Q[:,1],lam=lam)
    Vh=V[V[:,0]>=0]; dv,_=bt.query(Vh); Vh=Vh[dv>roll_excl]
    r=Vh[:,1]-f.ev(Vh[:,0],Vh[:,2]); rq=Q[:,1]-f.ev(Q[:,0],Q[:,2])
    print('%s nx=%d nz=%d  vertices: rms %.3f max %.3f | dense samples: rms %.3f max %.3f  p99 %.3f'%(tag,f.nx,f.nz,np.sqrt((r**2).mean()),np.abs(r).max(),np.sqrt((rq**2).mean()),np.abs(rq).max(),np.percentile(np.abs(rq),99)))
    return f,Q,rq
for base,lam in [(20,0.05),(15,0.02)]:
    f,Q,rq=run(6,base,lam,'base%d lam%g'%(base,lam))
pickle.dump(dict(f=f),open('work/fit_fine.pkl','wb'))
np.save('work/Q.npy',Q); np.save('work/rq.npy',rq)
