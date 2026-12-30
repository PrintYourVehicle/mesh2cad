"""Fit the skin cage: symmetric for everything above the belt, then left and right on their own below it."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)));sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../../../skills/mesh-to-subd-nurbs/scripts'))
from common import *
import json,fair_fit
def beltz(y):return 365+(y+635)/1330*47.
def clean(m,below=False,bulge=False):
    v=m.vertices;n=m.vertex_normals;x,y,z=v.T;ax=abs(x);d=z-beltz(y)
    bad=(abs(d)<26)|((ax<82)&(y<-560)&(z>480)&(z<700)&(n[:,1]<-.2))|((ax>285)&(ax<385)&(y>610)&(z>585)&(z<770))
    bad|=(z<232)&(ax<255)|((ax<125)&(y>600)&(z<400))                 # foot pan, floor ribs, rear pocket
    bad|=(d<0)&(y<-300)&(ax>290)                                     # wheel arches
    bad|=(z<300)&(ax<285)&(y>-585)&(y<590)                            # flat floor: the plain first cage is the target
    bad|=(x>240)&(y>330)&(z<262)                        # bulge on the left rear is its own body, see body.py
    keep=~bad;m=m.copy();m.update_faces(keep[m.faces].all(1));m.remove_unreferenced_vertices();return m
b,h,d=[obj(k) for k in BODY]
def glass(k):                                                       # window panes, pushed out to the body surface: they fill the holes of the target
    m=obj(k);m=max(m.split(only_watertight=False),key=lambda q:q.area);n=m.vertex_normals.mean(0);n/=np.linalg.norm(n);c=m.vertices.mean(0)
    if n@(c-[0,150,900])<0:m.invert();n=-n
    v=b.vertices;vn=b.vertex_normals;from scipy.spatial import cKDTree
    e=m.edges_sorted;u,ct=np.unique(e,axis=0,return_counts=True);bd=m.vertices[np.unique(u[ct==1])]
    dd,ii=cKDTree(bd).query(v);k_=(dd>14)&(dd<45)&(vn@n>.97);off=np.median((v[k_]-bd[ii[k_]])@n) if k_.sum()>5 else 4.
    print(k,'pane to skin %.1f mm (%d)'%(off,k_.sum()));m.vertices=m.vertices+n*off;return m
def write(bulge,tag):
    fs=[]
    for i,k in enumerate(('glassF_a_LODS0 gls_windsheild','glassRF_a_LODS0 gls_windsheild','glassR_a_LODS0 gls_windsheild')):
        q=glass(k);
        for _ in range(1):q=q.subdivide()
        if 'RF' in k:                                               # same pane mirrored for the door side
            r=q.copy();r.vertices=r.vertices*[-1,1,1];r.invert();q=trimesh.util.concatenate([q,r])
        f=f'{W}/tgt_{tag}g{i}.obj';q.export(f,include_normals=False);fs.append(f)
    c0=json.load(open(W+'/skin0.json'));P0=np.array(c0['P']);rw={i for r in('l1','l2','l3','l4','l5') for i in c0['rows'][r]}      # wheel arches: no metal there in the model, so the first cage is the target; it is cut away later
    q=np.array([f for f in c0['F'] if set(f)<=rw and P0[f][:,1].mean()<-300 and abs(P0[f][:,0].mean())>330]+[f for f in c0['F'] if abs(P0[f][:,0].mean())<285 and -590<P0[f][:,1].mean()<590 and P0[f][:,2].mean()<290]);v=trimesh.Trimesh(P0,np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]),process=False);v.remove_unreferenced_vertices();v=v.subdivide();f=f'{W}/tgt_{tag}v.obj';v.export(f,include_normals=False);fs.append(f)
    for i,m in enumerate((b,h,d)):
        if i==2:k=m.vertices[:,2]<700;m=m.copy();m.update_faces(k[m.faces].all(1));m.remove_unreferenced_vertices()
        q=clean(m,bulge=bulge);f=f'{W}/tgt_{tag}{i}.obj';q.export(f,include_normals=False);fs.append(f)
    return fs
if __name__=='__main__':
    c=json.load(open(W+'/skin0.json'));keep=c['keep']
    zones=[dict(min=[-600,-700,100],max=[600,-280,300],lam=8),dict(min=[-110,-700,420],max=[110,-560,660],lam=25),dict(min=[-400,-330,740],max=[400,700,1090],lam=12)]
    P,X,T,Q=fair_fit.fit(c,write(False,'a'),lam=float(sys.argv[1]) if len(sys.argv)>1 else .03,iters=7,mirror_x=0.,margin=14.,keep=keep,zones=zones)
    c['P']=P.tolist();json.dump(c,open(W+'/skin1.json','w'));np.savez(W+'/skin1.npz',X=X,T=T,Q=Q)
    P1=P.copy();low=[i for r in('l8','l7','l6','l5','l4','l3','l2') for i in c['rows'][r]]
    P,X,T,Q=fair_fit.fit(c,write(True,'b'),lam=.03,iters=6,margin=10.,keep=keep,zones=zones)
    w=np.zeros(len(P));w[low]=1;w[c['rows']['l1']]=0
    P=P1*(1-w[:,None])+P*w[:,None]
    c['P']=P.tolist();json.dump(c,open(W+'/skin2.json','w'))
    T_,_,_,_=fair_fit.limit_operator(len(P),c['F'],[],[],3,None);np.savez(W+'/skin2.npz',X=T_@P,T=T,Q=Q)
