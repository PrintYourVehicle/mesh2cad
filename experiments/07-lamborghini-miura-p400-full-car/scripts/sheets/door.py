import sys;sys.path.insert(0,'..')
from sfit import *
import skcache,skinlib
from loops import loops
m=mesh('door_left');l=max(loops(m),key=len);P=np.array(m.vertices)[l][:-1]
i=np.argmin(np.linalg.norm(P-[709,-439,616],axis=1));P=np.roll(P,-i,0);P=P[np.r_[0,np.arange(len(P)-1,0,-1)]] if P[3][1]<P[0][1] else P
near=lambda x:int(np.argmin(np.linalg.norm(P-x,axis=1)))
seg=lambda a,b:P[near(a):near(b)+1]
# ---- where the door skin ends along the window
A=skinlib.fair(seg([709,-439,616],[771,-208,612]),140);B=skinlib.fair(seg([757,-195,617],[732,409,615]),250)
foot=np.array([[753,428,616],[751,472,618],[749,542,621],[745,642,625]],float)
belt=[np.array(a,float) for a in (A,skinlib.dens([A[-1],B[0]]),B,skinlib.dens([B[-1],foot[0]]),skinlib.fair(foot,220))]
belt=[skinlib.project(b)[0] for b in belt];bl=np.vstack([belt[0]]+[b[1:] for b in belt[1:]]);skinlib.save('door_belt',bl)
foot_c=belt[4];cut=belt[3]
c=json.load(open('../out/door_left_06.json'));V,N,W=vdata(m)
# ---- sail: the panel behind the side window with its lip along the glass
s,mp=sub(c,range(57,73));win=skinlib.fair(seg([732,409,615],[589,690,875]),150);rear=skinlib.fair(seg([604,745,869],[745,642,625])[::1],150)
top=np.array([[599,691,875],[602,729,874],[604,744,871]],float);
inv={b:a for a,b in mp.items()}
pin={71:cut[0],72:foot_c[0],57:foot_c[-1],90:win[-1],91:np.array([599,691,875.]),94:rear[0]}
k=[i for i,t in enumerate(s['crease_tag']) if t=='lipfold'];s['crease']=[s['crease'][i] for i in k]
# one more line across the lip's flat start
P_=s['P'];lo=[71,72,73,74,57];hi=[75,76,78,79,77];nw=[]
for a_,b_ in zip(lo,hi): nw.append(len(P_));P_.append([(x*.5+y*.5) for x,y in zip(P_[mp[a_]],P_[mp[b_]])])
F2=[]
for q in s['F']:
    lk=[(mp[a_],mp[b_],n_) for a_,b_,n_ in zip(lo,hi,nw) if mp[a_] in q and mp[b_] in q]
    if len(lk)==2:
        mm={a_:n_ for a_,b_,n_ in lk};mh={b_:n_ for a_,b_,n_ in lk};F2+=[[mh.get(v,v) for v in q],[mm.get(v,v) for v in q]]
    else: F2.append(q)
s['F']=F2;s['crease']=[e for e in s['crease'] if set(e)!={mp[72],mp[76]}]+[[mp[72],nw[1]],[nw[1],mp[76]]];s['crease_tag']=['lipfold']*len(s['crease'])
s['pins']=[mp[k] for k in pin];s['pin_xyz']=[list(map(float,x)) for x in pin.values()];s['corners']=[mp[k] for k in pin]
for k,x in pin.items(): s['P'][mp[k]]=list(map(float,x))
s['crease_s']=[3.]*len(s['crease'])
sel=(V[:,2]>617)&(V[:,1]>405)
fold=sharp(m,15,lambda q:q[2]>620 and q[1]>430 and q[0]<765 )
from chains import chains
FC=[C[0] for C in chains('../targets/door_left.obj',15,True,minlen=200)]
FL=[C for C in FC if min(np.linalg.norm(C-[730,534,665],axis=1))<4 and min(np.linalg.norm(C-[599,691,875],axis=1))<8];print('fold chains',len(FL))
fl=[skinlib.fair(C[C[:,2]>640][np.argsort(C[C[:,2]>640][:,2])],120) for C in FL[:1]]
s,X,Q,T,fo,st,_=fit(s,V[sel],N[sel],W[sel],[cut,foot_c,win,rear,np.array([win[-1],[599,691,875]]),top],fl,lam=6e5,hold=6,dmax=(20,12,8,5))
s['name']='door_sail';print('sail',len(s['F']),'poles',poles(s))
# ---- bar: outer face only
q=[73,74,78,79,83,84,88,89,93,94];b,mp=sub(c,q);b['crease']=[];b['crease_tag']=[];b['crease_s']=[]
# edges of the flat outer face, read off horizontal sections of the mesh
fr=np.array([(797.4,595.9,640),(796.2,615,657),(790.9,629.4,676),(779.7,642.8,700),(738.2,671.6,760),(705,690,800),(670,708,840)])
re=np.array([(796,643,640),(795.3,651.6,657),(790.6,659.7,676),(778.9,669.7,700),(737.8,694.9,760),(705,711,800),(668,726,840)])
b0=skinlib.project([[798,563,618],[796.5,633,626.7]])[0]
fr=skinlib.fair(np.vstack([b0[:1],fr,[[634,724,875]]]),130);re=skinlib.fair(np.vstack([b0[1:],re,[[634,744,872]]]),130)
base=skinlib.project(skinlib.dens(b0))[0];tp=np.array([fr[-1],re[-1]])
# regular grid 5 x 2 between the two edges
nr=8;at=lambda C,f:skinlib.dens(C,1.)[int(f*(len(skinlib.dens(C,1.))-1))]
f_=np.array([0,.07,.15,.26,.42,.6,.8,1]);G=np.array([[at(fr,f)*(1-t)+at(re,f)*t for t in (0,.5,1)] for f in f_]);G[0]=[b0[0],b0.mean(0),b0[1]]
b=dict(name='door_bar',P=G.reshape(-1,3).tolist(),F=[[3*i+j,3*i+j+1,3*i+j+4,3*i+j+3] for i in range(nr-1) for j in range(2)],crease=[],crease_tag=[],crease_s=[],corners=[0,2,21,23],pins=[0,2,21,23],pin_xyz=G.reshape(-1,3)[[0,2,21,23]].tolist())
sel=(V[:,2]>629)&(V[:,1]>560)&(V[:,0]>620)&(N[:,0]>.2)
b,X,Q,T,fo,st,lo=fit(b,V[sel],N[sel],W[sel],[fr,re,base,tp],lam=2e5,hold=6,dmax=(20,8,5,2.8),nrm=.85,bmax=20)
# the mesh face is flat across, so rule it between the two fitted edges
_p=np.array(b['P']).reshape(nr,3,3);_p[:,1]=(_p[:,0]+_p[:,2])/2;b['P']=_p.reshape(-1,3).tolist()
_x=viz.limit(b,3)[0];_d=trimesh.proximity.closest_point(m,np.asarray(_x))[1];_z=np.asarray(_x)[:,2]
print('ruled bar surface->mesh p50 p90 p99 max',np.percentile(_d,[50,90,99,100]).round(2),'above z640',np.percentile(_d[_z>640],[50,99,100]).round(2),'worst at',np.asarray(_x)[_d.argmax()].round(0))
n=np.cross(np.array(b['P'])[4]-np.array(b['P'])[0],np.array(b['P'])[3]-np.array(b['P'])[1]);print('bar normal x',n[0])
if n[0]<0: b['F']=[q[::-1] for q in b['F']]
# ---- cap plate on top (L-shaped, 5 quads)
C=np.array([[581,690,877],[580,709,875],[579,728,873],[599,691,878],[600,711,876],[598,729,874],[606,693,878],[620,716,876],[634,724,875],[600,744,871],[634,744,872]],float)
p=dict(name='door_cap',P=C.tolist(),F=[[0,3,4,1],[1,4,5,2],[3,6,7,4],[4,7,8,5],[5,8,10,9]],crease=[],crease_tag=[],crease_s=[],corners=[0,2,5,6,8,9,10],pins=[0,2,5,6,8,9,10],pin_xyz=C[[0,2,5,6,8,9,10]].tolist())
P_=np.array(p['P']);
if np.cross(P_[4]-P_[0],P_[1]-P_[3])[2]<0: p['F']=[q[::-1] for q in p['F']]
def join(cs,name):
    o=0;r=dict(name=name,P=[],F=[],crease=[],crease_tag=[],crease_s=[],corners=[],pins=[],pin_xyz=[])
    for c in cs:
        r['P']+=c['P'];r['F']+=[[v+o for v in q] for q in c['F']];r['crease']+=[[v+o for v in e] for e in c['crease']]
        for k in ('crease_tag','crease_s','pin_xyz'): r[k]+=c[k]
        for k in ('corners','pins'): r[k]+=[v+o for v in c[k]]
        o+=len(c['P'])
    return r
s=json.load(open('door_sail.json')) if 0 else s
f=join([s,b,p],'miura_p400_door_left_frame');json.dump(f,open('door_frame.json','w'));print('frame',len(f['F']),'quads poles',poles(f))

import skcache,skinlib as sk
from cagelook import cagelines
from PIL import Image
S=sk.skin(3);ims=[]
X,T,fo,Q=viz.limit(f,4)
k=S.triangles_center;kk=(k[:,1]>-500)&(k[:,1]<760)&(k[:,2]<np.where(k[:,1]>600,640,700))&(k[:,0]>700);TS=S.faces[kk]
for e,t,f_ in (((2200,-900,1600),(700,600,740),12),((2300,1900,1100),(720,640,740),12)):
    for md in ('shade','zebra'): ims.append(viz.render([(X,T),(np.array(S.vertices),TS)],viz.cam(e,t,f_,1000,700),mode=md,cols=[(.9,.5,.1),(.6,.7,.85)],lines=[(bl,(255,0,0))]+(cagelines(f) if md=='shade' else [])))
I=Image.new('RGB',(2000,1400));[I.paste(i,(1000*(k%2),700*(k//2))) for k,i in enumerate(ims)];I.save('../img/sec_door.png')
