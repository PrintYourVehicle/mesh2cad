import numpy as np, open3d as o3d, pickle, sys; sys.path.insert(0,'work')
from scipy.spatial import cKDTree
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']
for stl in sys.argv[1:]:
    cad=o3d.io.read_triangle_mesh(stl); sc=o3d.t.geometry.RaycastingScene(); sc.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(cad))
    P=np.load('work/ref_half_samples.npy').astype(np.float32)
    dist=sc.compute_distance(o3d.core.Tensor(P)).numpy()
    db,_=cKDTree(np.vstack([C['CoutA'],C['CoutB']])[:,[0,2]]).query(P[:,[0,2]])
    for lo,hi in [(0,1),(1,2),(2,4),(4,8)]:
        s=(db>=lo)&(db<hi); print(stl[-14:],'dist-to-outline %d-%d mm: n=%d rms %.3f max %.3f'%(lo,hi,s.sum(),np.sqrt((dist[s]**2).mean()),dist[s].max()))
