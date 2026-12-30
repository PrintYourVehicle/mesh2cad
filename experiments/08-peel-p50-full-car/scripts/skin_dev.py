import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from skin_fit import *
f=sys.argv[1];d=np.load(f'{W}/{f}.npz');sk=trimesh.Trimesh(d['X'],d['T'],process=False)
for tag in 'ab':
    for i in range(3):
        m=trimesh.load(f'{W}/tgt_{tag}{i}.obj',process=False);m.merge_vertices()
        import importlib;ok=np.ones(len(m.vertices),bool);u,c=np.unique(m.edges_sorted,axis=0,return_counts=True);bd=np.zeros(len(m.vertices),bool);bd[u[c==1].ravel()]=1
        cp,dist,ti=trimesh.proximity.closest_point(sk,m.vertices);ang=np.einsum('ij,ij->i',sk.face_normals[ti],m.vertex_normals);k=(~bd)&(ang>.7)
        print(f'{tag}{i} n={k.sum()} p50 {np.median(dist[k]):.2f} p90 {np.percentile(dist[k],90):.2f} p99 {np.percentile(dist[k],99):.2f}')
        j=np.where(k)[0][np.argsort(-dist[k])][:400];seen=[]
        for q in j:
            p=m.vertices[q]
            if all(np.linalg.norm(p-s)>60 for s in seen):seen.append(p);print('   ',np.round(p),round(dist[q],1),np.round(m.vertex_normals[q],1)) if len(seen)<9 else None
