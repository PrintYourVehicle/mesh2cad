"""Rendering for checks: perspective z-buffer, zebra / shaded / isophote, cage lines."""
import numpy as np, ctypes, os, sys, json
from PIL import Image
sys.path.insert(0,os.environ.get('M2C_SKILL','../../../skills/mesh-to-subd-nurbs/scripts'))
_l=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'zcore.so'))
def vnormals(X,T):
    n=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); N=np.zeros_like(X)
    for k in range(3): 
        for j in range(3): N[:,j]+=np.bincount(T[:,k],n[:,j],len(X))
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
def split_normals(X,T,deg=8):
    """corner normals (nt,3,3): averaged over the fan of faces within deg of this face, so real creases stay hard"""
    fn=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); a=np.linalg.norm(fn,axis=1); u=fn/np.maximum(a,1e-12)[:,None]
    import scipy.sparse as sp
    nt=len(T); I=sp.csr_matrix((np.ones(3*nt),(np.repeat(np.arange(nt),3),T.ravel())),shape=(nt,len(X))).tocsc()
    out=np.zeros((nt,3,3)); c=np.cos(np.radians(deg))
    cnt=np.diff(I.indptr); rows=np.repeat(np.arange(3*nt),cnt[T.ravel()])
    st=I.indptr[T.ravel()]; off=np.arange(len(rows))-np.repeat(np.r_[0,np.cumsum(cnt[T.ravel()])[:-1]],cnt[T.ravel()])
    f=I.indices[np.repeat(st,cnt[T.ravel()])+off]; g=rows//3; ok=np.einsum('ij,ij->i',u[f],u[g])>c
    flat=np.zeros((3*nt,3))
    for j in range(3): flat[:,j]=np.bincount(rows[ok],fn[f[ok],j],3*nt)
    flat/=np.maximum(np.linalg.norm(flat,axis=1),1e-12)[:,None]; return flat.reshape(nt,3,3)
def cam(eye,tgt,fov,W,H,up=(0,0,1)):
    eye=np.array(eye,float);f=np.array(tgt,float)-eye;f/=np.linalg.norm(f);r=np.cross(f,up);r/=np.linalg.norm(r);u=np.cross(r,f)
    return eye,f,r,u,(H/2)/np.tan(np.radians(fov/2)),W,H
def proj(P,c):
    e,f,r,u,F,W,H=c;q=P-e;z=q@f;return np.c_[W/2+F*(q@r)/z,H/2-F*(q@u)/z,z]
def render(parts,c,mode='zebra',lines=None,stripes=14,ss=2,axis=(0,0,1.),out=None,cols=None):
    """parts: list of (X,T[,corner normals]); lines: list of (polyline Nx3, rgb)"""
    e,f,r,u,F,W,H=c; W2,H2=W*ss,H*ss; c2=(e,f,r,u,F*ss,W2,H2)
    X=[];T=[];N=[];K=[];o=0
    for i,p in enumerate(parts):
        X.append(p[0]);T.append(p[1]+o);o+=len(p[0]);N.append(p[2] if len(p)>2 else split_normals(p[0],p[1]));K.append(np.full(len(p[1]),i))
    X=np.vstack(X);T=np.vstack(T).astype(np.int32);N=np.vstack(N);K=np.concatenate(K)
    S=np.ascontiguousarray(proj(X,c2)); idb=np.full(W2*H2,-1,np.int32);b=np.zeros((W2*H2,2),np.float32);z=np.full(W2*H2,1e30,np.float32)
    P=ctypes.c_void_p;T=np.ascontiguousarray(T)
    _l.zb(len(T),T.ctypes.data_as(P),S.ctypes.data_as(P),W2,H2,idb.ctypes.data_as(P),b.ctypes.data_as(P),z.ctypes.data_as(P))
    m=np.where(idb>=0)[0];t=idb[m];w=np.c_[b[m],1-b[m].sum(1)]
    n=np.einsum('ij,ijk->ik',w,N[t]);n/=np.linalg.norm(n,axis=1)[:,None];pw=np.einsum('ij,ijk->ik',w,X[T[t]])
    v=pw-e;v/=np.linalg.norm(v,axis=1)[:,None];back=np.einsum('ij,ij->i',n,v)>0;n[back]*=-1
    img=np.full((W2*H2,3),40,np.uint8)
    if mode=='zebra':
        rf=v-2*np.einsum('ij,ij->i',v,n)[:,None]*n; a=np.array(axis);a=a/np.linalg.norm(a)
        s=np.degrees(np.arcsin(np.clip(rf@a,-1,1)))/180*stripes; k=np.where(np.floor(s)%2==0,.95,.08); col=np.repeat(k[:,None],3,1)
        col*=(.75+.25*np.abs(np.einsum('ij,ij->i',n,v)))[:,None]
    else:
        L=np.array([.3,-.5,.8]);L/=np.linalg.norm(L);h=L-v;h/=np.linalg.norm(h,axis=1)[:,None]
        d=np.clip(n@L,0,1);sp_=np.clip(np.einsum('ij,ij->i',n,h),0,1)**60
        base=np.array(cols)[K[t]] if cols is not None else np.array([[.85,.42,.1]]); col=base*(.25+.7*d)[:,None]+.45*sp_[:,None]
    col[back]*=.35; img[m]=np.clip(col*255,0,255).astype(np.uint8); img=img.reshape(H2,W2,3)
    if lines:
        Z=z.reshape(H2,W2)
        for Lp,rgb in lines:
            q=np.asarray(Lp,float);d=[];
            for a_,b_ in zip(q[:-1],q[1:]):
                pa,pb=proj(a_[None],c2)[0],proj(b_[None],c2)[0];k=int(max(abs(pa[:2]-pb[:2])))+2;tt=np.linspace(0,1,k)[:,None];d.append(pa+(pb-pa)*tt)
            d=np.vstack(d);x=d[:,0].astype(int);y=d[:,1].astype(int);ok=(x>=1)&(x<W2-1)&(y>=1)&(y<H2-1);x,y,zz=x[ok],y[ok],d[ok,2]
            vis=zz<Z[y,x]+4;x,y=x[vis],y[vis]
            for dx in(0,1):
                for dy in(0,1): img[y+dy,x+dx]=rgb
    im=Image.fromarray(img).resize((W,H),Image.BOX if ss==2 else Image.LANCZOS)
    if out: im.save(out)
    return im
def limit(cage,level=4):
    import cc,ccpoly
    from fit_subd_cage import limit_operator,_cs
    c=json.load(open(cage)) if isinstance(cage,str) else cage
    T,Q,C,fo=limit_operator(len(c['P']),c['F'],c['crease'],c['corners'],level,_cs(c)); X=T@np.array(c['P'],float)
    return X,np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]),np.r_[fo,fo],Q
def patch_lines(X,Q,fo2,rgb=(230,40,40)):
    fo=fo2[:len(Q)];E=np.vstack([Q[:,[i,(i+1)%4]] for i in range(4)]);f=np.tile(fo,4);k=np.sort(E,1);o=np.lexsort((k[:,1],k[:,0]));k,f,=k[o],f[o]
    same=(k[1:]==k[:-1]).all(1);d=np.where(same&(f[1:]!=f[:-1]))[0];return [(X[k[i]],rgb) for i in d]
CAMS=dict(rbot=((1500,4200,-300),(350,1950,150),22),rin=((0,3900,2300),(0,1500,600),28),corner=((2300,-3900,900),(640,-1960,340),8),dtop=((2400,200,1700),(760,600,640),9),low=((900,-4200,350),(250,-1950,230),16),hl=((1700,-3500,1300),(600,-1800,420),16),hood=((0,-3600,2300),(0,-1500,480),22),gap=((3600,-900,1100),(780,-450,430),15),gapr=((3600,1200,1300),(760,800,560),17),tail=((2600,4300,900),(560,1950,380),16),nose=((1500,-4300,1500),(300,-1450,400),24),fq=((4200,-4600,1700),(300,-250,450),30),side=((7500,-0,900),(0,0,430),27),rq=((3200,4800,1900),(300,1000,450),26),top=((0,-1,8500),(0,0,0),34),wing=((3600,-3000,1300),(700,-1300,400),24))
def camera(n,W=1200,H=800):
    e,t,f=CAMS[n];return cam(e,t,f,W,H,(0,-1,0) if n=='top' else (0,0,1))
