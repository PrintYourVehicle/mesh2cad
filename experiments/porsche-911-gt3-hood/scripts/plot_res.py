import numpy as np, matplotlib, sys; matplotlib.use('Agg'); import matplotlib.pyplot as plt
Q=np.load(sys.argv[1]); rq=np.load(sys.argv[2]); out=sys.argv[3]; title=sys.argv[4]; v=float(sys.argv[5]) if len(sys.argv)>5 else 1.0
fig,ax=plt.subplots(figsize=(14,8))
o=np.argsort(np.abs(rq))
sc=ax.scatter(Q[o,2],Q[o,0],c=rq[o],s=1.5,cmap='coolwarm',vmin=-v,vmax=v)
plt.colorbar(sc,label='signed deviation mesh - CAD (mm)');ax.set_aspect('equal');ax.set_xlabel('Z (mm)');ax.set_ylabel('X (mm)')
ax.set_title(title);ax.grid(alpha=.3);ax.set_xticks(range(0,1500,100));ax.set_yticks(range(0,750,50))
big=np.abs(rq)>1.0; ax.scatter(Q[big,2],Q[big,0],s=6,facecolors='none',edgecolors='k',lw=.4)
fig.tight_layout();fig.savefig(out,dpi=85)
