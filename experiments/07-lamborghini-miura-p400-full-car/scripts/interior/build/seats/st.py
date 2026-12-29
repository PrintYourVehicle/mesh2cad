from src import *
q=load('seatBeltL_a.steel',box=B).split(only_watertight=False)
for m in q:
    V=m.vertices
    if V[:,0].min()>300:o,r,u=np.array([410.4,171.1,133.35]),unit([20,35.4,-.1]),None;p2=np.array([439.75,154.55,132.35])
    else:o=np.array([224.9,143.25,147.15]);r=unit([5.4,40.3,-6.5]);p2=np.array([273.75,135.5,130.2])
    u=p2-o;u-=r*(u@r);u=unit(u);n=np.cross(u,r);print('o',o,'u',u.round(3),'r',r.round(3),'n',n.round(3))
    W=(V-o)@np.array([u,r,n]).T;print(W[np.lexsort((W[:,1],W[:,0]))].round(1).tolist())
b=load('seatBeltL_a.seat_belt_001',box=B)
for pt in((151,126,185),(200,133,172),(174,130,185),(190,151,180),(230,142,140)):
    c,d,i=(lambda s:(s,0,0))(None);k=np.argsort(np.linalg.norm(b.triangles_center-pt,axis=1))[:4];print(pt,b.triangles_center[k].round(0).tolist(),b.face_normals[k].round(2).tolist())
