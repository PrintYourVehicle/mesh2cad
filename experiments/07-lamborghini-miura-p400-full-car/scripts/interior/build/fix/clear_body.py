"""Move trim that touches the experiment 06 body (3 mm walls) just clear of it: a smooth push, at most ~2 mm, only near the clash."""
import sys;sys.path.insert(0,'/root/work/tk')
from asm import *
b=pickle.load(open(f'{ROOT}/cache/body.pkl','rb'))
def clear(key,walls,t,gap=.25,mirror=False,it=12):
    g,k=key.split('/');D=f'{ROOT}/parts/{key}';q=json.load(open(f'{D}/qa.json'));c=Cage.of(json.load(open(f'{D}/{k}.json')));P0=np.array(c.P);tg=trimesh.load(f'{D}/target.obj',process=False)
    V=np.vstack([b[w][0] for w in walls]);o=0;F=[]
    for w in walls:F.append(b[w][1]+o);o+=len(b[w][0])
    F=np.vstack(F);need=(t+gap)
    for i in range(it):
        # test the skin itself and the back of the wall t behind it
        s=thicken(c,t) if t else c;X,_,T,*_=limit(s,3);d,_,C=igl.signed_distance(X,V,F)[:3];m=d<gap
        if not m.any():break
        N=unit_rows(C-X)*np.where(d<0,1,-1)[:,None];n=len(c.P);W=T[:,:n]+(T[:,n:] if t else 0);A=W[m];w=np.asarray(A.sum(0)).ravel();mv=(A.T@(N[m]*(gap+.1-d[m])[:,None]))/np.maximum(w,1e-9)[:,None];mv*=np.minimum(1,w/.6)[:,None]*1.3
        # spread to neighbours so that the push fades out smoothly
        nb=collections.defaultdict(set)
        for f in c.F:
            for a,e in zip(f,f[1:]+f[:1]):nb[a].add(e);nb[e].add(a)
        sp_=mv.copy()
        for v in range(n):
            q_=np.mean([mv[a] for a in nb[v]],0)*.5
            if np.linalg.norm(q_)>np.linalg.norm(sp_[v]):sp_[v]=q_
        P=np.array(c.P)+sp_
        if mirror:
            Q=P*[-1,1,1];j=cKDTree(P0).query(P0*[-1,1,1])[1];P=(P+Q[j])/2
        c.P=P.tolist()
    print(key,'rounds',i,'left',int(m.sum()),'moved max',np.linalg.norm(np.array(c.P)-P0,axis=1).max().round(2),flush=True)
    twin='_left' in k
    save(c,g,mirror_copy=twin,target=tg,solid=t or None,material=q['material'],views=('bottom',(-.4,-1,-.5),(-.9,.3,.3)),notes=q['notes'].split(' Moved by at most')[0]+f' Moved by at most {np.linalg.norm(np.array(c.P)-P0,axis=1).max():.1f} mm to clear the body panels.')
unit_rows=lambda A:A/(np.linalg.norm(A,axis=1)[:,None]+1e-12)
J={'h':('trim/headliner',('cabin',),2.0,.25,True),'a':('trim/a_pillar_trim_left',('cabin',),1.5,.25),'s':('doors/door_window_seal_left',('cabin','door_left'),0)}
clear(*J[sys.argv[1]])
