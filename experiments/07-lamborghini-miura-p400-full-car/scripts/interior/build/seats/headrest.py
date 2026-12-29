from ffit import *
import sys
from zoom import zoom
Hc=np.array([(0,613),(40,613),(70,613),(84,615),(94.5,621.5),(102,633),(110,650),(120,690),(125.8,720),(131.5,757),(135.3,791),(134.6,806),(130.5,817.5),(122,827),(108,833.5),(88,837.2),(45,840),(0,841)],float)
from scipy.interpolate import PchipInterpolator as PI
wz=PI([610,633,650,690,720,757,791,806],[92,102,110,120,125.8,131.5,135.3,136]);zt=PI([0,45,88,108,122],[841,840,837.2,833.5,827])
zs=[634,654.4,671.5,688.7,706,723,740,757.2,774,791.4,814];xs=[-86,-60,-30,0,30,60,86]   # valley rows 1,3,5,7,9
R,C_=len(zs),len(xs);VAL=(1,3,5,7,9)
y0=PI([612,634,654,688,723,757,791,814,830,841],[625,618,613.5,611,609.7,609.2,610.2,613,622,643])
yb=PI([600,626,654,688,710,757,800,820,841],[656,657.5,661,671,680,698.3,714,716.5,717])
bul=lambda i:(2.9 if i in VAL else -.8)     # +y = into the cushion
c=Cage('headrest left')
G=np.array([[(CX+x,y0(z)+5.3*(x/80)**2+(bul(i) if 0<i<R-1 else 0),z+(0 if i<R-1 else 3-3*(x/88)**2)) for x in xs] for i,z in enumerate(zs)]);G[0,:,0]=CX+(G[0,:,0]-CX)*.84;G[0,:,1]-=1.5*(np.array(xs)/86)**2;G[0,:,2]+=2;gid=np.array(c.pts(G)).reshape(R,C_)
peri=[(0,j) for j in range(C_)]+[(i,C_-1) for i in range(1,R)]+[(R-1,j) for j in range(C_-2,-1,-1)]+[(i,0) for i in range(R-2,0,-1)]
def loop(f):       # f(kind, i or x) -> (x>=0,y,z)
    o=[]
    for i,j in peri:
        x=xs[j];s=np.sign(x) if x else 1
        k=('bc' if i==0 else 'tc') if i in(0,R-1) and j in(0,C_-1) else 'b' if i==0 else 't' if i==R-1 else 's'
        p=f(k,i,abs(x));o.append((CX+s*p[0],p[1],p[2]))
    return c.pts(o)
def ring(k,i,x):
    if k=='bc':return 84.5,630,622.5
    if k=='tc':return 119,626,820
    if k=='b':return x*.98,623+3.5*(x/80)**2,618.5
    if k=='t':return x*1.4,623+4*(x*1.4/90)**2,zt(x*1.4)-9.5
    z=zs[i];w=float(wz(z))-10.5;return w,y0(z)+14.2+(bul(i)*.45),z
def outl(k,i,x,t=0):   # outline curve, pushed out by t
    if k=='bc':return 91,0,618.6
    if k=='tc':return 127.2+t*.7,0,822+t*.7
    if k=='b':return x*1.0,0,613-t
    if k=='t':return x*1.48,0,float(zt(x*1.48))+t
    return float(wz(zs[i]))+t,0,zs[i]
def at(y,t):
    def f(k,i,x):p=outl(k,i,x,t);return p[0],y,p[2]
    return f
def back(fr,t,ins):
    def f(k,i,x):
        p=outl(k,i,x,0);z=p[2];yy=float(yb(z));d=yy-648;p=outl(k,i,x,t*min(1,d/50));a,b,q=p
        if k in('s','bc','tc'):a-=ins[0]*(1 if k=='s' else .8)
        if k in('t','tc'):q-=ins[1]+(fr*7 if fr<1 else 4)
        if k in('b','bc'):q+=ins[2]
        if fr==1:yy=float(yb(q))
        return a,648+fr*(yy-648),q
    return f
rg=loop(ring);f1=loop(at(642.6,-.6));f2=loop(at(645.2,1.7));f3=loop(at(647.8,-.6))
b1=loop(back(.5,3.,(0,0,0)));b2=loop(back(.93,0.,(3.5,1,1)));b3=loop(back(1,0.,(17,11,12)))
grid_ring=[int(gid[a]) for a in peri]
bk=-np.ones((R,C_),int)
for a,v in zip(peri,b3):bk[a]=v
P_=np.array(c.P)
for i in range(1,R-1):
    a,b=P_[bk[i,0]],P_[bk[i,-1]]
    for j in range(1,C_-1):
        x=CX+xs[j]*1.02*(b[0]-a[0])/2/100;bk[i,j]=c.pts([(x,a[1],a[2])])[0]
c.faces(gid);c.faces(np.array([grid_ring,rg,f1,f2,f3,b1,b2,b3]).T,wrap_u=True);c.faces(bk);c.orient('out')
c.crease(f1,closed=True);c.crease(f3,closed=True)
for r in VAL:
    l=peri.index((r,0));q=peri.index((r,C_-1));c.crease([f1[l],rg[l],*gid[r],rg[q],f1[q]])
c=interpolate(c)
PS=np.array(c.P)   # start layout: exactly symmetric
from scipy.interpolate import splprep,splev
full=np.vstack([Hc[1:-1]*[-1,1],Hc[:1]*0+[0,613]][:0] or [Hc,(Hc[1:-1]*[-1,1])[::-1]]);tk_=splprep(np.vstack([full,full[:1]]).T,s=6,per=True)[0]
crv=np.array(splev(np.linspace(0,1,3000),tk_)).T;dc_=np.roll(crv,-1,0)-np.roll(crv,1,0);nr=np.c_[dc_[:,1],-dc_[:,0]];nr/=np.linalg.norm(nr,axis=1)[:,None];nr*=np.sign((nr*(crv-[0,725])).sum(1).mean())
def rim(y,t):q=crv+nr*t;return np.c_[CX+q[:,0],np.full(len(q),y),q[:,1]]
F1,F2,F3=rim(642.6,-.6),rim(645.2,1.7),rim(647.8,-.6)
bead=set(f1)|set(f2)|set(f3)
def edgepts(c,ids,lev=4):   # limit points along a cage ring
    d=c.json();T,Q,C,root=FS.limit_operator(len(d['P']),d['F'],d['crease'],d['corners'],lev,FS._cs(d));return T.tocsr()
def snapring(c,rounds=6):
    # each ring onto its own smooth outline curve; the whole bead solved together
    d=c.json();T,Q,C,root=FS.limit_operator(len(d['P']),d['F'],d['crease'],d['corners'],4,FS._cs(d));T=T.tocsr();og=FS.limit_operator.origin
    def cr_ids(r):
        w={tuple(sorted((int(a),int(b)))) for a,b in zip(r,r[1:]+r[:1])};return sorted({int(v) for e,o in zip(C,og) if tuple(sorted(d['crease'][o])) in w for v in e})
    sets=[(cr_ids(f1),F1,1.),(list(map(int,f2)),F2,1.),(cr_ids(f3),F3,1.)];free=np.array(sorted(map(int,bead)));p=np.array(c.P)
    p0=p.copy();M_=PS.copy();M_[:,0]=2*CX-M_[:,0];mir=cKDTree(PS).query(M_)[1];nf=len(free);pos={v:i for i,v in enumerate(free)}
    for _ in range(rounds*4):
        A=[];b=[]
        for ids,cv,w in sets:
            g=T[ids]@p;q=cv[cKDTree(cv).query(g)[1]];t=np.roll(cv,-1,0)-np.roll(cv,1,0);t/=np.linalg.norm(t,axis=1)[:,None];t=t[cKDTree(cv).query(g)[1]]
            M=T[ids][:,free];nn=np.cross(t,[0,1,0])
            for N in(nn,np.tile([0,1.,0],(len(ids),1))):A.append(sp.hstack([sp.diags(N[:,k])@M for k in range(3)]));b.append(((q-g)*N).sum(1))
        cv=F2;t=np.roll(cv,-1,0)-np.roll(cv,1,0);t/=np.linalg.norm(t,axis=1)[:,None];t=t[cKDTree(cv).query(p[free])[1]]
        A.append(.6*sp.hstack([sp.diags(t[:,k]) for k in range(3)]));b.append(.6*((p0-p)[free]*t).sum(1))
        A.append(.03*sp.identity(3*nf));b.append(np.zeros(3*nf))
        A=sp.vstack(A).tocsr();b=np.concatenate(b);p[free]+=spsolve((A.T@A).tocsc(),A.T@b).reshape(3,-1).T
        q=p[mir].copy();q[:,0]=2*CX-q[:,0];p=(p+q)/2
    print('piping off its curve, max',(T[sets[0][0]]@p)[cKDTree(F1).query(T[sets[0][0]]@p)[0].argmax()].round(),[round(float(cKDTree(cv).query(T[ids]@p)[0].max()),2) for ids,cv,_ in sets]);c.P=p.tolist();return c
low=[i for i,q in enumerate(c.F) if np.array(c.P)[q][:,1].min()>646 and np.array(c.P)[q][:,2].mean()<712]
pin={int(v):2. for v in np.r_[gid[1:-1].ravel(),[rg[peri.index((i,j))] for i in range(1,R-1) for j in(0,C_-1)]]};pin.update({int(v):4. for v in bead});pin.update({int(v):2. for v in [*gid[0],*[rg[peri.index((0,j))] for j in range(C_)]]})
pin.update({int(v):1. for i in low for v in c.F[i] if int(v) not in pin})
c.P=[list(p) for p in c.P]
c=snapring(c);c=ffit(c,head,skipfaces=low,sym=CX,iters=10,lam=.04,lam3=.4,hold=.6,pinw=pin);c=snapring(c)
s=Cage('headrest buttons left')
for q in sorted(S.split(only_watertight=False),key=lambda q:q.bounds[0,0]):
    v=q.vertices;ce=q.bounds.mean(0);r=np.ptp(q.bounds[:,0])/2;f=v[:,1].max();h=f-v[:,1].min();print('screw r',r,'h',h,ce)
    a=Cage('b');I=a.revolve([(r,-4),(r,0),(r*.80,h*.62)],(ce[0],f,ce[2]),(0,-1,0),n=12,sharp={0:10});a.cap(I[2],dome=h*.42);a.cap(I[0]);a.orient('out');s.add(a)
import pickle;pickle.dump((c,s),open('head.pkl','wb'))
if __name__=='__main__':
    print(quality(c),selfx(*limit(c)[:2]),deviation(c,head)['mesh_to_surface']);print(quality(s),deviation(s,S))
    t=trimesh.util.concatenate([head,S]);ce=(CX,660,725)
    if 'fast' not in sys.argv:zoom([c,s],t,'z2.png',[((-.6,-.9,.4),ce,340),((.3,-.9,-.5),(CX+70,630,640),150),((.7,.8,.5),ce,340),((.4,-.9,.1),(CX+75,630,650),130)],size=(720,600))
    if 'save' in sys.argv:
        save(c,'seats',target=head,mirror_copy=True,material='leather',views=('front34','rear34','left','front'),notes='Closed cushion: 6 pleats, creased valleys run from piping to piping; piping goes round the whole outline. The game mesh is open at the bottom and at the lower back: closed with a smooth back and a flat underside. Mesh crown and corners are coarse polygons, given a smooth curve.')
        save(s,'seats',target=S,mirror_copy=True,material='chrome',views=('front34','front','left'),notes='Two domed buttons (true circles; 12-sided cones in the game mesh).')
