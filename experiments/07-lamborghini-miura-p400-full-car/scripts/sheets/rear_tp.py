from rear_curves import *
V=TP.vertices;a=np.degrees(TP.face_adjacency_angles)
for y in (1700,1900,2070,2090,2150,2180):
    s=trimesh.intersections.mesh_plane(TP,[0,1,0],[0,y,0]).reshape(-1,3);s=np.unique(s[s[:,0]>=0][:,[0,2]].round(1),axis=0);print(y,s.tolist())
s=trimesh.intersections.mesh_plane(TP,[1,0,0],[200,0,0]).reshape(-1,3);print(np.unique(s[:,1:].round(1),axis=0).tolist())
