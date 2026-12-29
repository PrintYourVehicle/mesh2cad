from geo import *
import sys
ZC=554.
def smooth(u):u=np.clip(u,0,1);return u*u*(3-2*u)
class Pod:
    def __init__(s,name,piece,cx,sl,yt):
        s.name=name;s.m=load('gaugePod_a.blkleather_mgl',pieces=[piece]);s.cx0,s.sl,s.yt=cx,sl,yt
        n=s.m.vertex_normals;V=s.m.vertices;x=V[:,0]-s.cx(V[:,1]);z=V[:,2]-ZC;r=np.hypot(x,z);th=np.arctan2(z,x);out=(n[:,0]*x+n[:,2]*z>.5*r)&(V[:,1]<-316)&((V[:,2]>572)|(V[:,1]>-385))
        s.V=V[out];s.th=th[out];s.r=r[out]
        A=s.A(s.th,s.V[:,1]);reg=.03*np.eye(A.shape[1]);reg[:2,:]=0
        s.c=np.linalg.lstsq(np.vstack([A,reg]),np.r_[s.r,np.zeros(len(reg))],rcond=None)[0];e=A@s.c-s.r;print(name,'fit',len(e),np.sqrt((e**2).mean()).round(2),abs(e).max().round(2))
    def cx(s,y):return s.cx0+s.sl*(np.minimum(y,-322)+340)
    def A(s,th,y):
        th,y=np.broadcast_arrays(np.asarray(th,float),np.asarray(y,float));v=(-345-y)/120;S=np.sin(th);w=np.maximum(v,0)
        c=[np.ones_like(v),v,v*v,v**3,S*v,S*w*w,S*w**3]
        for f in(np.cos(2*th),np.sin(3*th),np.cos(4*th)):c+=[f*w*w,f*w**3]
        b=np.maximum(-S,0)**2*smooth((v+.2)/.3);c+=[b,b*v]
        return np.stack(c,-1)
    def R(s,th,y):return s.A(th,y)@s.c
    def P(s,th,y):
        th,y=np.broadcast_arrays(np.asarray(th,float),np.asarray(y,float));r=s.R(th,y);return np.stack([s.cx(y)+r*np.cos(th),y,ZC+r*np.sin(th)],-1)
    def below(s,th,y,d=3.):p=s.P(th,y);return p[...,2]-(base(p.reshape(-1,3)[:,:2]).reshape(np.shape(y))-d)
    def yend(s,th):
        y=np.linspace(-372,-600,460);f=s.below(np.full(460,th),y);i=np.argmax(f<0);return y[i-1]+(y[i]-y[i-1])*f[i-1]/(f[i-1]-f[i])
    def thp(s,y):
        t=np.linspace(0,np.pi/2,300);f=s.below(t,np.full(300,float(y)));i=np.argmax(f>0);a=t[i-1]+(t[i]-t[i-1])*(-f[i-1])/(f[i]-f[i-1])
        t=np.linspace(np.pi,np.pi/2,300);f=s.below(t,np.full(300,float(y)));i=np.argmax(f>0);b=t[i-1]+(t[i]-t[i-1])*(-f[i-1])/(f[i]-f[i-1]);return a,b
    def build(s):
        NT,NB=12,16;a0,b0=s.thp(-371);th=np.r_[np.linspace(a0,b0,NT+1),np.linspace(b0,a0+2*np.pi,NB+1)[1:-1]];n=len(th)
        c=Cage(s.name);f=6/(4+2*np.cos(2*np.pi/n));k=.117
        cx=s.cx(-325.);R0=80.3;RT=lambda t,y:s.R(t,y)
        # lip and tunnel: true circles in the tilted front plane. (r, depth behind the front plane)
        y3=np.array([-314.2-7,-314.2-2.6]);Rm=s.R(np.linspace(0,2*np.pi,24)[:,None],y3[None]).mean(0);print('R',Rm.round(2),[float(s.R(np.array([.6]),np.array([q]))[0].round(2)) for q in(-321,-334,-350,-362,-380,-400,-430,-470)])
        prof=[(67.6,33),(68.3,24),(69.2,14),(70,6.5),(70.6,2.3),(73,.0),(Rm[1]-3.2,.0),(Rm[1]-.35,2.6),(Rm[0],7.5)]
        rows=[];X=[]
        for r,d in prof:
            tilt=k*(1-smooth((d-10)/22)) ;yy=-314.2-d;q=1. if r>79 else 0.;X.append([[cx+f*(r+q*(s.R(t,-321.)-Rm[0]))*np.cos(t),yy+tilt*f*r*np.sin(t),ZC+f*(r+q*(s.R(t,-321.)-Rm[0]))*np.sin(t)] for t in th])
        nl=len(X);ys=[-334,-350,-362]
        for y in ys:
            q=[]
            for t in th:
                yy=y
                for _ in range(3):yy=y+k*(1-smooth((-y-322)/40))*s.R(t,yy)*np.sin(t)
                q.append(s.P(t,yy))
            X.append(q)
        end=[]
        for j,t in enumerate(th):
            yy=-371.
            if j>NT:
                for _ in range(4):yy=-369-(ZC+s.R(t,yy)*np.sin(t)-554)*-.075 if np.sin(t)<0 else -369-.0
                yy=yy if np.sin(t)<0 else -369-2*np.sin(t)/np.sin(a0)
            end.append(s.P(t,yy))
        X.append(end);I=c.grid(X,wrap_v=True)
        ye=s.yt;yst=np.array([-371]+list(np.linspace(-371,ye,6)[1:]));T=[list(I[-1][:NT+1])]
        for i,y in enumerate(yst[1:],1):
            a,b=s.thp(y);u=i/5;row=[]
            for j in range(NT+1):
                t=a+(b-a)*j/NT;yl=s.yend(t) if 0<j<NT else y
                row.append(s.P(t,y+(yl-y)*u**3 if i<5 else yl))
            T.append(c.pts(row))
        c.faces(T)
        c.corner([I[-1][0],I[-1][NT]])
        fr=set(I[:nl].ravel().tolist());free=np.array([v for v in range(len(c.P)) if v not in fr])
        Xt=np.array(c.P);L=limit(c,2)[2][:len(Xt)];P=Xt.copy()
        for _ in range(3):P[free]+=(Xt-L@P)[free]
        c.P=P.tolist();c.orient(None)
        q=np.array(c.P)[c.F[6*n]] ;nr=np.cross(q[2]-q[0],q[3]-q[1])
        # outward: lip top faces look away from the axis
        i=[i for i,f_ in enumerate(c.F) if set(f_)&set(I[nl+1].tolist())][3];q=np.array(c.P)[c.F[i]];nr=np.cross(q[2]-q[0],q[3]-q[1]);o=q.mean(0)-[s.cx(-350.),q[:,1].mean(),ZC]
        if nr@o<0:c.F=[g[::-1] for g in c.F]
        return c
PODS=lambda:[Pod('gauge pod tacho',0,263.6,-.0433,-500),Pod('gauge pod speedo',1,490.1,.045,-462)]
def tgt(p):
    m=p.m.copy();c=m.triangles_center;b=base(c[:,:2]);ok=((c[:,2]>b-1)|((c[:,1]>-368)))
    m.update_faces(ok);m.remove_unreferenced_vertices();return m
V3=((-.45,.9,.35),(0,0,1),(.9,.15,.25),(0,1,0))
if __name__=='__main__':
    for p in PODS():
        c=p.build();print(quality(c));t=tgt(p)
        if 'save' in sys.argv:save(c,'dash',target=t,solid=2.5,material='leather',views=V3,notes='Front opening and lip are true circles in the front plane (tilted 6.7 deg as in the game mesh; its lip wanders +-1 mm). The ragged game cut is replaced by an end that finishes 3 mm under the dash pad surface and, below the pad, behind the dash panel.')
        else:X,Tri,*_=limit(c);print('selfx',selfx(X,Tri),deviation(c,t,6000));sheet(c,t,p.name.split()[-1]+'.png',views=V3,size=(560,430))
