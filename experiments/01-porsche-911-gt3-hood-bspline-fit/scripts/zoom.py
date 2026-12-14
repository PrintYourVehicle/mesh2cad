import numpy as np, trimesh, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'work'); from slice import section
m=trimesh.load('work/hood_sc.ply',process=False)
fig,ax=plt.subplots(2,2,figsize=(16,11)); ax=ax.ravel()
for z in [1150,1200,1250,1300,1340,1380]:
    for e in section(m,[0,0,1],[0,0,z]):
        s=(e[:,0]>60)&(e[:,0]<170)
        if s.sum()>1: ax[0].plot(e[s,0],e[s,1]-e[s,1].max(),'.-',ms=3,label='z=%d'%z)
ax[0].set_title('inner vent crease: Y (rel) vs X');ax[0].legend();ax[0].grid(alpha=.3);ax[0].set_aspect('equal')
for z in [1100,1200,1300,1340,1380]:
    for e in section(m,[0,0,1],[0,0,z]):
        s=(e[:,0]>320)&(e[:,0]<480)
        if s.sum()>1: ax[1].plot(e[s,0],e[s,1]-e[s,1].max(),'.-',ms=3,label='z=%d'%z)
ax[1].set_title('outer vent crease/edge: Y(rel) vs X');ax[1].legend();ax[1].grid(alpha=.3);ax[1].set_aspect('equal')
for x in [0,10,20,30]:
    for e in section(m,[1,0,0],[x,0,0]):
        s=(e[:,2]>1280)&(e[:,2]<1420)
        if s.sum()>1: ax[2].plot(e[s,2],e[s,1],'.-',ms=3,label='x=%d'%x)
ax[2].set_title('badge recess: Y vs Z');ax[2].legend();ax[2].grid(alpha=.3);ax[2].set_aspect('equal')
for x in [200,250,300]:
    for e in section(m,[1,0,0],[x,0,0]):
        s=(e[:,2]>1250)
        if s.sum()>1: ax[3].plot(e[s,2],e[s,1],'.-',ms=3,label='x=%d'%x)
ax[3].set_title('vent opening front/rear lips: Y vs Z');ax[3].legend();ax[3].grid(alpha=.3);ax[3].set_aspect('equal')
fig.tight_layout();fig.savefig('log_img/07_feature_zoom_sections.png',dpi=80)
