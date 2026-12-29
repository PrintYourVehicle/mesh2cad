from src import *
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(1,2,figsize=(26,13))
for x,c in((376,'k'),(480,'C1'),(550,'C0'),(575,'C2'),(595,'C3'),(602,'C4')):
    for m in(seat,P):
        for p in section(m,(x,0,0),(1,0,0)):ax[0].plot(p[:,1],p[:,2],c=c,lw=1.3)
    for m in(seat,P):
        for p in section(m,(2*CX-x,0,0),(1,0,0)):ax[0].plot(p[:,1],p[:,2],c=c,lw=.5,ls='--')
ax[0].set_aspect('equal');ax[0].grid()
for k,l in enumerate([loops(P)[0],loops(seat)[1]]):ax[0].plot(l[:,1],l[:,2],'m.-' if k==0 else 'c.-',ms=5,lw=.6)
for p in section(P,(376,0,0),(1,0,0)):ax[1].plot(p[:,1],p[:,2],'k.-',ms=4,lw=.8)
ax[1].set_aspect('equal');ax[1].grid();f.tight_layout();f.savefig('s1.png',dpi=75);plt.close(f)
# sections across: horizontal/vertical planes
f,ax=plt.subplots(3,4,figsize=(26,16));ax=ax.ravel()
O=np.array([0,170,250.]) # fan centre guess
sts=[('y',-190),('y',-150),('y',-50),('y',50),('y',150),('f',20),('f',45),('t',.15),('t',.35),('t',.6),('t',.85),('t',.96)]
b0=np.array([0,250,190.]);b1=np.array([0,520,545.]);d=unit(b1-b0)
for a,(k,v) in zip(ax,sts):
    if k=='y':o,n,w=(0,v,0),np.array([0,1.,0]),np.array([0,0,1.])
    elif k=='f':t=np.radians(v);o=(0,120,300);n=np.array([0,np.cos(t),np.sin(t)]);w=np.array([0,-np.sin(t),np.cos(t)])
    else:o=b0+(b1-b0)*v;n=d;w=np.array([0,-d[2],d[1]])
    for m,c in((seat,'C0'),(P,'C1')):
        for p in section(m,o,n):a.plot(p[:,0]-CX,(p-o)@w,'.-',c=c,ms=4,lw=1);a.plot(CX-p[:,0],(p-o)@w,c='0.7',lw=.7)
    a.set_aspect('equal');a.set_title(f'{k}{v}');a.grid()
f.tight_layout();f.savefig('s2.png',dpi=75)
