import numpy as np, pickle, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0,'work'); from matplotlib.path import Path
d=pickle.load(open('work/model_half.pkl','rb')); S=d['S']; C=d['curves']
h=1.0; xs=np.arange(0,705,2.0); zs=np.arange(0,1450,2.0); X,Z=np.meshgrid(xs,zs,indexing='ij'); x=X.ravel(); z=Z.ravel()
f=lambda a,b: S.ev(a,b)
fx=(f(x+h,z)-f(x-h,z))/(2*h); fz=(f(x,z+h)-f(x,z-h))/(2*h)
fxx=(f(x+h,z)-2*f(x,z)+f(x-h,z))/h**2; fzz=(f(x,z+h)-2*f(x,z)+f(x,z-h))/h**2; fxz=(f(x+h,z+h)-f(x+h,z-h)-f(x-h,z+h)+f(x-h,z-h))/(4*h*h)
den=(1+fx**2+fz**2)
H=((1+fz**2)*fxx-2*fx*fz*fxz+(1+fx**2)*fzz)/(2*den**1.5)
K=(fxx*fzz-fxz**2)/den**2
xz=lambda n: C[n][:,[0,2]]
outer=np.vstack([np.vstack([xz('CinA'),xz('CinB')]),xz('symF'),xz('Tb'),xz('symR')]); hole=np.vstack([xz('T'),xz('CL')])
ins=Path(outer).contains_points(np.c_[x,z])&~Path(hole).contains_points(np.c_[x,z])
fig,ax=plt.subplots(1,2,figsize=(20,7))
for a,v,t,lim in [(ax[0],-H*1000,'mean curvature (1/m), skin S (sign: + = convex/crowned)',8),(ax[1],np.sign(K)*np.sqrt(np.abs(K))*1000,'signed sqrt(|Gaussian curvature|) (1/m)',4)]:
    vv=np.where(ins,v,np.nan).reshape(X.shape)
    im=a.pcolormesh(Z,X,vv,cmap='jet',vmin=-lim if 'Gauss' in t else 0,vmax=lim,shading='auto'); plt.colorbar(im,ax=a); a.set_aspect('equal'); a.set_title(t); a.set_xlabel('Z'); a.set_ylabel('X')
fig.suptitle('Fairness check of the reconstructed skin: smooth colour fields = no ripples; sharp stripes = intended character line')
fig.tight_layout(); fig.savefig('log_img/16_curvature_fairness.png',dpi=80)
