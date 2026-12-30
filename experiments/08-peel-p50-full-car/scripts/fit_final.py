"""How far the finished body (CAD) is from the game mesh: distance from each outside mesh vertex to the CAD, above and below the belt line."""
from common import *
b=[obj(n) for n in BODY];print(BODY)
C=trimesh.util.concatenate([trimesh.load(f'{W}/parts/{n}.stl') for n in('body_upper_moulding','body_lower_moulding','door_outer','belt_strip')])
sk=np.load(W+'/skin2.npz');S_=trimesh.Trimesh(sk['X'],sk['T'],process=False);R={}
P=np.vstack([m.vertices for m in b]);N=np.vstack([m.vertex_normals for m in b]);q,d,t=trimesh.proximity.closest_point(S_,P);ok=(np.einsum('ij,ij->i',S_.face_normals[t],N)>.6)&(d<30)
P,d=P[ok],d[ok];_,dc,_=trimesh.proximity.closest_point(C,P);z=P[:,2]-(365+(P[:,1]+635)/1330*47)
for n,k in(('above belt',z>25),('belt band',abs(z)<=25),('below belt',z<-25)):print(n,k.sum(),'to finished CAD p50 %.2f p90 %.2f p99 %.2f'%tuple(np.percentile(dc[k],(50,90,99))),'| to skin p50 %.2f p90 %.2f p99 %.2f'%tuple(np.percentile(d[k],(50,90,99))))
k=z>25;w=np.argsort(-dc*k)[:3000:250]
for i in w:print(np.round(P[i]).tolist(),round(dc[i],1))
