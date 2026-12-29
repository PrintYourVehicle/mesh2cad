from itk import *
np.set_printoptions(suppress=True,linewidth=200)
B='CenterConsoleBezels_a.'
g=load('shifterAssy_a.chrome',pieces=[0])
print('gate z levels',np.unique(g.vertices[:,2].round(1),return_counts=True))
for l in loops(g):print('L',len(l),l.round(1).tolist())
t=g.vertices[g.vertices[:,2]>262]
e=g.section  # top outline: edges where normal z changes
up=g.face_normals[:,2]>.9;s=g.submesh([np.where(up)[0]],append=True);s.merge_vertices()
for l in loops(s):print('TOP',len(l),l.round(1).tolist())
r=load('shifterAssy_a.rubbertrim')
R=np.hypot(r.vertices[:,0]-.1,r.vertices[:,1]+161.4);o=np.argsort(R);print('rubber',np.unique(np.c_[R,r.vertices[:,2]].round(0),axis=0).tolist())
k=load(B+'chrome',pieces=[0]);print('switch',np.unique(k.vertices.round(1),axis=0).tolist())
for i in(3,5,6):
    q=load(B+'chrome',pieces=[i]);print(i,np.unique(q.vertices.round(1),axis=0).tolist())
q=load(B+'metalpainted_001',pieces=[4]);print('blade',np.unique(q.vertices.round(1),axis=0).tolist())
q=load(B+'plastic_smooth_colored');v=np.unique(q.vertices.round(1),axis=0);print('keyhead',v.tolist())
def R_(names,d,c,w):
    M=[(load(n).vertices,load(n).faces,cc) for n,cc in names];return ras.render(M,d,(700,560),crop=(c,w),two_sided_tint=True)
N=[(B+'chrome',(.75,.75,.75)),(B+'metalpainted_001',(.5,.8,.6)),(B+'plastic_smooth_colored',(.6,.5,.8))]
S=[('shifterAssy_a.chrome',(.6,.7,.8)),('shifterAssy_a.rubbertrim',(.8,.5,.5))]
ras.tile([[R_(N,(-.6,-.6,.6),(86,-67,264),75),R_(N,(0,0,1),(86,-67,264),75),R_(N,(0,-1,.1),(86,-67,264),75)],[R_(N,(-.8,-.6,.5),(88,-241,280),45),R_(N,(.95,-.3,.3),(88,-241,280),45),R_(N,(0,-1,.1),(88,-241,280),45)],[R_(S,(0,0,1),(0,-161,260),135),R_(S,(.5,.6,.9),(0,-161,250),150),R_(S,(0,.8,-.6),(0,-161,250),150)]]).save('look5.png')
