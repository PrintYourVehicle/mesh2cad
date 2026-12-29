import sys;sys.path.insert(0,'..')
from sfit import *
import skcache,skinlib as sk
from cagelook import cagelines
from PIL import Image
from loops import loops
from chains import chains
m=mesh('sill_left');V,N,W=vdata(m);s=json.load(open('../out/sill_left_06.json'));mm=np.array(m.vertices)
C=np.array(s['pin_xyz']);B=[]
for l in loops(m):
    L=mm[l][:-1]
    if len(L)<4: continue
    cut=sorted({int(np.argmin(np.linalg.norm(L-x,axis=1))) for x in C if np.linalg.norm(L-x,axis=1).min()<9})
    if not cut: B.append(np.vstack([L,L[:1]]));continue
    for a,b in zip(cut,cut[1:]+cut[:1]):
        g=L[np.arange(a,b+1)] if b>a else L[np.r_[np.arange(a,len(L)),np.arange(0,b+1)]];ln=np.linalg.norm(np.diff(g,axis=0),axis=1).sum()
        B.append(sk.fair(g,300) if ln>900 else g)
S=[C_[0] for C_ in chains('../targets/sill_left.obj',15,True,half=False,minlen=60)]+[C_[0] for C_ in chains('../targets/sill_left.obj',15,False,half=False,minlen=60)]
print('edges',len(B),'folds',len(S))
best=None
for lam in (3e6,):
    ps,X,Q,T,fo,st,lo=fit(s,V,N,W,B,S,lam=lam,lamf=lambda x:.05 if 470<x[1]<660 else 1.,hold=5,dmax=(12,8,6,5),bmax=8)
ps['name']='miura_p400_sill_left';print('poles',poles(ps),len(ps['F']));json.dump(ps,open('sill_left.json','w'))
c6=json.load(open('../out/sill_left_06.json'));ims=[]
X6,T6,_,_=viz.limit(c6,4);X,T,_,_=viz.limit(ps,4)
for (e,t,f) in (((3500,-600,700),(750,50,90),24),((3000,2500,500),(760,500,90),14)):
    for a,b in ((X6,T6),(X,T)): ims.append(viz.render([(a,b)],viz.cam(e,t,f,1000,500),mode='zebra',stripes=24))
I=Image.new('RGB',(2000,1000));[I.paste(i,(1000*(k%2),500*(k//2))) for k,i in enumerate(ims)];I.save('../img/sec_sill.png')
