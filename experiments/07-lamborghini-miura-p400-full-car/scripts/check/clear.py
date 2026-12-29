import numpy as np,trimesh
d=np.load('out/interior.npz');X,T,K=d['X'],d['Tri'],d['K']
for tag,L in (('exp07',['cabin','door_left','door_right','front_clam','rear_clam','sill_left','sill_right']),('exp06',['cabin','door_left','door_right','front_clam','rear_clam','sill_left','sill_right'])):
    print(tag)
    if tag=='exp06':
        import viz;A=[]
        for n in L: x,t,_,_=viz.limit(f'out/{n}_06.json',4);A.append(dict(X=x,Tri=t,N=viz.split_normals(x,t,12)))
    else: A=[np.load(f'out/panels/{n}.npz') for n in L];o=np.cumsum([0]+[len(a['X']) for a in A]);m=trimesh.Trimesh(np.vstack([a['X'] for a in A]),np.vstack([a['Tri']+k for a,k in zip(A,o)]),process=False);N=np.vstack([a['N'] for a in A]);pid=np.concatenate([np.full(len(a['Tri']),i) for i,a in enumerate(A)])
    np.random.seed(0);from scipy.spatial import cKDTree;near=np.where(cKDTree(trimesh.sample.sample_surface(m,400000)[0]).query(X,workers=3)[0]<14)[0];cp=np.zeros_like(X);dist=np.full(len(X),1e9);ti=np.zeros(len(X),int)
    for c in np.array_split(near,max(1,len(near)//4000)): cp[c],dist[c],ti[c]=trimesh.proximity.closest_point(m,X[c])
    n=N[ti].mean(1);n/=np.linalg.norm(n,axis=1)[:,None];s=((cp-X)*n).sum(1);al=np.abs(s)>.9*dist   # depth below the outer skin
    vk=np.zeros(len(X),int);vk[T.ravel()]=np.repeat(K,3);bad=al&(s<3)&(dist<40)
    for k in np.unique(vk[bad]):
        q=bad&(vk==k);i=np.where(q)[0][s[q].argmin()];print(f"{d['names'][k]:36s} vertices {q.sum():5d}  least depth {s[i]:6.2f}  into the 3 mm wall {3-s[i]:5.2f}  at {X[i].round(0)} panel {L[pid[ti[i]]]}")
