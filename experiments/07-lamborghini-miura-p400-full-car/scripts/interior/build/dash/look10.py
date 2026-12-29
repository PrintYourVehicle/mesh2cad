from dk import *
import os
os.system('')
from pod import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(1,2,figsize=(20,16))
for a,p in zip(ax,PODS()):
    c=p.build();X,T,*_=limit(c)
    for m,k in((p.m,'r-'),(trimesh.Trimesh(X,T,process=False),'b-')):
        for s in sec(m,(p.cx(-340.),0,0),(1,0,0)):a.plot(s[:,1],s[:,2],k,lw=1)
        for s in sec(m,(0,0,555),(0,0,1)):a.plot(s[:,1],s[:,0]-p.cx0+350,k,lw=1)
        for s in sec(m,(0,0,592),(0,0,1)):a.plot(s[:,1],s[:,0]-p.cx0+350,k,lw=1)
    a.set_aspect('equal')
f.savefig('pd.png',dpi=55)
