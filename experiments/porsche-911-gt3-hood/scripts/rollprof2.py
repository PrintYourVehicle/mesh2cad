import numpy as np, trimesh, pickle, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'work'); from slice import section
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']; S=d['S']
RC=pickle.load(open('work/raw_curves.pkl','rb')); raw=RC['Cout']
m=trimesh.load('work/hood_sc.ply',process=False)
Co=C['Cout']; t=np.gradient(Co,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
from scipy.spatial import cKDTree
dd,_=cKDTree(raw).query(Co); print('smoothed outline vs raw polyline-vertices: max %.2f'%dd.max())
# distance of smoothed outline to raw boundary polyline (dense)
dense=np.vstack([np.linspace(a,b,50) for a,b in zip(raw[:-1],raw[1:])]); d2,_=cKDTree(dense).query(Co)
print('smoothed outline vs raw boundary polyline: max %.2f  at'%d2.max(), Co[np.argmax(d2)].round(1))
fig,axs=plt.subplots(2,4,figsize=(20,9)); axs=axs.ravel()
for ax,i in zip(axs,[5,20,40,60,80,120,200,300]):
    p=Co[i]; nin=np.array([-t[i,2],0,t[i,0]]); nin/=np.linalg.norm(nin)
    if nin[2]<0 and p[0]<300: nin=-nin
    for L in section(m,t[i],p):
        e=np.linalg.norm(L-p,axis=1)
        if e.min()>8: continue
        s=(L-p)@nin; sel=np.abs(s)<25; ax.plot(s[sel],L[sel,1]-p[1],'.-',ms=4)
    ss=np.linspace(-5,25,200); q=p[None,:]+ss[:,None]*nin[None,:]; ax.plot(ss,S.ev(q[:,0],q[:,2])-p[1],'r-',lw=.8)
    ax.set_title('rear station %d X=%.0f Z=%.0f (gap %.2f)'%(i,p[0],p[2],d2[i]),fontsize=9); ax.grid(alpha=.3); ax.set_aspect('equal'); ax.set_ylim(-6,8); ax.set_xlim(-8,25)
fig.tight_layout(); fig.savefig('work/rear_profiles.png',dpi=75)
