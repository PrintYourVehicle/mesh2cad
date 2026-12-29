from cagelook import *
import sys
c=json.load(open('../out/door_left_06.json'));m=trimesh.load('../targets/door_left.obj',process=False,force='mesh');X=np.array(m.vertices);T=np.array(m.faces)
par=[(X,T,viz.split_normals(X,T,20))]
v=[((2200,-900,1600),(700,600,740),12),((2300,1900,1100),(720,640,740),12),((-900,300,1300),(700,600,740),12),((2000,700,2300),(720,600,720),12)]
ims=[viz.render(par,viz.cam(e,t,f,1000,700),mode='shade',cols=[(.8,.8,.8)],lines=cagelines(c)) for e,t,f in v]
W=Image.new('RGB',(2000,1400));[W.paste(i,(1000*(k%2),700*(k//2))) for k,i in enumerate(ims)];W.save('../img/sec_b.png')
P=np.array(c['P'])
print('door quads above');
for i,q in enumerate(c['F']):
    g=P[q].mean(0)
    if g[2]>608 and g[1]>250: print(i,q,g.round().astype(int).tolist())
print('crease',[(a,b,t) for (a,b),t in zip(c['crease'],c['crease_tag'])])
for i in sorted({v for q in c['F'] for v in q if P[q].mean(0)[2]>608 and P[q].mean(0)[1]>250}): print(i,P[i].round().astype(int).tolist(),end=' ')
c=json.load(open('../out/cabin_06.json'));P=np.array(c['P']);print('\ncabin')
for i,q in enumerate(c['F']):
    g=P[q].mean(0)
    if g[0]>480 and g[1]>560: print(i,q,g.round().astype(int).tolist())
print([(i,P[i].round().astype(int).tolist()) for i in sorted({v for q in c['F'] for v in q if P[q].mean(0)[0]>480 and P[q].mean(0)[1]>560 and P[q].mean(0)[2]>800})])
print([(a,b,t,s) for (a,b),t,s in zip(c['crease'],c['crease_tag'],c['crease_s']) if P[a][0]>0]); print(c['corners'],c.keys())
