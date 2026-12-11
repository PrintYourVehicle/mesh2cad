import numpy as np, trimesh, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'work'); from bsfit import HF, clamped
m=trimesh.load('work/hood_sc.ply',process=False)
V=m.vertices; half=V[:,0]>=-0.5
pts,_=trimesh.sample.sample_surface_even(m,60000,seed=1)
P=np.vstack([pts,V]); P=P[P[:,0]>=0]
tx=clamped(np.arange(0,741,40)); tz=clamped(np.arange(-20,1501,40))
f=HF(tx,tz).fit(P[:,0],P[:,2],P[:,1],lam=0.5)
Vh=V[half]; r=Vh[:,1]-f.ev(np.abs(Vh[:,0]),Vh[:,2])
print('vertex residual rms %.2f max %.2f'%(np.sqrt((r**2).mean()),np.abs(r).max()))
fig,ax=plt.subplots(figsize=(14,8))
rp=P[:,1]-f.ev(P[:,0],P[:,2])
sc=ax.scatter(P[:,2],P[:,0],c=rp,s=1,cmap='coolwarm',vmin=-6,vmax=6)
plt.colorbar(sc,label='mesh - smooth global fit (mm)');ax.set_aspect('equal');ax.set_xlabel('Z');ax.set_ylabel('X')
ax.set_title('Residual of a coarse smooth fit (40 mm knots): reveals character lines, vent ducts, badge recess, edge rolls')
ax.grid(alpha=.3); ax.set_xticks(range(0,1500,100)); ax.set_yticks(range(0,750,50))
fig.tight_layout(); fig.savefig('log_img/05_feature_map_residual.png',dpi=85)
