"""Vent and chin slot: four fair sides (quadratic) with real corner radii, laid on the skin."""
import numpy as np,skinlib as S
from chains import chains
def rounded(P,uv,r,name,deg=2,n=12):
    """P: outline points (any order), uv: function to 2-D; -> closed curve"""
    Q=uv(P);c=(Q.max(0)+Q.min(0))/2;h=(Q.max(0)-Q.min(0))/2
    q=(Q-c)/h;side=np.where(abs(q[:,0])>abs(q[:,1]),np.where(q[:,0]>0,0,2),np.where(q[:,1]>0,1,3));poly={}
    for s in range(4):
        k=(side==s)&(np.abs(q[:,1 if s in(0,2) else 0])<.93);A=Q[k];a=1 if s in (0,2) else 0
        co=np.polyfit(A[:,a],A[:,1-a],min(deg,len(np.unique(A[:,a].round()))-1))
        for _ in range(3):
            e=np.abs(np.polyval(co,A[:,a])-A[:,1-a]);g=e<max(1.5*np.median(e),1.);co=np.polyfit(A[g,a],A[g,1-a],min(deg,len(np.unique(A[g,a].round()))-1))
        poly[s]=(a,co)
    def pt(s,t): a,co=poly[s];v=np.polyval(co,t);return np.array([v,t]) if a==1 else np.array([t,v])
    def cross(s1,s2):
        x=c+h*np.array([1 if 0 in(s1,s2) else -1,1 if 1 in (s1,s2) else -1.])
        for _ in range(30): sx=s1 if s1 in(0,2) else s2;sy=s2 if sx==s1 else s1;x=np.array([np.polyval(poly[sx][1],x[1]),np.polyval(poly[sy][1],x[0])])
        return x
    C=[cross(0,1),cross(1,2),cross(2,3),cross(3,0)];out=[]
    for i,s in enumerate((1,2,3,0)):             # side s runs from corner i to corner i+1
        a=poly[s][0];A,B=C[i],C[(i+1)%4];t0,t1=A[a],B[a];L=abs(t1-t0);f=r/L;t=np.linspace(t0+(t1-t0)*f,t1-(t1-t0)*f,60);seg=np.array([pt(s,x) for x in t])
        out.append(seg);nxt=(1,2,3,0)[(i+1)%4];b=poly[nxt][0];B2=C[(i+2)%4];u=B[b]+(B2[b]-B[b])*r/abs(B2[b]-B[b]);p0,p2=seg[-1],pt(nxt,u)
        w=np.linspace(0,1,n+2)[1:-1,None];k=.72                                              # curvature-friendly corner (quartic blend, not a plain arc)
        c1=p0+(B-p0)*k;c2=p2+(B-p2)*k;out.append((1-w)**3*p0+3*(1-w)**2*w*c1+3*(1-w)*w**2*c2+w**3*p2)
    return np.vstack(out)
fc=chains('targets/front_clam_sym.obj',22,True,minlen=30)
V=np.vstack([c[0] for c in fc]);k=(V[:,1]>-1715)&(V[:,1]<-1440)&(V[:,0]>8)&(V[:,0]<400)&(V[:,2]>510);W=V[k]
q=rounded(W,lambda P:P[:,:2],16,'vent');Z=np.c_[q,np.full(len(q),540.)]
from mfit import data
import trimesh
m=S.skin(5);loc,i,_=m.ray.intersects_location(np.c_[q,np.full(len(q),900.)],np.repeat([[0,0,-1.]],len(q),0),multiple_hits=False);o=np.argsort(i);S.save('vent',loc[o],True);print('vent',len(o),len(q),q.min(0).round(1),q.max(0).round(1),W.min(0).round(),W.max(0).round())
R=np.array(S.json.load(open('curves/slot_raw.json'))['pts']);C0=[(23,-2006,134),(24,-2037,161),(379,-2011,166),(378,-1982,140)]
A=R[(R[:,0]>45)&(R[:,0]<355)];up=A[:,2]>np.interp(A[:,0],[0,400],[147,153]);sd=[]
for g in (up,~up): B=A[g];sd.append([np.polyfit(B[:,0],B[:,k],2) for k in (1,2)])
f=lambda s,x:np.stack([x]+[np.polyval(c,x) for c in sd[s]],-1);r=9.;x0,x1=23.5,378.5
T=f(0,np.linspace(x0+r,x1-r,120));L=f(1,np.linspace(x1-r,x0+r,120))
def cap(p0,p1,x):                                  # rounded end between the two long sides
    a=f(0 if p0 is T[-1] or p0[2]>p1[2] else 1,np.array([x]))[0];b=f(1 if p0[2]>p1[2] else 0,np.array([x]))[0];e=(b-a)/np.linalg.norm(b-a);m0,m1=a+e*r,b-e*r;w=np.linspace(0,1,14)[:,None];k=.72
    bz=lambda q0,c,q3:(1-w)**3*q0+3*(1-w)**2*w*(q0+(c-q0)*k)+3*(1-w)*w**2*(q3+(c-q3)*k)+w**3*q3
    return np.vstack([bz(p0,a,m0)[1:],np.linspace(m0,m1,8)[1:-1],bz(m1,b,p1)[:-1]])
P=np.vstack([T,cap(T[-1],L[0],x1),L,cap(L[-1],T[0],x0)]);P,_,d=S.project(P);S.save('slot',P,True);print('slot',P.min(0).round(1),P.max(0).round(1),d.max().round(2))
