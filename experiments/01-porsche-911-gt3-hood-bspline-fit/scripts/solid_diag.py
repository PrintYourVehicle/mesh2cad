import numpy as np, pickle, sys; sys.path.insert(0,'work')
import trimesh
from matplotlib.path import Path
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']; s=pickle.load(open('work/model_solid.pkl','rb')); G=s['G']
P=np.asarray(trimesh.load('work/cad_tess_py.stl').vertices)
O=np.vstack([C['Of'],C['Or'][::-1][1:-1]]); hole=Path(O[:,[0,2]])
ins=hole.contains_points(P[:,[0,2]]); dd,_=cKDTree(O[:,[0,2]]).query(P[ins][:,[0,2]])
print('inside-hole samples: max xz depth %.3f mm, at'%dd.max(), P[ins][np.argmax(dd)].round(1))
# thickness map: distance from points on G (inside footprint) to outer surface
Cout=np.vstack([C['CoutA'],C['CoutB'][1:]]); outline=Path(np.vstack([Cout[:,[0,2]],[[0,Cout[-1,2]],[0,Cout[0,2]]]]))
gx,gz=np.meshgrid(np.arange(0,705,2.0),np.arange(0,1449,2.0),indexing='ij'); q=np.c_[gx.ravel(),gz.ravel()]
m=outline.contains_points(q)&~hole.contains_points(q); q=q[m]
Q=np.c_[q[:,0],G.ev(q[:,0],q[:,1]),q[:,1]]
t,_=cKDTree(P).query(Q)
print('wall thickness (inner face -> outer skin): min %.3f p1 %.3f median %.3f p99 %.3f max %.3f'%tuple(np.percentile(t,[0,1,50,99,100])))
fig,ax=plt.subplots(figsize=(14,6)); sc=ax.scatter(q[:,1],q[:,0],c=t,s=2,cmap='viridis',vmin=2.9,vmax=4.5)
plt.colorbar(sc,label='wall thickness (mm)'); ax.set_xlabel('Z (mm)'); ax.set_ylabel('X (mm)'); ax.set_aspect('equal')
ax.set_title('Wall thickness of the printable solid (target 3 mm, never thinner): min %.2f, median %.2f mm'%(t.min(),np.median(t)))
plt.tight_layout(); plt.savefig('log_img/19_wall_thickness.png',dpi=110)
json=__import__('json'); json.dump(dict(min=float(t.min()),p1=float(np.percentile(t,1)),median=float(np.median(t)),p99=float(np.percentile(t,99)),max=float(t.max())),open('log_img/19_wall_thickness.json','w'),indent=1)
