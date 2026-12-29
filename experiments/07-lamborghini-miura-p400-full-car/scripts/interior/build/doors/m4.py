from itk import *
np.set_printoptions(suppress=True,linewidth=180)
P=load('doorCardLF_a.blkleather_bump_mgl',pieces=[1]);v=P.vertices
print('pocket');print(np.unique(v.round(1),axis=0))
H=load('doorCardLF_a.blkleather_bump_mgl',pieces=[2]);print('handle verts',len(H.vertices));
for l in loops(H):print(len(l),l.mean(0).round(1),fit_circle(l)[2:],fit_circle(l)[1].round(2))
T=load('doorCardLF_a.metalpainted_001');s=sorted(T.split(only_watertight=False),key=lambda q:-q.area)
for i,q in enumerate(s):
    print('metal',i);print(np.unique(q.vertices.round(1),axis=0).tolist() if len(q.vertices)<80 else 'many')
