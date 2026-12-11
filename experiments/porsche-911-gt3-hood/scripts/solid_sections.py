import trimesh,numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
m=trimesh.load('export/porsche_911_gt3_hood_solid_3mm.stl')
def sec(z): return [e for e in m.section(plane_origin=[0,0,z],plane_normal=[0,0,1]).discrete if len(e)>2]
fig=plt.figure(figsize=(15,9)); gs=fig.add_gridspec(2,3,height_ratios=[1,2])
ax=fig.add_subplot(gs[0,:])
for e in sec(700): ax.fill(e[:,0],e[:,1],color='#4a7ab5',ec='k',lw=.4)
ax.set_title('Cross-section at Z = 700 mm, full width (vertical scale exaggerated 4x)'); ax.set_aspect(4); ax.set_xlabel('X (mm)'); ax.set_ylabel('Y (mm)'); ax.grid(alpha=.3)
for k,(z,win,title) in enumerate([(700,(545,590,82,104),'Z 700: edge roll + rim wall'),(1340,(-15,120,-150,-100),'Z 1340: badge pocket + centre'),(1340,(345,420,-160,-120),'Z 1340: vent opening edge')]):
    a=fig.add_subplot(gs[1,k])
    for e in sec(z): a.fill(e[:,0],e[:,1],color='#4a7ab5',ec='k',lw=.6)
    a.set_xlim(*win[:2]); a.set_ylim(*win[2:]); a.set_aspect('equal'); a.set_title(title,fontsize=10); a.grid(alpha=.3); a.set_xlabel('X (mm)')
fig.suptitle('Printable solid: 3 mm wall grown inward from the unchanged outer NURBS skin (true scale below)',fontsize=12)
plt.tight_layout(); plt.savefig('log_img/21_solid_cross_sections.png',dpi=110); print('ok')
