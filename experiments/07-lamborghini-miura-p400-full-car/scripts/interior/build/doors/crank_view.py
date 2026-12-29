from itk import *
T=load('doorCardLF_a.metalpainted_001');C=load('doorCardLF_a.chrome');H=load('doorCardLF_a.blkleather_bump_mgl',pieces=[2])
s=sorted(C.split(only_watertight=False),key=lambda q:-q.area)
M=[(T.vertices,T.faces,(.6,.65,.75)),(H.vertices,H.faces,(.5,.5,.5))]+[(q.vertices,q.faces,(.85,.75,.5)) for q in s[1:]]
r=[]
for ce,w in [((690,-215,390),150),((670,500,580),110),((680,-90,552),140),((670,-35,405),170)]:
    r.append([ras.render(M,d,(520,440),crop=(ce,w),angle=35) for d in((-1,0,0),(-1,.7,.6),(-.4,-1,.1),(-.2,.1,1))])
ras.tile(r).save('small.png')
for i in(1,4,2):
    print('chrome',i);print(np.unique(s[i].vertices.round(1),axis=0).tolist())
