import sys;sys.path.insert(0,'..')
import os,numpy as np,trimesh,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
os.chdir('..');M={n:trimesh.load(f'targets/{n}.obj',process=False,force='mesh') for n in('rear_clam','tail_panel','cabin')}
C=dict(rear_clam='g',tail_panel='r',cabin='orange');sk=None
import skinlib as S;M['skin']=S.skin(4);C['skin']='b'
def s(a,n,o,i,j,xl,yl,t):
    for k,m in M.items():
        for p,q in trimesh.intersections.mesh_plane(m,n,o): a.plot([p[i],q[i]],[p[j],q[j]],'.-' if k!='skin' else '-',color=C[k],lw=.9,ms=3)
    a.set_xlim(*xl);a.set_ylim(*yl);a.set_aspect('equal');a.grid(alpha=.3);a.set_title(t)
fig,ax=plt.subplots(3,6,figsize=(30,17));ax=ax.ravel()
for a,(y,z) in zip(ax,((800,890),(840,880),(880,870),(920,860),(1000,840),(1300,770),(1580,690),(1625,670),(1660,650),(1690,645),(1900,600),(2060,565),(2120,555),(2150,540))): s(a,[0,1,0],[0,y,0],0,2,(490,640),(z-80,z+50),f'y={y}')
for a,x in zip(ax[14:],(5,300)): s(a,[1,0,0],[x,0,0],1,2,(770,910),(840,940),f'x={x}')
for a,x in zip(ax[16:],(5,300)): s(a,[1,0,0],[x,0,0],1,2,(1590,1700),(600,710),f'x={x}')
plt.tight_layout();plt.savefig('img/rear_s1.png',dpi=50);plt.close()
fig,ax=plt.subplots(2,5,figsize=(30,16));ax=ax.ravel()
for a,x in zip(ax,(5,300,480,520,560,600,660,700,740,755)): s(a,[1,0,0],[x,0,0],1,2,(1960,2200),(140,600),f'x={x}')
plt.tight_layout();plt.savefig('img/rear_s2.png',dpi=50)
