import sys;sys.path.insert(0,'..')
from sfit import *
import skcache,skinlib as sk
from cagelook import cagelines
from PIL import Image
LAM=float(sys.argv[1]) if len(sys.argv)>1 else 1e8
m=mesh('cabin');V,N,W=vdata(m)
c=json.load(open('../out/cabin_06.json'));P=np.array(c['P'])
keep=[i for i,q in enumerate(c['F']) if not ((P[q].mean(0)[2]<880) and P[q].mean(0)[1]>600 and abs(P[q].mean(0)[0])>600)]
s,mp=sub(c,keep);s['mir']=[mp[c['mir'][v]] for v in sorted(mp,key=mp.get)]
crest=sk.project(sk.fair([[604,764,896],[604.5,778,894],[605,800,891],[605,824,888]],60))[0];sk.save('cabin_crest',crest)
inv={b:a for a,b in mp.items()}
for i,p in enumerate(s['pins']):
    x=np.array(s['pin_xyz'][i]);
    for e in (crest[0],crest[-1]):
        f=np.array([np.sign(x[0]) or 1,1,1])
        if np.linalg.norm(np.abs(x[0])*np.array([1,0,0])+x*[0,1,1]-e)<12: s['pin_xyz'][i]=(e*f).tolist();print('crest pin',x.round(1),(e*f).round(1))
# edges of the mesh as fair curves between the pinned corners (right half)
from loops import loops
C=np.array([x for x in s['pin_xyz'] if x[0]>=0]);B=[]
mm=np.array(m.vertices)
for l in loops(m):
    L=mm[l]
    if L[:,0].max()<100: continue
    L=L[:-1] if np.allclose(L[0],L[-1]) else L
    cut=sorted({int(np.argmin(np.linalg.norm(L-x,axis=1))) for x in C if np.linalg.norm(L-x,axis=1).min()<9})
    cut+= [int(np.argmin(np.abs(L[:,0])+np.where(k_,0,1e6))) for k_ in ((L[:,1]<0),(L[:,1]>0)) if np.abs(L[k_][:,0]).min()<5] if len(cut) else []
    # centre points: smooth over them, so do not cut there
    cut=sorted(set(cut[:-0] if 0 else [x for x in cut if L[x][0]>5]))
    for a,b in zip(cut,cut[1:]+cut[:1]):
        idx=np.arange(a,b+1) if b>a else np.r_[np.arange(a,len(L)),np.arange(0,b+1)]
        if len(idx)<2: continue
        g=L[idx];ln=np.linalg.norm(np.diff(g,axis=0),axis=1).sum()
        if ln<8: B.append(g);continue
        B.append(sk.fair(g,170 if ln>400 else 100))
B=[b for b in B if b[:,0].max()>0]+[crest];B=B+[b*[-1,1,1] for b in B]
from chains import chains
FL=[C_[0] for C_ in chains('../targets/cabin.obj',22,True,minlen=250) if C_[0][:,0].min()>500]
FL=[sk.fair(f_,150) for f_ in FL if f_[:,2].min()>600];print('folds',[(f_[0].round(),f_[-1].round()) for f_ in FL]);FL+= [f_*[-1,1,1] for f_ in FL]
sel=~((np.abs(V[:,0])>600)&(V[:,2]<885)&(V[:,1]>560))
ps,X,Q,T,fo,st,lo=fit(s,V[sel],N[sel],W[sel],B,FL,lam=1e6,lamf=lambda x:LAM/1e6 if x[2]>915 or (abs(x[0])<500 and x[2]>890) else 1.,hold=5,mirror=True,dmax=(15,8,6,5),bmax=9)
ps['name']='miura_p400_cabin_main';print('quads',len(ps['F']),'poles',poles(ps));json.dump(ps,open('cabin_main.json','w'))
c6=json.load(open('../out/cabin_06.json'));X6,T6,_,_=viz.limit(c6,4);X,T,_,_=viz.limit(ps,4);ims=[]
for (e,t,f) in (((3000,-3500,3200),(150,100,800),20),((1800,3200,2200),(200,500,880),17)):
    for (a,b) in ((X6,T6),(X,T)): ims.append(viz.render([(a,b)],viz.cam(e,t,f,1000,700),mode='zebra',lines=cagelines(ps) if 0 else None))
I=Image.new('RGB',(2000,1400));[I.paste(i,(1000*(k%2),700*(k//2))) for k,i in enumerate(ims)];I.save('../img/sec_cabin.png')
