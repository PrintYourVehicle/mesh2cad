from common import *
import json as J
c=Cage.of(J.load(open('card.json')));m=load('doorCardLF_a.blkleather_bump_mgl',pieces=[0]);print(deviation(c,m))
X,Tri,*_=limit(c);S=trimesh.Trimesh(X,Tri,process=False);p,_=trimesh.sample.sample_surface(S,6000,seed=1);q,d,i=igl_=__import__('itk')._cp(m,p)
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
sg=(p-q)[:,0];sd=np.where(sg>0,d,-d)
f,ax=plt.subplots(figsize=(22,13));s=ax.scatter(p[:,1],p[:,2],c=sd,cmap='coolwarm',vmin=-3,vmax=3,s=9);plt.colorbar(s);ax.invert_xaxis();ax.set_aspect('equal');f.tight_layout();f.savefig('dv.png',dpi=60)
