import geo,numpy as np,trimesh,sys,json
from scipy.interpolate import CubicSpline
o=geo.get();s=o['skin'];P=np.array(s['P']);X=o['skinX'][0];nv=len(P)
print('vertex-first check',np.abs(X[:nv]-P).max(1).max().round(1),np.median(np.linalg.norm(X[:nv]-P,axis=1)).round(2))
L={(a,b):i for a,b,i in s['lines']}
def spl(ids,step=5.):
    p=X[ids];d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return CubicSpline(d,p)(np.arange(0,d[-1],step)) 
def surf(k):
    V=[];F=[];N=[];n=0;T=o[{'game':'game','06':'x6','07':'x7'}[k]]
    for nme,v in T.items():
        if k=='07': a,t=v['X'],v['Tri']
        elif k=='06': a,q=v[0],v[1];t=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]])
        else: a,t=v
        V.append(a);F.append(t+n);n+=len(a)
    return trimesh.Trimesh(np.vstack(V),np.vstack(F),process=False)
def fold(m,C):
    """angle between the surface normals 15-35 mm to either side of the line, largest over a +-15 mm shift of the line"""
    t=np.gradient(C,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]
    n0=ref.face_normals[trimesh.proximity.closest_point(ref,C)[2]];
    from scipy.ndimage import uniform_filter1d
    n0=uniform_filter1d(n0,15,axis=0);n0-=(n0*t).sum(1)[:,None]*t;n0/=np.linalg.norm(n0,axis=1)[:,None];b=np.cross(t,n0)
    of=np.arange(-50,51,2.5);O=(C[:,None]+of[None,:,None]*b[:,None]+60*n0[:,None]).reshape(-1,3);D=np.repeat(-n0,len(of),0)
    loc,ri,ti=m.ray.intersects_location(O,D,multiple_hits=False);N=np.full((len(O),3),np.nan);dd=np.linalg.norm(loc-O[ri],axis=1);ok=dd<110;N[ri[ok]]=m.face_normals[ti[ok]];N=N.reshape(len(C),len(of),3)
    best=np.zeros(len(C))*np.nan
    for c in np.arange(-15,16,2.5):
        A=(of-c>=-35)&(of-c<=-15);B=(of-c>=15)&(of-c<=35);na,nb=N[:,A].mean(1),N[:,B].mean(1);na/=np.linalg.norm(na,axis=1)[:,None];nb/=np.linalg.norm(nb,axis=1)[:,None]
        best=np.fmax(best,np.degrees(np.arccos(np.clip((na*nb).sum(1),-1,1))))
    return best
if __name__=='__main__':
    S={k:surf(k) for k in('game','06','07')};ref=S['07'];out={}
    for nm,key in (('body line b0',('v',0)),('crest c5',('c',5)),('crest c6',('c',6)),('row b1',('v',1))):
        C=spl(L[key],10.);f={k:fold(m,C) for k,m in S.items()};d={k:trimesh.proximity.closest_point(S[k],C)[1] for k in S}
        out[nm]=dict(C=C.tolist(),**{k:v.tolist() for k,v in f.items()});print(nm,len(C))
        for i in range(0,len(C),12): print(C[i].round().astype(int).tolist(),*[f'{k}:{f[k][i]:5.1f}/{d[k][i]:4.1f}' for k in S])
    json.dump(out,open(geo.os.path.expanduser('~/w/fold.json'),'w'))
