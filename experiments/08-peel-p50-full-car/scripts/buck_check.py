"""Assemble the cut parts in 3D: do the slots fit, and does every rib stay inside the target surface?"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from buck import *
from clash import *
import colorsys
B=pickle.load(open(W+'/buck.pkl','rb'));A=B['ribs'];o,R=B['o'],B['R'];TB=TH
def solid(k,v):
    from shapely.geometry.polygon import orient
    cs=[]
    for q in (v['g'].geoms if hasattr(v['g'],'geoms') else [v['g']]):
        q=orient(q);cs+=[np.array(q.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in q.interiors]
    s=M.Manifold.extrude(M.CrossSection([c.tolist() for c in cs]),TH);f=1 if k[0]=='U' else -1;c=v['c']
    if v['axis']==1:T=np.array([[1,0,0,0],[0,0,-1,c+TH/2],[0,f*1.,0,0]]) if f>0 else np.array([[1,0,0,0],[0,0,1,c-TH/2],[0,-1.,0,0]])
    elif v['axis']==0:T=np.array([[0,0,1,c-TH/2],[1,0,0,0],[0,1.,0,0]]) if f>0 else np.array([[0,0,-1,c+TH/2],[1,0,0,0],[0,-1.,0,0]])
    else:T=np.array([[1,0,0,0],[0,1,0,0],[0,0,1,-TH if f>0 else 0]],float)
    return s.transform(T.tolist())
S_={k:solid(k,v) for k,v in A.items()};print('volumes ok',all(s.volume()>0 for s in S_.values()))
K=sorted(S_);w=0
for i,a in enumerate(K):
    for b in K[i+1:]:
        if a[0]==b[0]:
            v=(S_[a]^S_[b]).volume();w=max(w,v)
            if v>20:print('overlap',a,b,round(v),np.round((S_[a]^S_[b]).bounding_box()).tolist())
print('worst overlap mm3',round(w,1));pickle.dump({k:(np.asarray(s.to_mesh().vert_properties)[:,:3]@R+o,np.asarray(s.to_mesh().tri_verts)) for k,s in S_.items()},open(W+'/buck3d.pkl','wb'))
from rq import *
D=pickle.load(open(W+'/buck3d.pkl','rb'));ims=[]
for g in('U','L'):
    s=Scene((1000,850));[s.add(v,f,(.85,.68,.45) if k[1]=='S' else (.72,.5,.3) if k[1]=='X' else (.6,.6,.6)) for k,(v,f) in D.items() if k[0]==g];ims+=[s.shot((1,-1.1,.8 if g=='U' else -.8),up=(0,0,1 if g=='U' else -1),zoom=1.3)]
sheet(ims,2,W+'/buck3d.png')
sk=trimesh.load(W+'/parts/body_upper_moulding.stl')
