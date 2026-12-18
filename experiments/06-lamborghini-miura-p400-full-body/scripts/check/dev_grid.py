import sys, numpy as np, trimesh, collections
d=np.load(sys.argv[1]); S=trimesh.Trimesh(d['X'],d['Tri'],process=False)
m=trimesh.load(sys.argv[2],force='mesh'); thr=float(sys.argv[3]) if len(sys.argv)>3 else 2
P,_=trimesh.sample.sample_surface_even(S,200000); _,dd,_=trimesh.proximity.closest_point(m,P)
s=(dd>thr)&(P[:,0]>=0); K=np.round(P[s]/100).astype(int); c=collections.Counter(map(tuple,K))
print('share >', thr, round(100*(dd>thr).mean(),1), '%')
for key,n in c.most_common(int(sys.argv[4]) if len(sys.argv)>4 else 14): print(np.array(key)*100, n, dd[s][np.all(K==key,axis=1)].max().round(1))
