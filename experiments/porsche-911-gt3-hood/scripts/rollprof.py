import numpy as np, trimesh, pickle, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'work'); from slice import section
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']; S=d['S']
m=trimesh.load('work/hood_sc.ply',process=False)
Co=np.vstack([C['CoutA'],C['CoutB']]); t=np.gradient(Co,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
fig,axs=plt.subplots(2,4,figsize=(20,9)); axs=axs.ravel()
for ax,i in zip(axs,[20,150,300,500,700,900,1050,1150]):
    p=Co[i]; pl=section(m,t[i],p)
    # inward direction in XZ
    nin=np.array([-t[i,2],0,t[i,0]]); nin/=np.linalg.norm(nin)
    if not trimesh.path.polygons.Polygon if False else None: pass
    for L in pl:
        dd=np.linalg.norm(L-p,axis=1)
        if dd.min()>5: continue
        s=(L-p)@nin; ysel=np.abs(s)<25
        ax.plot(s[ysel],L[ysel,1]-p[1],'.-',ms=4)
        # CAD skin
    ss=np.linspace(-5,25,200); q=p[None,:]+ss[:,None]*nin[None,:]
    ax.plot(ss,S.ev(q[:,0],q[:,2])-p[1],'r-',lw=0.8,label='S fit')
    ax.set_title('outline station %d at X=%.0f Z=%.0f'%(i,p[0],p[2]),fontsize=9); ax.grid(alpha=.3); ax.set_aspect('equal'); ax.set_ylim(-6,8); ax.set_xlim(-8,25)
axs[0].legend()
fig.suptitle('Mesh profile across the outline (x: mm inward from boundary, y: height relative to boundary vertex)')
fig.tight_layout(); fig.savefig('log_img/12_edge_roll_profiles.png',dpi=80)
