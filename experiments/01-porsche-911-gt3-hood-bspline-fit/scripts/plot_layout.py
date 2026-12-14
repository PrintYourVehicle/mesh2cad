import numpy as np, pickle, trimesh, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'work')
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']
m=trimesh.load('work/hood_sc.ply',process=False); V=m.vertices
fig,axs=plt.subplots(1,2,figsize=(20,9),gridspec_kw={'width_ratios':[2.2,1]})
for ax,(xl,zl) in zip(axs,[((-10,730),(-10,1460)),((-5,480),(1020,1455))]):
    ax.triplot(V[:,2],V[:,0],m.faces,lw=0.15,color='0.75')
    col=dict(T='red',CL='orange',Bi='blue',Bo='blue',Of='black',Or='black',Ot='cyan',Tb='red',Bb='blue',CinA='green',CinB='green',CoutA='black',CoutB='black',WK='magenta',symF='purple',symR='purple',symB='purple')
    for n,c in col.items():
        if n in C: P=C[n]; ax.plot(P[:,2],P[:,0],color=c,lw=1.6 if n!='WK' else 1.0,ls='--' if n=='WK' else '-')
    ax.set_xlim(*zl);ax.set_ylim(*xl);ax.set_aspect('equal');ax.set_xlabel('Z (mm)');ax.set_ylabel('X (mm)');ax.grid(alpha=.2)
axs[0].set_title('Curve network (half model, X>=0): red=top creases, blue=floor creases, black=free edges/opening,\norange=floor/skin seam, green=skin trim (edge-roll top), purple=symmetry plane, magenta dashed=wall knee')
axs[0].text(700,350,'S  main skin',fontsize=14); axs[0].text(1250,250,'F  vent floor',fontsize=11); axs[0].text(1330,30,'Fb/Wb badge',fontsize=9)
axs[1].set_title('Zoom: vent scoop + badge pocket')
fig.tight_layout(); fig.savefig('log_img/10_curve_network_patch_layout.png',dpi=85)
