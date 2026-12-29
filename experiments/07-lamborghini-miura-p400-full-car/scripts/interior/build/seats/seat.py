from val import *
import pickle,sys
from zoom import zoom
f,I=pickle.load(open('skin.pkl','rb'));tgt,_=pickle.load(open('t.pkl','rb'))
gid,lid,wid,N=I['gid'],I['lid'],I['wid'],I['N']
# ---- pocket under the pleated insert
def pocket(f,depth=14.):
    c=Cage.of(f.json());c.name='seat left';X,Tri,T,C,Q,root=limit(c,4)
    pk=np.vstack([lid[0,2:7],wid[0,2:7],gid[:,2:7],wid[N,2:7]]);S=set(map(int,pk.ravel()))
    cells={frozenset(map(int,(pk[i,j],pk[i+1,j],pk[i+1,j+1],pk[i,j+1]))) for i in range(len(pk)-1) for j in range(4)}
    keep=[q for q in c.F if frozenset(q) not in cells];gone=[q for q in c.F if frozenset(q) in cells];assert len(gone)==len(cells)
    gi={i for i,q in enumerate(c.F) if frozenset(q) in cells}
    sub=Tri[[root[i%len(Q)] in gi for i in range(len(Tri))]];n=trimesh.Trimesh(X,sub,process=False).vertex_normals
    P_=np.array(c.P);dv=np.full(pk.shape,depth);dv[-2,:]=38;dv[-3,:]=20;dv[1:3,:]=19;dv=dv.ravel();fl=np.array(c.pts(P_[pk.ravel()]-dv[:,None]*n[pk.ravel()])).reshape(pk.shape);m=dict(zip(map(int,pk.ravel()),map(int,fl.ravel())))
    c.F=keep+[[m[v] for v in q] for q in gone];o=I['out']
    E={tuple(e) for q in gone for e in zip(q,q[1:]+q[:1])}
    for a,b in zip(o,o[1:]+o[:1]):
        a,b=int(a),int(b)
        if (a,b) not in E:a,b=b,a
        c.F.append([a,b,m[b],m[a]])
    c.crease([m[int(v)] for v in o],closed=True)
    for k in I['K4']:c.crease([int(k),m[int(k)]]);c.corner(m[int(k)])
    return c.orient('out').weld(1e-4)
sh=pocket(f);sh.name='seat shell left'
# ---- seam curve on the finished shell
d=f.json();X,Tri,T,C,Q,root=limit(d,5)
def curve(ids):
    s=set()
    org=(FS.limit_operator(len(d['P']),d['F'],d['crease'],d['corners'],5,FS._cs(d)),FS.limit_operator.origin)[1]
    w={tuple(sorted(map(int,e))) for e in zip(ids,ids[1:])};import networkx as nx;g=nx.Graph()
    for e,o in zip(C,org):
        if tuple(sorted(d['crease'][o])) in w:g.add_edge(*map(int,e))
    e=[v for v in g if g.degree(v)==1];p=nx.shortest_path(g,*e);return X[p]
o=[int(v) for v in I['out']];k=[o.index(int(v)) for v in I['K4']];r=(o+o)
right=curve(r[k[1]:k[2]+1]);right=right if right[0,2]<300 else right[::-1]
front=curve(r[k[0]:k[1]+1]);rear=curve(r[k[2]:k[3]+1])
for q in(front,rear):
    if q[0,0]>q[-1,0]:q[:]=q[::-1].copy()
D=FS.densify([right],.2)
def on_side(p):    # point of the seam curve nearest in the y-z plane
    return D[np.linalg.norm(D[:,1:]-p[1:],axis=1).argmin()]
def on_end(cv,x):return np.array([CX+x]+[np.interp(CX+x,cv[:,0],cv[:,k]) for k in(1,2)])
# ---- pleated pad: rows = end, 2 roll rows, valley, (pleat, valley) x 20, 2 roll rows, end
BULGE,DEEP,THICK=1.5,2.4,8.
def column(x):
    p,v=valleys(x);assert len(v)==21,(x,len(v));ix=[i for i,_,_ in v];s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    at=lambda t:np.array([np.interp(t,s,p[:,k]) for k in range(3)])
    def nrm(t):
        a=at(t+9)-at(t-9);return unit([0,-a[2],a[1]])
    out=[p[0]]+[at(s[ix[0]]*q) for q in(.36,.70)]
    for a,b in zip(ix,ix[1:]):
        t=(s[a]+s[b])/2;out+=[p[a]-DEEP*nrm(s[a]),at(t)+BULGE*nrm(t)]
    L=s[-1]-s[ix[-1]];out+=[p[ix[-1]]-DEEP*nrm(s[ix[-1]])]+[at(s[ix[-1]]+L*q) for q in(.33,.68)]+[p[-1]]
    return np.array(out)
def sm(a):b=a.copy();b[1:-1]=(a[:-2]+2*a[1:-1]+a[2:])/4;return b
rows=None
wx=lambda col:np.array([on_side(q)[0]-CX for q in col])
c0,c60,c115=column(.7),column(62),column(112)
c0[:,0]=CX
edge=np.array([on_side(q+ (q-m)*.2) for q,m in zip(c115,c60)]);edge[0]=right[0];edge[-1]=right[-1]
# per-row x follows the seam: interpolate each row (quadratic through 3 sampled columns) at x = .47 and edge-16
def rowat(i,x):
    A=np.array([[1,q[i,0]-CX,(q[i,0]-CX)**2] for q in(c0,c60,c115)]);A[0]=[1,0,0];A2=np.array([[1,0,0],[1,0,0]])
    M=np.array([[1,(q[i,0]-CX)**2] for q in(c0,c60,c115)]);co=np.linalg.lstsq(M,np.array([q[i,1:] for q in(c0,c60,c115)]),rcond=None)[0]
    return np.r_[CX+x,np.array([1,x*x])@co]
R=len(c0);H=[]
for i in range(R):
    e=edge[i,0]-CX
    if i in(0,R-1):cv=front if i==0 else rear;h=[on_end(cv,x) for x in(0,.47*e,e-16)]+[edge[i]]
    else:h=[rowat(i,x) for x in(0,.47*e,e-16)]+[edge[i]]
    H.append(h)
H=np.array(H)
full=np.concatenate([H[:,:0:-1]*[-1,1,1]+[2*CX,0,0],H],1)
c=Cage('seat insert left');T_=np.array(c.pts(full)).reshape(R,7);c.faces(T_)
vr=[3+2*i for i in range(21)]
for i in vr:c.crease(T_[i])
ring=[*T_[0],*T_[1:,6],*T_[-1,5::-1],*T_[-2:0:-1,0]];c.crease(ring,closed=True);cor=[T_[0,0],T_[0,-1],T_[-1,0],T_[-1,-1]];c.corner(cor)
c=interpolate(c)
def ringcurve(c):   # samples of the insert outline on the limit surface, as a matrix on the control points
    dc=c.json();T4,_,C4,_=FS.limit_operator(len(dc['P']),dc['F'],dc['crease'],dc['corners'],4,FS._cs(dc));og=FS.limit_operator.origin;re_={tuple(sorted((int(a),int(b)))) for a,b in zip(ring,ring[1:]+ring[:1])}
    return T4.tocsr()[sorted({int(v) for e_,o_ in zip(C4,og) if tuple(sorted(dc['crease'][o_])) in re_ for v in e_})]
def snap(c):        # outline control points: least squares onto the shell's seam, so that the two edges run together
    Y=np.vstack([D,D*[-1,1,1]+[2*CX,0,0],FS.densify([front,rear],.2)]);t=cKDTree(Y);M=ringcurve(c);p=np.array(c.P);free=np.array(sorted({int(v) for v in ring}-{int(v) for v in cor}));A=M[:,free];p0=p[free].copy()
    for _ in range(30):
        g=M@p;q=Y[t.query(g)[1]];r=sp.identity(len(free))*.05;p[free]+=spsolve((A.T@A+r@r).tocsc(),A.T@(q-g))
    dd=t.query(M@p)[0];print('edge gap p95 %.3f max %.3f at'%(np.percentile(dd,95),dd.max()),(M@p)[dd.argmax()].round());c.P=p.tolist();return c
c=snap(c)
# underside: smooth offset of the valley/pleat mean
t=np.gradient(full,axis=0);w=np.gradient(full,axis=1);n=np.cross(w,t);n/=np.linalg.norm(n,axis=2)[...,None];n*=np.sign(n[R//2,3,2])
n=np.array([sm(sm(sm(n[:,j]))) for j in range(7)]).transpose(1,0,2);n/=np.linalg.norm(n,axis=2)[...,None]
base=np.array([sm(sm(full[:,j])) for j in range(7)]).transpose(1,0,2);base[:,[0,6]]=full[:,[0,6]];base[[0,-1]]=full[[0,-1]]
b=base-THICK*n;b[:,0,0]+=.4;b[:,6,0]-=.4
B_=np.array(c.pts(b)).reshape(R,7);c.faces(B_)
rb=[*B_[0],*B_[1:,6],*B_[-1,5::-1],*B_[-2:0:-1,0]]
for a,e,a2,e2 in zip(ring,ring[1:]+ring[:1],rb,rb[1:]+rb[:1]):c.F.append([int(v) for v in(a,e,e2,a2)])
c.crease(rb,closed=True)
for a,e in zip(cor,[B_[0,0],B_[0,-1],B_[-1,0],B_[-1,-1]]):c.crease([a,e]);c.corner(e)
c.orient('out')
if __name__=='__main__':
    import time;t0=time.time()
    for q in(sh,c):print(q.name,quality(q),selfx(*limit(q)[:2]))
    X2,T2,*_=limit(c,4);cc_=limit(c,5);e=np.array(D)
    # gap between insert edge and shell seam
    print('insert',deviation(c,P)['mesh_to_surface'])
    pickle.dump((sh,c),open('seat.pkl','wb'))
