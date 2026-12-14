import numpy as np, scipy.sparse as sp
from scipy.interpolate import BSpline
from scipy.sparse.linalg import spsolve
def clamped(breaks, k=3):
    b=np.asarray(breaks,float); return np.r_[[b[0]]*k, b, [b[-1]]*k]
def dmat(t,k,x):
    x=np.clip(x,t[k],t[-k-1]-1e-9)
    return BSpline.design_matrix(x,t,k).tocsr()
class HF:
    """Tensor B-spline height field Y=f(X,Z) fitted by penalised least squares (P-spline)."""
    def __init__(s,tx,tz,k=3): s.tx,s.tz,s.k=tx,tz,k; s.nx=len(tx)-k-1; s.nz=len(tz)-k-1
    def basis(s,x,z):
        Bx=dmat(s.tx,s.k,x); Bz=dmat(s.tz,s.k,z)
        # row-wise kronecker
        Bx=Bx.tocoo(); Bz=Bz.tocsr()
        rows=[];cols=[];vals=[]
        Bxc=Bx.tocsr()
        n=len(x)
        A=sp.lil_matrix((n,s.nx*s.nz))
        ix=[Bxc.indices[Bxc.indptr[i]:Bxc.indptr[i+1]] for i in range(n)]
        R=[];C=[];D=[]
        for i in range(n):
            xi=Bxc.indices[Bxc.indptr[i]:Bxc.indptr[i+1]]; xv=Bxc.data[Bxc.indptr[i]:Bxc.indptr[i+1]]
            zi=Bz.indices[Bz.indptr[i]:Bz.indptr[i+1]]; zv=Bz.data[Bz.indptr[i]:Bz.indptr[i+1]]
            c=(xi[:,None]*s.nz+zi[None,:]).ravel(); v=(xv[:,None]*zv[None,:]).ravel()
            R.append(np.full(len(c),i));C.append(c);D.append(v)
        return sp.csr_matrix((np.concatenate(D),(np.concatenate(R),np.concatenate(C))),shape=(n,s.nx*s.nz))
    def penalty(s):
        def D2(n):
            return sp.diags([1,-2,1],[0,1,2],shape=(n-2,n))
        Ix=sp.identity(s.nx);Iz=sp.identity(s.nz)
        Px=sp.kron(D2(s.nx),Iz); Pz=sp.kron(Ix,D2(s.nz))
        # mixed term
        def D1(n): return sp.diags([-1,1],[0,1],shape=(n-1,n))
        Pxz=sp.kron(D1(s.nx),D1(s.nz))
        return Px,Pz,Pxz
    def fit(s,x,z,y,w=None,lam=1.0,sym=True,pen_scale=None):
        A=s.basis(x,z); w=np.ones(len(x)) if w is None else w
        W=sp.diags(w)
        Px,Pz,Pxz=s.penalty()
        if isinstance(pen_scale,tuple):   # directional: (scale for d2/dx2, d2/dz2, d2/dxdz) rows
            px_,pz_,pxz_=[np.asarray(a,float) for a in pen_scale]
            Px=sp.diags(np.sqrt(px_[1:-1,:].ravel()))@Px; Pz=sp.diags(np.sqrt(pz_[:,1:-1].ravel()))@Pz; Pxz=sp.diags(np.sqrt(pxz_[:-1,:-1].ravel()))@Pxz
            pen_scale=None
        if pen_scale is not None:
            ps=np.asarray(pen_scale,float).copy()
            if getattr(s,'spacing_norm',False):  # curvature ~ d2c/h^2, integral weight h -> (h_ref/h)^3
                gx,gz=s.greville(); hx=np.gradient(gx); hz=np.gradient(gz)
                href=np.median(hx); ps*=np.clip((href/hx)[:,None],1,None)**3*np.ones_like(ps)
            sx=ps[1:-1,:].ravel(); sz=ps[:,1:-1].ravel(); sxz=ps[:-1,:-1].ravel()
            Px=sp.diags(np.sqrt(sx))@Px; Pz=sp.diags(np.sqrt(sz))@Pz; Pxz=sp.diags(np.sqrt(sxz))@Pxz
        M=A.T@W@A + lam*(Px.T@Px+Pz.T@Pz+2*Pxz.T@Pxz)
        b=A.T@(w*y)
        if sym:  # enforce c[0,j]==c[1,j]  -> f_x(0,z)=0
            T=sp.lil_matrix((s.nx*s.nz,(s.nx-1)*s.nz))
            for i in range(s.nx):
                ii=max(i-1,0)
                for j in range(s.nz): T[i*s.nz+j, ii*s.nz+j]=1
            T=T.tocsr(); c=T@spsolve((T.T@M@T).tocsc(),T.T@b)
        else: c=spsolve(M.tocsc(),b)
        s.C=c.reshape(s.nx,s.nz); return s
    def ev(s,x,z): return s.basis(x,z)@s.C.ravel()
    def greville(s):
        k=s.k; return np.array([s.tx[i+1:i+k+1].mean() for i in range(s.nx)]),np.array([s.tz[j+1:j+k+1].mean() for j in range(s.nz)])
