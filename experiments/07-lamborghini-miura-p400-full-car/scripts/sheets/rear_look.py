import sys;sys.path.insert(0,'..')
import os,json,numpy as np,viz,skinlib as S,trimesh
os.chdir('..')
from PIL import Image
c=json.load(open('out/rear_clam_06.json'));P=np.array(c['P']);F=np.array(c['F'])
X,T,fo,Q=viz.limit(c,3);n=viz.vnormals(X,T)
f=fo[:len(Q)];cen=X[Q].mean(1);nr=n[Q].mean(1);nr/=np.linalg.norm(nr,axis=1)[:,None]
mm=cen.copy();s=np.sign(mm[:,0]);s[s==0]=1;mm[:,0]*=s
q,sn,d=S.project(mm,4);sn[:,0]*=s
on=(d<9)&(np.einsum('ij,ij->i',sn,nr)>.7)
frac=np.bincount(f,on,len(F))/np.bincount(f,minlength=len(F))
cov=frac>.5;print('covered',cov.sum(),'of',len(F));np.save('sec/rear_cov.npy',frac)
P2,T2=X,T
L=viz.patch_lines(X,Q,fo,(20,20,200))
ct=[tuple(sorted(e)) for e in c['crease']]
L+=[(P[list(e)],(255,0,255)) for e in ct]
parts=[(X,T[~cov[fo]]),(X,T[cov[fo]])]
def go(nm,e,t,fv,up=(0,0,1),W=1300,H=850,pp=parts,LL=L): viz.render(pp,viz.cam(e,t,fv,W,H,up),mode='shade',cols=[(.95,.5,.1),(.75,.75,.75)],lines=LL,out=f'img/rear_{nm}.png')
go('a',(2600,4400,1900),(300,1500,500),20)
go('b',(1300,4300,700),(400,2150,350),17)
go('c',(-900,-300,2600),(500,1300,600),28)
