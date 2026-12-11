import numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import sys; sys.path.insert(0,"work"); from slice import section
m=trimesh.load('work/hood_sc.ply',process=False)
fig,ax=plt.subplots(2,1,figsize=(16,12))
for z in [5,150,300,500,700,900,1000,1100,1200,1300,1350,1400,1430]:
    s=section(m,[0,0,1],[0,0,z])
    if s is None: continue
    for e in s:
        e=e[e[:,0]>=-1]
        if len(e)<2: continue
        ax[0].plot(e[:,0],e[:,1],'.-',ms=2,lw=0.8)
        ax[0].text(e[:,0].max(),e[:,1][np.argmax(e[:,0])],'z=%d'%z,fontsize=7)
ax[0].set_aspect('equal');ax[0].set_title('Transverse sections (X>=0), Y vs X');ax[0].grid(alpha=.3)
for x in [0,80,100,150,200,300,450,600]:
    s=section(m,[1,0,0],[x,0,0])
    if s is None: continue
    for e in s:
        ax[1].plot(e[:,2],e[:,1],'.-',ms=2,lw=0.8)
        ax[1].text(e[:,2].min(),e[:,1][np.argmin(e[:,2])],'x=%d'%x,fontsize=7)
ax[1].set_aspect('equal');ax[1].set_title('Longitudinal sections, Y vs Z');ax[1].grid(alpha=.3)
fig.tight_layout();fig.savefig('log_img/04_raw_sections.png',dpi=80)
