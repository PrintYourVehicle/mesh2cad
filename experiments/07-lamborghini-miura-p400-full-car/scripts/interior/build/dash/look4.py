from dk import *
D=load('dashPad_a.blkleather_mgl',pieces=[0]);D2=load('dashPad_a.blkleather_mgl',pieces=[1]);
drv,pas=(D2,D) if D.bounds[0,0]<0 else (D,D2)
q=pas.copy();q.vertices[:,0]*=-1
b=load('dashPad_a.blkleather_mgl',pieces=[2,3])
print(drv.bounds,pas.bounds)
c,d,_=[*__import__('itk')._cp(q,drv.vertices)]
for lo,hi in ((-630,-560),(-560,-480),(-480,-400),(-400,-300),(-300,-240)):
    s=(drv.vertices[:,1]>=lo)&(drv.vertices[:,1]<hi)&(drv.vertices[:,2]>579);print(lo,hi,s.sum(),np.percentile(d[s],[50,90,100]).round(2))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
for m,n in((drv,'v_d.png'),(q,'v_p.png')):
    f,ax=plt.subplots(1,2,figsize=(44,26));v=m.vertices[m.vertices[:,2]>579] 
    for a,lim in zip(ax,((90,420,-630,-335),(420,740,-560,-235))):
        a.triplot(m.vertices[:,0],m.vertices[:,1],m.faces[(m.vertices[m.faces][:,:,2]>579).all(1)],lw=.4,color='b')
        for p in v:
            if lim[0]<p[0]<lim[1] and lim[2]<p[1]<lim[3]:a.text(p[0],p[1],f'{p[2]:.1f}',fontsize=9)
        a.set_xlim(lim[:2]);a.set_ylim(lim[2:]);a.set_aspect('equal')
    f.tight_layout();f.savefig(n,dpi=45)
