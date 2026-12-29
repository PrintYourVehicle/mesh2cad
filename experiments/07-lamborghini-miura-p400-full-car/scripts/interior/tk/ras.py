"""Small software renderer (numba z-buffer): shaded / zebra views of triangle meshes with cage lines. ~0.1-0.5 s a view."""
import numpy as np, numba as nb
from PIL import Image, ImageDraw
@nb.njit(cache=True)
def corner_normals(V,F,cosang):
    n=len(F);fn=np.zeros((n,3));cnt=np.zeros(len(V)+1,np.int64)
    for i in range(n):
        fn[i]=np.cross(V[F[i,1]]-V[F[i,0]],V[F[i,2]]-V[F[i,0]])
        for k in range(3):cnt[F[i,k]+1]+=1
    st=np.cumsum(cnt);pos=st.copy();adj=np.zeros(3*n,np.int64)
    for i in range(n):
        for k in range(3):adj[pos[F[i,k]]]=i;pos[F[i,k]]+=1
    ln=np.sqrt((fn**2).sum(1))+1e-30;N=np.zeros((n,3,3))
    for i in range(n):
        for k in range(3):
            v=F[i,k];s=np.zeros(3)
            for j in range(st[v],st[v+1]):
                g=adj[j]
                if (fn[g]*fn[i]).sum()>=cosang*ln[g]*ln[i]:s+=fn[g]
            N[i,k]=s/(np.sqrt((s**2).sum())+1e-30)
    return N
@nb.njit(cache=True)
def raster(S,N,C,W,H,Z,NB,CB):
    # S: tris x3x(x,y,z) screen, larger z = nearer
    for i in range(len(S)):
        x0,y0,z0=S[i,0];x1,y1,z1=S[i,1];x2,y2,z2=S[i,2]
        d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(d)<1e-9:continue
        a=max(0,int(np.ceil(min(x0,x1,x2))));b=min(W-1,int(max(x0,x1,x2)));c=max(0,int(np.ceil(min(y0,y1,y2))));e=min(H-1,int(max(y0,y1,y2)))
        for y in range(c,e+1):
            for x in range(a,b+1):
                u=((x1-x)*(y2-y)-(x2-x)*(y1-y))/d;v=((x2-x)*(y0-y)-(x0-x)*(y2-y))/d;w=1-u-v
                if u<-1e-9 or v<-1e-9 or w<-1e-9:continue
                z=u*z0+v*z1+w*z2
                if z>Z[y,x]:
                    Z[y,x]=z;NB[y,x]=u*N[i,0]+v*N[i,1]+w*N[i,2];CB[y,x]=C[i]
def render(meshes,d,size=(700,560),center=None,scale=None,up=(0,0,1),mode='shade',lines=(),angle=30,ss=2,two_sided_tint=False,crop=None):
    """meshes: [(V,F,rgb)], d: direction from the object TO the camera (orthographic). lines: [(polyline Nx3, rgb, width)].
    crop=(center xyz, width mm) for close-ups. mode 'shade'|'zebra'. Back faces are drawn darker/bluish when two_sided_tint."""
    d=np.array(d,float);d/=np.linalg.norm(d);up=np.array(up,float)
    if abs(d@up)>.98:up=np.array([0,-1.,0])
    r=np.cross(up,d);r/=np.linalg.norm(r);u=np.cross(d,r);B=np.stack([r,u,d])
    W,H=size[0]*ss,size[1]*ss;A=np.vstack([m[0][np.unique(m[1])] for m in meshes])@B.T
    if crop is not None:center=np.array(crop[0])@B.T;scale=W/crop[1]
    else:
        c=(A.min(0)+A.max(0))/2;center=c if center is None else np.array(center)@B.T;e=np.ptp(A,0);scale=scale*ss if scale else .94*min(W/max(e[0],1e-6),H/max(e[1],1e-6))
    Z=np.full((H,W),-1e30);NB=np.zeros((H,W,3));CB=np.zeros((H,W,3))
    tos=lambda X:np.stack([W/2+(X@r-center[0])*scale,H/2-(X@u-center[1])*scale,X@d],-1)
    for V,F,col in meshes:
        V=np.asarray(V,float);F=np.asarray(F,np.int64);N=corner_normals(V,F,np.cos(np.radians(angle)))
        raster(tos(V)[F],N,np.tile(np.array(col,float),(len(F),1)),W,H,Z,NB,CB)
    hit=Z>-1e29;n=NB/(np.linalg.norm(NB,axis=2,keepdims=True)+1e-9);nd=n@d;back=nd<0;n=np.where(back[...,None],-n,n);nd=abs(nd)
    if mode=='zebra':
        R=2*nd[...,None]*n-d;t=np.arctan2(R@u,R@d+1.0)*1.0;s=np.sin(t*26);k=np.clip(s*4+.5,0,1);I=(.08+.87*k)[...,None]*np.ones(3)
    else:
        L=(-.45*r+.75*u+.65*d);L/=np.linalg.norm(L);h=L+d;h/=np.linalg.norm(h)
        I=CB*(.28+.62*np.clip(n@L,0,1)+.18*nd)[...,None]+(.22*np.clip(n@h,0,1)**40)[...,None]
        if two_sided_tint:I=np.where(back[...,None],I*[.45,.55,.9],I)
    I=np.where(hit[...,None],I,.93);img=Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8))
    if lines:
        q=ImageDraw.Draw(img);eps=1.2/scale*3+.15
        for P,col,w in lines:
            P=np.asarray(P,float);s=tos(P)
            for a,b in zip(s[:-1],s[1:]):
                m=(a+b)/2;x,y=int(m[0]),int(m[1])
                if 0<=x<W and 0<=y<H and m[2]>=Z[y,x]-max(eps,.6):q.line([a[0],a[1],b[0],b[1]],fill=tuple(int(255*c) for c in col),width=int(w*ss))
    return img.resize(size,Image.LANCZOS)
def tile(rows,labels=None,gap=6):
    w=max(sum(i.width+gap for i in r) for r in rows);h=sum(max(i.height for i in r)+gap for r in rows);O=Image.new('RGB',(w,h),'white');y=0;q=ImageDraw.Draw(O)
    for k,r in enumerate(rows):
        x=0
        for i in r:O.paste(i,(x,y));x+=i.width+gap
        if labels:q.text((6,y+4),labels[k],fill=(200,0,0))
        y+=max(i.height for i in r)+gap
    return O
