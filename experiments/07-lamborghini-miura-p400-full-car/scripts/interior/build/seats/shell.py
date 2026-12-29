from ffit import *
import pickle
# symmetric target: +x half (complete side wall) mirrored
t0=trimesh.util.concatenate([seat,P]);t0.merge_vertices(digits_vertex=2,merge_tex=True,merge_norm=True)
h=trimesh.intersections.slice_mesh_plane(t0,[1,0,0],[CX,0,0]);k=h.copy();k.vertices[:,0]=2*CX-k.vertices[:,0];k.faces=k.faces[:,::-1]
tgt=trimesh.util.concatenate([h,k]);tgt.merge_vertices(digits_vertex=2);tgt.fix_normals() if 0 else None
seam=loops(P)[0]
# rows along the seat: crest point / bottom edge point in (y,z)
CR=np.array([(-105,214),(-45,208.5),(15,199.5),(75,189),(130,181),(180,183),(222,203),(258,231),(290,268),(328,320),(366,377),(402,432),(438,487)],float)
ED=np.array([(-95,102),(-35,102),(25,102),(90,102),(155,102),(224,102),(290,102),(322,136),(352,189),(392,247),(432,306),(464,353),(489,390)],float)
N=len(CR)+1           # rows 0..N, 0 and N are the end crest rows
def half(i):
    c,e=CR[i],ED[i];d=(e-c)/np.linalg.norm(e-c);n=np.array([0,-d[1],d[0]]);o=np.array([0,*c]);up=np.array([0,-d[0],-d[1]])
    q=[]
    for s in section(seat,o,n):
        for p in np.linspace(s[0],s[1],8):
            if p[0]>CX and (p-o)@up>-170 and (p-o)@up<60:q.append((p[0]-CX,(p-o)@up))
    q=np.array(q);return q,o,up
rows=[]
for i in range(len(CR)):
    q,o,up=half(i);y,z=np.array([0,1,0]),np.array([0,0,1])
    sm=np.array([[a[0]-CX,(a-o)@up] for s in section(P,o,np.cross([1,0,0],up)) for a in s if a[0]>CX and abs((a-o)@up)<80]);sm=sm[sm[:,0].argmax()]
    cr=q[q[:,1].argmax()];w=q[q[:,0].argmax()]
    lo=q[(q[:,1]<w[1]-1)];b=np.linalg.norm(ED[i]-CR[i]);bx=lo[np.abs(lo[:,1]+b).argmin()] if len(lo) else w
    u=q[(q[:,1]>w[1])&(q[:,0]<cr[0])];sx=(sm[0]+cr[0])/2;s_=u[np.abs(u[:,0]-sx).argmin()];rows.append((sm,s_,cr,w,o,up))
EX=np.array([193,197,201,205,206,199,185,176,173,173,171,169,163],float)
J=[-1,-.82,-.62,-.31,0,.31,.62,.82,1]  # only for naming; real x per row
def sm3(a):   # light smoothing of a landmark row sequence
    a=np.array(a,float);b=a.copy();b[1:-1]=(a[:-2]+2*a[1:-1]+a[2:])/4;return b
def W3(x,yz):return np.array([CX+x,yz[0],yz[1]])
R_=rows;up=np.array([r[5] for r in R_]);o=np.array([r[4] for r in R_])
L_=lambda k,t:sm3([r[k][t] for r in R_])
sea,ss,crs,wid=[np.c_[L_(k,0),L_(k,1)] for k in range(4)]
def pt(i,x,h):return np.array([CX+x,*(o[i]+up[i]*h)[1:]])
G=np.zeros((N+1,9,3));W=np.zeros((N+1,2,3));L=W.copy();E1=W.copy();B=np.zeros((N+1,9,3))
rf=np.array([0,.5]) 
for i in range(1,N):
    k=i-1;b=np.linalg.norm(ED[k]-CR[k]);lx,lh=wid[k,0]-7,wid[k,1]-24
    row=[(0,sea[k,1]+2),(sea[k,0]*.5,sea[k,1]+1.5),tuple(sea[k]),tuple(ss[k]),tuple(crs[k])]
    for j,(x,z) in enumerate(row):G[i,4+j]=pt(k,x,z);G[i,4-j]=pt(k,-x,z)
    ex=EX[k];l=np.array([lx-ex,lh+b]);l=l/np.linalg.norm(l)*10
    for s,g in((1,1),(-1,0)):
        W[i,g]=pt(k,s*wid[k,0],wid[k,1]);L[i,g]=pt(k,s*lx,lh);E1[i,g]=pt(k,s*(ex+l[0]),-b+l[1])
    for j,x in enumerate((0,.31*ex,.62*ex,.81*ex,ex-11)):B[i,4+j]=pt(k,x,-b);B[i,4-j]=pt(k,-x,-b)
def endrow(pts):   # 5 half-width points (x,y,z) -> 9
    a=np.array(pts,float);r=np.vstack([(a*[-1,1,1])[:0:-1],a]);r[:,0]+=CX;return r
G[0]=endrow([(0,-172,209),(82,-171,209),(165,-164,209.5),(184,-162,211),(201,-160,212)])
G[N]=endrow([(0,500,561),(64,498,558),(127,494,546.5),(160,489,546),(190,480,533)])
eW=[endrow([(0,-206,187),(80,-203,187),(162,-195,187),(186,-190,187),(212,-180,186)]),endrow([(0,526,547),(64,525,544),(125,521,533),(160,520,528),(205,511,520)])]
eL=[endrow([(0,-196,170),(80,-193,170),(160,-187,170),(180,-182,167),(206,-166,158)]),endrow([(0,533,513),(64,533,511),(124,531,506),(155,527,500),(197,510,485)])]
eE=[endrow([(0,-170,124),(74,-168,123),(135,-163,122),(166,-158,121),(196,-142,118)]),endrow([(0,526,474),(60,526,474),(112,525,473),(144,521,470),(174,512,460)])]
B[0]=endrow([(0,-153,102),(68,-152,102),(120,-149,102),(150,-141,102),(175,-127,102)])
B[N]=endrow([(0,511,433),(56,511,433),(104,510,432),(130,512,431),(152,510,428)])
c=Cage('seat shell left');gid=np.array(c.pts(G)).reshape(N+1,9);bid=np.array(c.pts(B)).reshape(N+1,9)
def loop(M,e):
    m=np.zeros((N+1,9),int)-1;m[0]=c.pts(e[0]);m[N]=c.pts(e[1])
    for g,j in((0,0),(1,8)):m[1:N,j]=c.pts(M[1:N,g])
    return m
wid_,lid,eid=loop(W,eW),loop(L,eL),loop(E1,eE)
peri=[(0,j) for j in range(9)]+[(i,8) for i in range(1,N+1)]+[(N,j) for j in range(7,-1,-1)]+[(i,0) for i in range(N-1,0,-1)]
rings=[[int(m[a]) for a in peri] for m in(gid,wid_,lid,eid,bid)]
top=c.faces(gid);side=c.faces(np.array(rings).T,wrap_u=True)
bot=c.faces(bid);c.orient('out')
# insert outline: crease, closed, four corners (front end on the lower roll loop, rear end on the widest loop at the top)
out=[lid[0,j] for j in range(2,7)]+[wid_[0,6]]+[gid[i,6] for i in range(N+1)]+[wid_[N,j] for j in range(6,1,-1)]+[gid[i,2] for i in range(N,-1,-1)]+[wid_[0,2]]
c.crease(out,closed=True,tag='seam');K4=[lid[0,2],lid[0,6],wid_[N,6],wid_[N,2]];c.corner(K4)
s=seam-[CX,0,0];s=np.vstack([s,s*[-1,1,1]])+[CX,0,0]
f=s[abs(s[:,2]-169.7)<1];f=f[f[:,1]<0]
fc=f[f[:,0].argmax()];q=s[(s[:,1]>519.5)&(s[:,2]<538)];print('front corner',fc-[CX,0,0]);t=q[q[:,2].argmin()];t=t+[0,3.2,1.6];print('top corner',t-[CX,0,0])
Pp=np.array(c.P)
for v,p in zip(K4,[fc*[-1,1,1]+[2*CX,0,0],fc,t if t[0]>CX else t*[-1,1,1]+[2*CX,0,0],t if t[0]<CX else t*[-1,1,1]+[2*CX,0,0]]):Pp[v]=p
c.P=Pp.tolist();raw=np.array(c.P);c=interpolate(c);q_=np.array(c.P);hid=[int(v) for v in np.r_[bid[:8].ravel(),eid[0]]]+[int(v) for v in eid[1:9][:,[0,8]].ravel()];q_[hid]=raw[hid];c.P=q_.tolist();botskip=bot[:8*8]
lp=[np.r_[x,x[:1]] for x in(seam[:-1],seam[:-1]*[-1,1,1]+[2*CX,0,0])]
