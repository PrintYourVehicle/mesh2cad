"""folds inside the plain sheets: limit-surface normals that turn by more than 60 deg between neighbours, and crossings, per sheet"""
import json,sys,numpy as np,secnurbs as Q,trimesh
for s in sys.argv[2:]:
    c=Q.fix(json.load(open(f'{sys.argv[1]}/{s}.json')));NT=Q.nets(c);o=[]
    for W in NT:
        F=Q.face(W);d=F.dom;n=max(8,4*(F.C.shape[0]-3)),max(8,4*(F.C.shape[1]-3));u,v=np.meshgrid(np.linspace(d[0]+.01,d[1]-.01,n[0]),np.linspace(d[2]+.01,d[3]-.01,n[1]),indexing='ij');uv=np.c_[u.ravel(),v.ravel()];N=F.normal(uv).reshape(*n,3);X=F.ev(uv).reshape(*n,3);med=N.mean((0,1));
        for a in (N[1:]*N[:-1],):
            k=np.argwhere(a.sum(-1)<.3);o+=[X[i,j].round().tolist() for i,j in k]
        a=(N[:,1:]*N[:,:-1]).sum(-1);o+=[X[i,j].round().tolist() for i,j in np.argwhere(a<.3)]
    print(sys.argv[1],s,'fold spots',len(o),o[:14])
