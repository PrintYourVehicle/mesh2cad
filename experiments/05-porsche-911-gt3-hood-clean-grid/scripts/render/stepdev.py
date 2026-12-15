import sys, numpy as np, trimesh
d=np.load(sys.argv[1]); S=trimesh.Trimesh(d['X'],d['Tk'],process=False); m=trimesh.load('target_quads_nobadge.obj',process=False,force='mesh')
out=[]
for z in (1500, 1600, 1660,1700,1740,1780):
    L=trimesh.intersections.mesh_plane(S,[0,0,1],[0,0,z]).reshape(-1,3); L=L[(L[:,0]>-160)&(L[:,0]<-100)]
    _,dd,_=trimesh.proximity.closest_point(m,L); out.append(f'z{z}:{dd.max():.2f}')
print('step-zone max dev', ' '.join(out))
