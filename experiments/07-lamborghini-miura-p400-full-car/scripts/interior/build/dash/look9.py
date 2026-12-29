from dk import *
b=load('gaugePod_a.blkplastic_lgl',box=((150,-9e3,0),(380,9e3,9e3)));c=Cage.of(json.load(open('/root/work/parts/dash/gauge_bezel_tacho/gauge_bezel_tacho.json')));X,T,*_=limit(c)
import glob
G=trimesh.Trimesh(*(lambda q:(q[0],q[1]))(limit(Cage.of(json.load(open('/root/work/parts/dash/gauge_pod_tacho/gauge_pod_tacho.json'))))),process=False)
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(1,2,figsize=(22,10))
g=load('gaugePod_a.blkleather_mgl',pieces=[0])
for m,k in((b,'k.-'),(trimesh.Trimesh(X,T,process=False),'b-'),(G,'g-'),(g,'r-')):
    for a in ax:
        for s in sec(m,(263.9,0,0),(1,0,0)):a.plot(s[:,1],s[:,2],k,lw=1)
ax[0].set_xlim(-375,-300);ax[0].set_ylim(600,640);ax[1].set_xlim(-375,-300);ax[1].set_ylim(470,510);f.savefig('bz.png',dpi=55)
