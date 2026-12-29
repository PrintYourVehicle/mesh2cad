from src import *
import pickle,sys
sh,c=pickle.load(open('seat.pkl','rb'))
def lim(q,l=4):X,T,*_=limit(q,l);return X,T
def rep(sh,c,say=''):
    X,T=lim(c);Y,U=lim(sh);s=igl.signed_distance(X,Y,U.astype(np.int64))[0];i=s<-.3;print(say,'pad in shell pts',i.sum(),'max',-s.min(),X[s.argmin()].round(0))
    if i.any():print('  y ranges',np.histogram(X[i][:,1],bins=[-250,-150,0,200,400,480,560])[0].tolist(),'x',X[i][:,0].min().round()-376,X[i][:,0].max().round()-376)
    return s,X
rep(sh,c)
I=pickle.load(open('skin.pkl','rb'))[1];nr=3+len(I['gid']);rim=len(sh.P)-5*nr;print('floor rows',nr,'first floor index',rim,np.array(sh.P)[rim:].reshape(nr,5,3)[:,2,1:].round(0).tolist());P0=np.array(sh.P);assert len(P0)==444
for it in range(34):
    X,T=lim(c,3);d=sh.json();Y,U,Tm,*_=limit(sh,3);U0=U
    s,fi,cp=igl.signed_distance(X,Y,U.astype(np.int64))[:3];i=np.where(s<-.1)[0]
    if not len(i):break
    n=trimesh.Trimesh(X,T,process=False).vertex_normals[i]          # outward from the pad
    keep=(Tm.tocsr()[:, rim:].sum(1).A1 if hasattr(Tm.tocsr()[:, rim:].sum(1),'A1') else np.asarray(Tm.tocsr()[:,rim:].sum(1)).ravel())
    # nearest floor surface point of each penetrating pad point, moved out along the pad normal
    J=U[np.asarray(fi).ravel()[i]][:,0];ok=keep[J]>.5;J=J[ok];g=n[ok]*(-s[i][ok]+.5)[:,None]
    A=Tm.tocsr()[J][:,rim:];w=.35;D=spsolve((A.T@A+w*sp.identity(A.shape[1])).tocsc(),A.T@g)
    ln=np.linalg.norm(D,axis=1,keepdims=True);D*=np.minimum(1,3/np.maximum(ln,1e-9));P_=np.array(sh.P);P_[rim:]+=D;Q=P_.copy()
    M=P_[rim:].copy();M[:,0]=2*CX-M[:,0];j=cKDTree(P_[rim:]).query(M)[1];M=P_[rim:][j].copy();M[:,0]=2*CX-M[:,0];P_[rim:]=(P_[rim:]+M)/2;sh.P=P_.tolist()
s,X=rep(sh,c,'after');print('moved max',np.linalg.norm(np.array(sh.P)-P0,axis=1).max(),'outer points moved',np.abs(np.array(sh.P)[:rim]-P0[:rim]).max(),'self',selfx(*lim(sh)))
pickle.dump((sh,c),open('seat2.pkl','wb'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
f,ax=plt.subplots(1,3,figsize=(27,9))
for q,co in((sh,'C0'),(c,'C1')):
    m=trimesh.Trimesh(*lim(q),process=False)
    for a,x in zip(ax,(1,120,155)):
        for g in section(m,(CX+x,0,0),(1,0,0)):a.plot(g[:,1],g[:,2],c=co,lw=1)
        a.set_aspect('equal')
f.tight_layout();f.savefig('s4.png',dpi=70)
