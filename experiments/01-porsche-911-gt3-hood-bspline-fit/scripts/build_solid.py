"""Inner skin for a printable solid: the outer NURBS skin stays exact; the inner face is a B-spline height field that
follows the true inward offset (lower envelope of balls of radius T centred on the outer surface), so the wall is
never thinner than T. Rim walls close the outline and the two vent openings.
Usage: python work/build_solid.py [thickness_mm]       -> work/model_solid.pkl"""
import numpy as np, pickle, sys, copy, time; sys.path.insert(0,'work')
import trimesh
from matplotlib.path import Path
from bsfit import HF, clamped
from build_helpers import arclen
from scipy.interpolate import make_interp_spline
T=float(sys.argv[1]) if len(sys.argv)>1 else 3.0
H=0.5                     # envelope grid step (mm)
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']; S=d['S']
t0=time.time()
# ---- 1. dense samples of the exact outer skin (half), mirrored across X=0 near the centre line
tm=trimesh.load('work/cad_tess_py.stl'); P=np.asarray(tm.vertices)
P=np.vstack([P, P[P[:,0]<T+1]*[-1,1,1]])
print('outer samples',len(P))
# ---- 2. footprint: outline (Cout) + centre line, minus the vent opening
Cout=np.vstack([C['CoutA'],C['CoutB'][1:]])
outline=np.vstack([Cout[:,[0,2]], [[0,Cout[-1,2]],[0,Cout[0,2]]]])
O=np.vstack([C['Of'],C['Or'][::-1][1:-1]])
hole=O[:,[0,2]]
# overhang check: no outer sample may project inside the opening
ins=Path(hole).contains_points(P[:,[0,2]])
print('outer samples projecting inside vent opening: %d'%ins.sum())
# ---- 3. lower envelope g(x,z)=min_q (q_y - sqrt(T^2-|p-q|^2)) on a grid
x0,z0=-2*H,Cout[:,2].min()-T-2; nx=int((Cout[:,0].max()+T+2-x0)/H)+1; nz=int((Cout[:,2].max()+T+2-z0)/H)+1
g=np.full(nx*nz,np.inf)
ix=np.floor((P[:,0]-x0)/H).astype(int); iz=np.floor((P[:,2]-z0)/H).astype(int)
r=int(np.ceil(T/H))+1
for a in range(-r,r+2):
    for b in range(-r,r+2):
        gi=ix+a; gk=iz+b; ok=(gi>=0)&(gi<nx)&(gk>=0)&(gk<nz)
        dx=x0+gi[ok]*H-P[ok,0]; dz=z0+gk[ok]*H-P[ok,2]; d2=dx*dx+dz*dz; m=d2<T*T
        np.minimum.at(g,(gi[ok][m]*nz+gk[ok][m]),P[ok,1][m]-np.sqrt(T*T-d2[m]))
g=g.reshape(nx,nz); GX,GZ=np.meshgrid(x0+np.arange(nx)*H,z0+np.arange(nz)*H,indexing='ij')
print('envelope done %.0fs'%(time.time()-t0))
pts=np.c_[GX.ravel(),GZ.ravel()]
inside=Path(outline).contains_points(pts)&~Path(hole).contains_points(pts)&(pts[:,0]>=0)
inside=inside.reshape(nx,nz)&np.isfinite(g)
# ---- 4. fit the inner height field; one-sided correction so that G <= g everywhere (wall >= T)
sel=inside.copy(); sel[1::2,:]=False; sel[:,1::2]=False      # 1 mm data grid for the fit
xs,zs,ys=GX[sel],GZ[sel],g[sel]
Gf=HF(S.tx.copy(),S.tz.copy())
w=np.ones(len(xs)); tgt=ys.copy()
for it in range(8):
    Gf.fit(xs,zs,tgt,w=w,lam=0.3,sym=True)
    res=Gf.ev(xs,zs)-ys                     # >0: inner surface too high -> wall thinner than T
    print('fit it%d: rms %.3f  max(too thin) %.3f  min %.3f'%(it,np.sqrt((res**2).mean()),res.max(),res.min()))
    if res.max()<=0.02: break
    bad=res>-0.01; w[bad]*=4; tgt[bad]-=np.clip(res[bad]+0.03,0,None)
# full-resolution check on all envelope nodes
allr=Gf.ev(GX[inside],GZ[inside])-g[inside]
print('inner vs envelope at %d nodes: max too-thin %.3f mm, mean extra thickness %.3f mm, p99 extra %.3f'%(inside.sum(),allr.max(),-allr.mean(),np.percentile(-allr,99)))
# ---- 5. curves on the inner face + vertical connectors
def lift(Q): Q=np.asarray(Q,float); return np.c_[Q[:,0],Gf.ev(Q[:,0],Q[:,2]),Q[:,2]]
def seg(a,b): return np.linspace(a,b,4)
cur={}
cur['CoutGA']=lift(C['CoutA']); cur['CoutGB']=lift(C['CoutB']); cur['OfG']=lift(C['Of']); cur['OrG']=lift(C['Or'])
zz=np.linspace(C['CoutA'][0,2],C['CoutB'][-1,2],300); cur['symG']=lift(np.c_[np.zeros_like(zz),np.zeros_like(zz),zz])
cur['segWR']=seg(C['CoutA'][0],cur['CoutGA'][0]); cur['segKG']=seg(C['CoutA'][-1],cur['CoutGA'][-1])
cur['segWF']=seg(C['CoutB'][-1],cur['CoutGB'][-1])
cur['segO1']=seg(C['Of'][0],cur['OfG'][0]); cur['segO2']=seg(C['Of'][-1],cur['OfG'][-1])
for n in ['CoutGA','CoutGB','OfG','OrG','symG']: cur[n][[0,-1],0]=cur[n][[0,-1],0]   # keep ends
cur['symG'][0]=cur['CoutGA'][0]; cur['symG'][-1]=cur['CoutGB'][-1]
wall=[ (C[n][:,1]-cur[n2][:,1]).min() for n,n2 in [('CoutA','CoutGA'),('CoutB','CoutGB'),('Of','OfG'),('Or','OrG')]]
print('rim wall heights (outer edge - inner face), min per edge:',np.round(wall,3))
# ---- 6. ruled walls (outer boundary row -> lifted row, same parameters => vertical, exact rows)
def pair_curve(P,Q,cidx,density):
    idx=[0]+list(cidx)+[len(P)-1]; ca=[];cb=[];kn=[];off=0.0
    for a,b in zip(idx[:-1],idx[1:]):
        A=P[a:b+1]; B=Q[a:b+1]; s=arclen(A); n=max(6,int(s[-1]/density)+1)
        u=np.unique(np.r_[np.linspace(0,1,n),s/s[-1]]); u=u[np.r_[True,np.diff(u)>0.15/s[-1]]]
        qa=np.array([np.interp(u,s/s[-1],A[:,i]) for i in range(3)]).T; qb=np.array([np.interp(u,s/s[-1],B[:,i]) for i in range(3)]).T
        sa=make_interp_spline(u,qa,k=3); sb=make_interp_spline(u,qb,k=3); t=sa.t+off
        if not kn: kn=list(t[:-1]); ca=list(sa.c); cb=list(sb.c)
        else: kn+=list(t[4:-1]); ca+=list(sa.c[1:]); cb+=list(sb.c[1:])
        off+=1.0
    return np.stack([np.array(ca),np.array(cb)],1),np.array(kn+[off])
srf={}
ci=d['corner_idx']
for key,(n,n2) in {'RWa':('CoutA','CoutGA'),'RWb':('CoutB','CoutGB'),'VWf':('Of','OfG'),'VWr':('Or','OrG')}.items():
    net,kn=pair_curve(C[n],cur[n2],ci.get(n) or [],1.2); srf[key]=dict(net=net,tu=kn,tv=np.array([0,0,1,1.]),ku=3,kv=1)
corner={'CoutGA':ci.get('CoutA') or [],'CoutGB':ci.get('CoutB') or []}
pickle.dump(dict(T=T,G=Gf,walls=srf,curves=cur,corner_idx=corner,
                 stats=dict(env_max_too_thin=float(allr.max()),env_mean_extra=float(-allr.mean()))),open('work/model_solid.pkl','wb'))
print('saved work/model_solid.pkl  (%.0fs)'%(time.time()-t0))
