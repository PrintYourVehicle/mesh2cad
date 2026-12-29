from itk import *
np.set_printoptions(precision=2,suppress=True,linewidth=180)
m=load('CenterStackStructure_a.blkplastic_textured_001',pieces=[0])
r=load('CenterStackStructure_a.blkplastic_textured_001',pieces=[1])
n=m.face_normals;A=m.area_faces
# dominant normals
k=np.round(n,2);u,inv=np.unique(k,axis=0,return_inverse=True);a=np.bincount(inv.ravel(),A);o=np.argsort(-a)[:10]
for i in o:print(u[i],a[i])
i0=o[0];N=(n*A[:,None])[(n@unit(u[i0]))>.999].sum(0);N=unit(N);N=N if N[1]>0 else -N
f=abs(n@N)>.999;h=m.triangles_center[f]@N;print('N',N);hh=np.round(h,1)
for v in np.unique(hh):print(' plane h',v,A[f][hh==v].sum())
ex=np.array([1.,0,0]);ey=unit(np.cross(N,ex));print('ey',ey)
np.save('N.npy',N)
L=lambda q:np.c_[q@ex,q@ey,q@N]
print('panel local bounds',L(m.vertices).min(0),L(m.vertices).max(0))
print('loops');
for p in loops(m):
    q=L(p);c,ax,R,e=fit_circle(p) if len(p)>4 else (0,0,0,0);print(len(p),q.min(0),q.max(0),'fit',L(np.atleast_2d(c))[0] if len(p)>4 else '',R,e)
print('outer',L(loops(m)[0]))
# vertices heights histogram by hole
V=L(m.vertices)
for x,y0 in((-75,0),(-2,0),(71,0)):pass
print('roll verts');print(r.vertices[np.argsort(r.vertices[:,2])]);print(L(r.vertices[np.argsort(r.vertices[:,2])]))
ims=[ras.render([(m.vertices,m.faces,(.8,.7,.5)),(r.vertices,r.faces,(.6,.7,.8))],d,(900,800),mode='shade',crop=(c,w)) for d,c,w in((N,m.bounds.mean(0),260),(-N,m.bounds.mean(0),260),((1,.0,.0),m.bounds.mean(0),260))]
ras.tile([ims]).save('src.png')
