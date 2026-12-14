import numpy as np, trimesh, sys, pickle, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,'work'); from bsfit import HF, clamped; import stepio
m=trimesh.load('work/hood_sc.ply',process=False); V=m.vertices
pts,_=trimesh.sample.sample_surface_even(m,150000,seed=2); P=np.vstack([pts,V])
x0,x1,z0,z1=0,400,330,900
R=P[(P[:,0]>=x0-15)&(P[:,0]<=x1+15)&(P[:,2]>=z0-15)&(P[:,2]<=z1+15)]
kx=np.unique(np.r_[np.arange(0,401,20),np.arange(100,191,4)]); kz=np.arange(330,901,30)
f=HF(clamped(kx),clamped(kz)).fit(R[:,0],R[:,2],R[:,1],lam=0.02)
inr=(R[:,0]>=x0)&(R[:,0]<=x1)&(R[:,2]>=z0)&(R[:,2]<=z1); Ri=R[inr]
r=Ri[:,1]-f.ev(Ri[:,0],Ri[:,2])
Vi=V[(V[:,0]>=x0)&(V[:,0]<=x1)&(V[:,2]>=z0)&(V[:,2]<=z1)]; rv=Vi[:,1]-f.ev(Vi[:,0],Vi[:,2])
print('ctrl net',f.nx,'x',f.nz,' samples rms %.3f max %.3f | vertices(%d) rms %.3f max %.3f'%(np.sqrt((r**2).mean()),np.abs(r).max(),len(Vi),np.sqrt((rv**2).mean()),np.abs(rv).max()))
Pn=stepio.hf_control_net(f)
# verify param == height field
w=stepio.W(); face=stepio.untrimmed_face(w,Pn,f.tx,f.tz)
import os; D=os.environ.get('SC_SANDBOX','export/')  # SolidCraft MCP sandbox folder: files must be there to be imported
w.write(D+'test_region_lsq.stp',[face],'test_region_lsq')
np.savetxt(D+'test_region_vertices.xyz',Vi,fmt='%.5f'); np.savetxt(D+'test_region_samples.xyz',Ri,fmt='%.5f')
pickle.dump(f,open('work/test_region_fit.pkl','wb'))
# mesh slices for native loft route
sys.path.insert(0,'work'); from slice import section
import json; secs={}
for z in range(330,901,30):
    L=[e for e in section(m,[0,0,1],[0,0,z])]
    e=max(L,key=len); e=e[np.argsort(e[:,0])]; e=e[(e[:,0]>=0)&(e[:,0]<=400)]
    # add exact endpoints by interpolation
    secs[z]=e[:,[0,1]].round(4).tolist()
json.dump(secs,open('work/test_sections.json','w'))
print({k:len(v) for k,v in secs.items()})
