"""Deviation of reference mesh samples/vertices to the CAD tessellation (fine STL from SolidCraft), maps + stats."""
import numpy as np, open3d as o3d, sys, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
stl,out,title=sys.argv[1],sys.argv[2],sys.argv[3]
cad=o3d.io.read_triangle_mesh(stl); sc=o3d.t.geometry.RaycastingScene(); sc.add_triangles(o3d.t.geometry.TriangleMesh.from_legacy(cad))
res={}
for nm in ['samples','vertices']:
    P=np.load('work/ref_half_%s.npy'%nm).astype(np.float32)
    q=sc.compute_closest_points(o3d.core.Tensor(P)); C=q['points'].numpy(); N=q['primitive_normals'].numpy()
    dv=P-C; dist=np.linalg.norm(dv,axis=1); sgn=np.sign((dv*N).sum(1)); sd=dist*sgn
    res[nm]=dict(n=len(P),rms=float(np.sqrt((dist**2).mean())),mean=float(dist.mean()),max=float(dist.max()),p95=float(np.percentile(dist,95)),p99=float(np.percentile(dist,99)),
                 within_0p1=float((dist<0.1).mean()),within_0p5=float((dist<0.5).mean()),within_1=float((dist<1).mean()))
    if nm=='samples': S,SD=P,sd
print(json.dumps(res,indent=1)); json.dump(res,open(out.replace('.png','.json'),'w'),indent=1)
fig,ax=plt.subplots(1,2,figsize=(20,8),gridspec_kw={'width_ratios':[3,1.2]})
o=np.argsort(np.abs(SD))
s=ax[0].scatter(S[o,2],S[o,0],c=SD[o],s=1.2,cmap='RdBu_r',vmin=-0.5,vmax=0.5)
plt.colorbar(s,ax=ax[0],label='signed deviation mesh -> CAD (mm), clipped at +-0.5')
big=np.abs(SD)>0.5; ax[0].scatter(S[big,2],S[big,0],s=5,facecolors='none',edgecolors='k',lw=.4,label='|dev| > 0.5 mm')
ax[0].set_aspect('equal');ax[0].set_xlabel('Z (mm)');ax[0].set_ylabel('X (mm)');ax[0].legend(loc='lower left');ax[0].grid(alpha=.3)
ax[0].set_title(title)
ax[1].hist(np.abs(SD),bins=np.linspace(0,1.5,61),color='#4a7ab0'); ax[1].set_yscale('log'); ax[1].set_xlabel('|deviation| mm'); ax[1].set_title('Histogram (dense samples, n=%d)'%len(SD))
r=res['samples']; rv=res['vertices']
ax[1].text(0.35,0.95,'samples: RMS %.3f  P99 %.3f  max %.2f\nvertices: RMS %.3f  P99 %.3f  max %.2f\n<0.1 mm: %.1f%%   <0.5 mm: %.1f%%'%(r['rms'],r['p99'],r['max'],rv['rms'],rv['p99'],rv['max'],100*r['within_0p1'],100*r['within_0p5']),transform=ax[1].transAxes,va='top',fontsize=9)
fig.tight_layout(); fig.savefig(out,dpi=85)
