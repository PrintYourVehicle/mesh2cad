import numpy as np, open3d as o3d, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
cad=o3d.io.read_triangle_mesh('work/cad_tess_py.stl'); sc=o3d.t.geometry.RaycastingScene(); sc.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(cad))
P=np.load('work/ref_half_samples.npy').astype(np.float32); V=np.load('work/ref_half_vertices.npy').astype(np.float32)
fig,ax=plt.subplots(1,2,figsize=(18,8))
for a,(X,s) in zip(ax,[(P,2),(V,30)]):
    q=sc.compute_closest_points(o3d.core.Tensor(X)); C=q['points'].numpy(); N=q['primitive_normals'].numpy(); dv=X-C; sd=np.linalg.norm(dv,axis=1)*np.sign((dv*N).sum(1))
    sel=(X[:,2]>1020)&(X[:,0]<480)
    o=np.argsort(np.abs(sd[sel])); im=a.scatter(X[sel][o,2],X[sel][o,0],c=sd[sel][o],s=s,cmap='RdBu_r',vmin=-0.75,vmax=0.75)
    a.set_aspect('equal'); a.grid(alpha=.3); a.set_xlabel('Z'); a.set_ylabel('X')
plt.colorbar(im,ax=ax,label='signed deviation (mm)'); ax[0].set_title('vent + badge: dense samples'); ax[1].set_title('vent + badge: original mesh vertices')
fig.savefig('log_img/15_deviation_vent_zoom.png',dpi=85)
