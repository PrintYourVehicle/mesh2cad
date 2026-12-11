"""Full half-hood NURBS reconstruction: fits, curve network, trimmed faces -> STEP."""
import numpy as np, trimesh, pickle, sys, warnings, json; warnings.filterwarnings('ignore')
sys.path.insert(0,'work')
from bsfit import HF, clamped
from scipy.interpolate import splprep, splev, make_interp_spline
from scipy.spatial import cKDTree
from matplotlib.path import Path
CFG=json.load(open(sys.argv[1])) if len(sys.argv)>1 else {}
G=lambda k,d: CFG.get(k,d)
m=trimesh.load('work/hood_sc.ply',process=False); V=m.vertices
RC=pickle.load(open('work/raw_curves.pkl','rb'))
RC['Bb']=RC['Bb'][:-2]  # last two vertices climb the front wall to the top crease
N=400
def smooth_xz(P,sig=0.6,fix_ends=True,closed=False,n=N):
    x,z=P[:,0],P[:,2]
    w=np.ones(len(x)); 
    if fix_ends and not closed: w[0]=w[-1]=200
    tck,_=splprep([x,z],w=w,s=len(x)*sig**2,per=closed,k=3 if len(x)>3 else len(x)-1)
    xs,zs=splev(np.linspace(0,1,n),tck)
    out=np.c_[xs,zs]
    if fix_ends and not closed: out[0]=P[0,[0,2]]; out[-1]=P[-1,[0,2]]
    return out
def smooth_3d(P,sig=0.5,closed=False,n=N):
    tck,_=splprep(P.T,s=len(P)*sig**2,per=closed,k=3)
    return np.array(splev(np.linspace(0,1,n),tck)).T
def arclen(P):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; return d
def resample(P,n=N):
    s=arclen(P); t=np.linspace(0,s[-1],n); return np.array([np.interp(t,s,P[:,i]) for i in range(P.shape[1])]).T
def edge_knee(Bd,inside_poly,mesh,depth=6.0,step=3.0):
    """Bd: boundary polyline (3D) of the open mesh. For stations every `step` mm, slice the mesh perpendicular to the
    boundary, walk `depth` mm inward (XZ) and return the crease (point farthest from the chord) -> (XZ points, offsets)."""
    sys.path.insert(0,'work'); from slice import section
    s=arclen(Bd); st=np.linspace(0,s[-1],max(8,int(s[-1]/step)))
    P=np.array([np.interp(st,s,Bd[:,i]) for i in range(3)]).T
    t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]
    out=[];offs=[]
    for p,tt in zip(P,t):
        nin=np.array([-tt[2],0,tt[0]]); nin/=np.linalg.norm(nin)+1e-12
        if not inside_poly.contains_points([[p[0]+2*nin[0],p[2]+2*nin[2]]])[0]: nin=-nin
        best=None
        for L in section(mesh,tt,p):
            dd=np.linalg.norm(L-p,axis=1); i0=np.argmin(dd)
            if dd[i0]>1.0: continue
            proj=(L-p)@nin
            for direction in (1,-1):
                idx=[i0]; j=i0
                while 0<=j+direction<len(L) and proj[j+direction]>=proj[j]-1e-6 and proj[j]<depth: j+=direction; idx.append(j)
                seg=L[idx]
                if len(seg)<3 or ((seg-p)@nin)[-1]<1.0: continue
                a,c=seg[0],seg[-1]; ch=c-a; Lc=np.linalg.norm(ch)
                dist=np.linalg.norm(np.cross(seg-a,ch),axis=1)/Lc; k=int(np.argmax(dist))
                if best is None or dist[k]>best[0]: best=(dist[k],seg[k],(seg[k]-p)@nin)
        if best is None: out.append([p[0]+1.5*nin[0],p[2]+1.5*nin[2]]); offs.append(np.nan)
        else: out.append([best[1][0],best[1][2]]); offs.append(best[2])
    return np.array(out),np.array(offs)
def through_vertices(P,n,thr=18,closed=False):
    """cubic interpolation exactly through the mesh boundary vertices, split (C0) at real corners"""
    if closed:
        tck,_=splprep(P.T,s=0,per=True,k=3); return np.array(splev(np.linspace(0,1,n),tck)).T
    d=np.diff(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]
    ang=np.degrees(np.arccos(np.clip((d[:-1]*d[1:]).sum(1),-1,1))); cidx=[i+1 for i in np.where(ang>thr)[0]]
    idx=[0]+cidx+[len(P)-1]; L=arclen(P); out=[]
    for a,b2 in zip(idx[:-1],idx[1:]):
        Q=P[a:b2+1]; s=arclen(Q); m_=max(4,int(n*s[-1]/L[-1]))
        if len(Q)>=4: sp=make_interp_spline(s,Q,k=3); seg=sp(np.linspace(0,s[-1],m_))
        else: seg=np.array([np.interp(np.linspace(0,s[-1],m_),s,Q[:,i]) for i in range(3)]).T
        out.append(seg if not out else seg[1:])
    return np.vstack(out)
# ---------- 2D curves (XZ) ----------
T2=smooth_xz(RC['T'],0.8)
O3=through_vertices(RC['O'][:-1],800,closed=True)
def snap_O(p):
    i=np.argmin(np.hypot(O3[:,0]-p[0],O3[:,2]-p[1])); return i
Bi_raw=RC['Bi'].copy(); Bo_raw=RC['Bo'].copy()
ici=snap_O(Bi_raw[-1][[0,2]]); ico=snap_O(Bo_raw[-1][[0,2]])
Bi_raw[-1]=O3[ici]; Bo_raw[-1]=O3[ico]
Bi_raw[0]=RC['T'][0]; Bo_raw[0]=RC['T'][-1]
Bi2=smooth_xz(Bi_raw,0.8); Bo2=smooth_xz(Bo_raw,0.8)
# split O into rear piece (ci->co, low Z) and front piece (ci->co, other way)
def opiece(i0,i1,step):
    idx=[i0]; 
    while idx[-1]!=i1: idx.append((idx[-1]+step)%len(O3))
    return O3[idx]
pa=opiece(ici,ico,1); pb=opiece(ici,ico,-1)
O_rear,O_front=(pa,pb) if pa[:,2].mean()<pb[:,2].mean() else (pb,pa)
Tb2=smooth_xz(RC['Tb'],0.4); Bb2=smooth_xz(RC['Bb'],0.4)
Tb2[[0,-1],0]=0; Bb2[[0,-1],0]=0
Cout3=through_vertices(RC['Cout'],1600); Cout3[[0,-1],0]=0
# ---------- masks ----------
def poly(*parts): return Path(np.vstack(parts))
recess=poly(T2, np.c_[np.linspace(T2[-1,0],T2[0,0],50),np.linspace(T2[-1,1],T2[0,1],50)])
badge=poly(Tb2,[[0,1321],[0,1387]])
floor=poly(np.flipud(np.c_[np.linspace(T2[-1,0],T2[0,0],50),np.linspace(T2[-1,1],T2[0,1],50)]) if False else np.c_[np.linspace(T2[-1,0],T2[0,0],50),np.linspace(T2[-1,1],T2[0,1],50)],
           Bi2, O_rear[:,[0,2]], Bo2[::-1])
pts,_=trimesh.sample.sample_surface_even(m,G('nsamp',200000),seed=3); P=np.vstack([pts,V]); P=P[P[:,0]>=0]
Cout_t=cKDTree(Cout3[:,[0,2]]); dB,_=Cout_t.query(P[:,[0,2]])
Ot=cKDTree(O3[:,[0,2]]); dO,_=Ot.query(P[:,[0,2]])
xz=P[:,[0,2]]
def _dense(poly_pts,step=0.5):
    Pp=np.vstack([poly_pts,poly_pts[:1]]); out=[]
    for a,b in zip(Pp[:-1],Pp[1:]):
        n=max(2,int(np.linalg.norm(b-a)/step)+1); out.append(np.linspace(a,b,n))
    return np.vstack(out)
def region(poly_pts,pts,margin):
    """margin>0: dilate by margin; margin<0: inside and at least |margin| away from the border"""
    inside=Path(poly_pts).contains_points(pts); d,_=cKDTree(_dense(poly_pts)).query(pts)
    return (inside|(d<margin)) if margin>=0 else (inside&(d>-margin))
in_rec=region(recess.vertices,xz,G('rec_margin',4.0))
in_badge=region(np.vstack([Tb2,[[0,1321]]]),xz,3.5)|region(np.vstack([Bb2,[[0,1319]]]),xz,3.5)
selS=(dB>G('roll_excl',5.0))&~in_rec&~in_badge
# ---------- fit S ----------
def knots(lo,hi,base,bands,minsp=2.5):
    k=set(np.arange(lo,hi+1e-6,base).round(3))
    for a,b,s in bands: k|=set(np.arange(a,b+1e-6,s).round(3))
    k=np.array(sorted(k)); out=[k[0]]
    for v in k[1:]:
        if v-out[-1]>=minsp-1e-9: out.append(v)
    out[-1]=hi; return np.array(out)
kx=knots(0,730,G('base',15),G('xbands',[[95,190,4]])); kz=knots(-20,1480,G('base',15),G('zbands',[]))
S=HF(clamped(kx),clamped(kz))
isV=np.zeros(len(P),bool); isV[len(pts):]=False
# vertices are the true samples; facet interiors carry chord error -> weight vertices higher
Vh=V[V[:,0]>=0]; dVb,_=Cout_t.query(Vh[:,[0,2]]); vin=region(recess.vertices,Vh[:,[0,2]],G('rec_margin',4.0))|region(np.vstack([Tb2,[[0,1321]]]),Vh[:,[0,2]],3.5)|region(np.vstack([Bb2,[[0,1319]]]),Vh[:,[0,2]],3.5)
Vs=Vh[(dVb>G('roll_excl',5.0))&~vin]
Xf=np.vstack([P[selS],Vs]); wf=np.r_[np.ones(selS.sum()),np.full(len(Vs),G('vw',1.0))]
gx,gz=S.greville(); GX,GZ=np.meshgrid(gx,gz,indexing='ij')
# character line centre c(z) from the mesh's crease edges, soft gaussian band of reduced fairing around it
ang_=np.degrees(m.face_adjacency_angles); ed_=m.face_adjacency_edges; mid_=V[ed_].mean(1)
cs=(ang_>6)&(mid_[:,0]>100)&(mid_[:,0]<200)&(mid_[:,2]>280)&(mid_[:,2]<1000)
cz=np.polyfit(mid_[cs,2],mid_[cs,0],2); cfun=lambda zz: np.polyval(cz,np.clip(zz,280,1000))
print('character line c(z): X=%.1f@z300  %.1f@z600  %.1f@z950  (%d crease edges)'%(cfun(300),cfun(600),cfun(950),cs.sum()))
wband=G('band_w',10.0); zr=np.clip((GZ-250)/40,0,1)*np.clip((1060-GZ)/60,0,1)
ps=1-(1-G('band_pen',1.0))*np.exp(-((GX-cfun(GZ))/wband)**2)*zr
S.spacing_norm=G('spacing_norm',False)
if G('edge_pen',1.0)!=1.0:   # let the surface follow the data more closely near the outline (roll/edge accuracy)
    from scipy.spatial import cKDTree as _KD
    _co=RC['Cout'][:,[0,2]]; _d,_=_KD(_co).query(np.c_[GX.ravel(),GZ.ravel()]); _d=_d.reshape(GX.shape)
    ps=ps*(G('edge_pen',1.0)+(1-G('edge_pen',1.0))*np.clip(_d/G('edge_w',40.0),0,1))
if G('band_dir',False):   # relax only ACROSS the character line; keep (or boost) smoothness ALONG it
    bandg=np.exp(-((GX-cfun(GZ))/wband)**2)*zr
    ps=(ps, 1+(G('band_zboost',1.0)-1)*bandg, 1-(1-G('band_xz',G('band_pen',1.0)))*bandg)
S.fit(Xf[:,0],Xf[:,2],Xf[:,1],w=wf,lam=G('lamS',0.02),pen_scale=ps)
rV=Vs[:,1]-S.ev(Vs[:,0],Vs[:,2]); print('S vertex residual: rms %.3f max %.3f (n=%d)'%(np.sqrt((rV**2).mean()),np.abs(rV).max(),len(Vs)))
# ripple metric: high-pass of mean curvature on a grid
from scipy.ndimage import gaussian_filter
xs_=np.arange(0,700,4.0); zs_=np.arange(320,1440,4.0); XX,ZZ=np.meshgrid(xs_,zs_,indexing='ij'); h_=1.0
ff=lambda a,c: S.ev(a.ravel(),c.ravel()).reshape(a.shape)
Hm=(ff(XX+h_,ZZ)-2*ff(XX,ZZ)+ff(XX-h_,ZZ)+ff(XX,ZZ+h_)-2*ff(XX,ZZ)+ff(XX,ZZ-h_))/h_**2
mask=(XX>200)&(Path(np.vstack([c2 if False else Cout_t.data,[[0,1448],[0,316]]])).contains_points(np.c_[XX.ravel(),ZZ.ravel()]).reshape(XX.shape))
hp=(Hm-gaussian_filter(Hm,5))[mask]*1000
print('ripple metric (RMS high-pass curvature, 1/m, outside char band): %.3f'%np.sqrt((hp**2).mean()))
rS=P[selS,1]-S.ev(P[selS,0],P[selS,2]); print('S fit nx=%d nz=%d  rms %.3f max %.3f p99.9 %.3f'%(S.nx,S.nz,np.sqrt((rS**2).mean()),np.abs(rS).max(),np.percentile(np.abs(rS),99.9)))
o=np.argsort(-np.abs(rS))[:6]; print('  worst S:',np.c_[P[selS][o][:,[0,2]],rS[o]].round(1).tolist())
# ---------- fit F ----------
selF=region(floor.vertices,xz,-1.5)&(dO>G('lip_excl',5.0))
Fx=list(P[selF]); Fw=list(np.ones(selF.sum()))
# O_rear edge as hard data, closing curve + band from S as continuity data
cl=np.c_[np.linspace(T2[-1,0],T2[0,0],80),np.linspace(T2[-1,1],T2[0,1],80)]
nrm=np.c_[-(np.gradient(cl[:,1])),np.gradient(cl[:,0])]; nrm/=np.linalg.norm(nrm,axis=1)[:,None]
if floor.contains_points([cl[len(cl)//2]+5*nrm[len(cl)//2]])[0]: nrm=-nrm   # nrm now points to the skin side
for off in np.linspace(0,30,7):
    q=cl+off*nrm
    for x,z in q: Fx.append([x,S.ev(np.array([x]),np.array([z]))[0],z]); Fw.append(2000 if abs(off)<1e-9 else 5)
Fx=np.array(Fx); Fw=np.array(Fw)
fkx=knots(80,480,G('baseF',12),[]); fkz=knots(1010,1420,G('baseF',12),[])
F=HF(clamped(fkx),clamped(fkz)).fit(Fx[:,0],Fx[:,2],Fx[:,1],w=Fw,lam=G('lamF',0.05),sym=False)
rF=P[selF,1]-F.ev(P[selF,0],P[selF,2]); print('F fit rms %.3f max %.3f   closing-curve |F-S| max %.3f  O_rear |F-O| max %.3f'%(np.sqrt((rF**2).mean()),np.abs(rF).max(),
   np.abs(F.ev(cl[:,0],cl[:,1])-S.ev(cl[:,0],cl[:,1])).max(), np.abs(F.ev(O_rear[:,0],O_rear[:,2])-O_rear[:,1]).max()))
# badge depth
Vin=V[(V[:,0]>=0)&region(np.vstack([Bb2,[[0,1319]]]),V[:,[0,2]],-1.0)]
selFb=region(np.vstack([Bb2,[[0,1319]]]),xz,-2.5)&(P[:,0]>=0)
import copy
bd=float(np.median(RC['Bb'][:,1]-S.ev(RC['Bb'][:,0],RC['Bb'][:,2])))
Fb=copy.deepcopy(S); Fb.C=S.C+bd   # pocket floor = skin offset vertically by measured depth
Q=np.vstack([P[selFb],RC['Bb']]); print('badge depth %.2f mm'%bd)
rb=Q[:,1]-Fb.ev(Q[:,0],Q[:,2])
rbb=RC['Bb'][:,1]-Fb.ev(RC['Bb'][:,0],RC['Bb'][:,2]); print('badge crease vertices on Fb: max %.3f'%np.abs(rbb).max())
print('badge floor pts',len(Q),'rms %.3f max %.3f'%(np.sqrt((rb**2).mean()),np.abs(rb).max()))
# ---------- 3D curves ----------
ev=lambda f,c: np.c_[c[:,0],f.ev(c[:,0],c[:,1]),c[:,1]]
T3=ev(S,T2)
# opening rear lip: crease on the floor side of the rear opening edge
Opoly=Path(O3[:,[0,2]]); notO=type('P',(),{'contains_points':lambda self,q: ~Opoly.contains_points(q)})()
ok,ooff=edge_knee(O_rear,notO,m,depth=6.0,step=2.0)
from scipy.ndimage import gaussian_filter1d
ok=np.c_[gaussian_filter1d(ok[:,0],1.5,mode='nearest'),gaussian_filter1d(ok[:,1],1.5,mode='nearest')]
print('opening rear lip: crease offset from edge median %.2f max %.2f mm'%(np.nanmedian(ooff),np.nanmax(ooff)))
# lip end points: on the floor creases, `lw` mm before they reach the opening corner (keeps the wall chain monotone)
def cut_back(P2,lw):
    s=arclen(np.c_[P2[:,0],np.zeros(len(P2)),P2[:,1]]); keep=s<=s[-1]-lw
    q=np.array([np.interp(s[-1]-lw,s,P2[:,i]) for i in range(2)]); return np.vstack([P2[keep],q])
lw=float(np.nanmedian(ooff)); lw=max(0.6,min(lw,2.0))
Bi2=cut_back(Bi2,lw); Bo2=cut_back(Bo2,lw)
okk=smooth_xz(np.c_[ok[:,0],np.zeros(len(ok)),ok[:,1]],0.3,fix_ends=False)
nk=len(okk); ramp=np.clip(np.minimum(np.arange(nk),nk-1-np.arange(nk))/(0.08*nk),0,1)[:,None]
lin=np.linspace(0,1,nk)[:,None]; ends=(1-lin)*Bi2[-1]+lin*Bo2[-1]
okk=ramp*okk+(1-ramp)*(ends+(okk-((1-lin)*okk[0]+lin*okk[-1])))   # blend ends onto the crease end points
okk[0]=Bi2[-1]; okk[-1]=Bo2[-1]
Ot3=ev(F,okk)
Bi3=ev(F,Bi2); Bi3[0]=T3[0]; Bi3[-1]=Ot3[0]
Bo3=ev(F,Bo2); Bo3[0]=T3[-1]; Bo3[-1]=Ot3[-1]
Lci=np.linspace(Ot3[0],O_rear[0],4); Lco=np.linspace(Ot3[-1],O_rear[-1],4)
CL3=ev(S,np.c_[np.linspace(T2[-1,0],T2[0,0],N),np.linspace(T2[-1,1],T2[0,1],N)])  # B->A
Tb3=ev(S,Tb2); Bb3=ev(Fb,Bb2)
# Cin: offset Cout inward in XZ
c2=Cout3[:,[0,2]]; tg=np.gradient(c2,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]
nin=np.c_[-tg[:,1],tg[:,0]]
mid=len(c2)//2
if not Path(np.vstack([c2,[[0,316]]])).contains_points([c2[mid]+5*nin[mid]])[0]: nin=-nin
outline_poly=Path(np.vstack([c2,[[0,c2[-1,1]],[0,c2[0,1]]]]))
ck,coff=edge_knee(Cout3,outline_poly,m,depth=7.0,step=3.0)
print('edge roll: crease offset from boundary median %.2f  p5 %.2f  p95 %.2f mm (nan stations %d)'%(np.nanmedian(coff),np.nanpercentile(coff,5),np.nanpercentile(coff,95),np.isnan(coff).sum()))
# map knee offsets back onto the dense outline stations (offset along the inward normal), smooth
s_c=arclen(Cout3); s_k=np.linspace(0,s_c[-1],len(coff)); cf=np.where(np.isnan(coff),np.nanmedian(coff),coff)
cf=gaussian_filter1d(np.clip(cf,0.2,4.0),2.0,mode='nearest'); w_out=np.interp(s_c,s_k,cf)
ia_=int(np.argmax(c2[:,0])); dcorner=np.abs(s_c-s_c[ia_]); w_out=np.minimum(w_out,0.15+w_out*np.clip(dcorner/20.0,0,1))  # taper roll at the acute rear corner
cin2=c2+w_out[:,None]*nin; cin2[[0,-1],0]=0
Cin3=ev(S,cin2)
# symmetry-plane curves
def symS(z0,z1,dy=0.0,n=60): z=np.linspace(z0,z1,n); return np.c_[np.zeros(n),S.ev(np.zeros(n),z)+dy,z]
symF=symS(Cin3[-1,2],Tb3[0,2]); symF[0]=Cin3[-1]; symF[-1]=Tb3[0]
symR=symS(Tb3[-1,2],Cin3[0,2]); symR[0]=Tb3[-1]; symR[-1]=Cin3[0]
zz=np.linspace(Bb3[-1,2],Bb3[0,2],60); symB=np.c_[np.zeros(60),Fb.ev(np.zeros(60),zz),zz]; symB[0]=Bb3[-1]; symB[-1]=Bb3[0]
seg23=np.linspace(Bb3[0],Tb3[-1],4); seg14=np.linspace(Tb3[0],Bb3[-1],4)
segRF=np.linspace(Cout3[-1],Cin3[-1],4); segRR=np.linspace(Cin3[0],Cout3[0],4)
curves=dict(T=T3,Bi=Bi3,Bo=Bo3,Of=O_front,Or=O_rear,Ot=Ot3,Lci=Lci,Lco=Lco,CL=CL3,Tb=Tb3,Bb=Bb3,Cin=Cin3,Cout=Cout3,symF=symF,symR=symR,symB=symB,seg23=seg23,seg14=seg14,segRF=segRF,segRR=segRR)
# ---------- ruled surfaces ----------
def interp_pieces(Ps,density=1.0):
    """list of matched polylines pieces [(A_i,B_i)] -> C0-joined cubic B-splines with identical knots for both rows"""
    ca,cb,kn=[],[],[]; off=0.0
    for A,B in Ps:
        L=max(arclen(A)[-1],arclen(B)[-1]); n=max(6,int(L/density)+1)
        sa=arclen(A); sa/=sa[-1]; sb=arclen(B); sb/=sb[-1]
        u=np.unique(np.r_[np.linspace(0,1,n),sa]); u=u[np.r_[True,np.diff(u)>0.15/L]]
        pa=np.array([np.interp(u,sa,A[:,i]) for i in range(3)]).T; pb=np.array([np.interp(u,sb,B[:,i]) for i in range(3)]).T
        spa=make_interp_spline(u,pa,k=3); spb=make_interp_spline(u,pb,k=3)
        t=spa.t+off
        if not kn: kn=list(t[:-1]); ca=list(spa.c); cb=list(spb.c)
        else: kn=kn+list(t[4:-1]); ca+=list(spa.c[1:]); cb+=list(spb.c[1:])
        off+=1.0
    kn=kn+[off]
    return np.array(ca),np.array(cb),np.array(kn)
def corners(P,thr=20,mingap=4):
    d=np.diff(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]
    da=np.degrees(np.arccos(np.clip((d[:-1]*d[1:]).sum(1),-1,1)))
    out=[]
    for i in np.argsort(-da):
        if da[i]<thr: break
        if all(abs(i+1-j)>=mingap for j in out) and 2<i+1<len(P)-3: out.append(i+1)
    return sorted(out)
def split_at(P,idx):
    idx=[0]+list(idx)+[len(P)-1]; return [P[a:b+1] for a,b in zip(idx[:-1],idx[1:])]
def ruled_pieces(A,B,ia,ib,density=1.0):
    ca,cb,kn=interp_pieces(list(zip(split_at(A,ia),split_at(B,ib))),density)
    return dict(net=np.stack([ca,cb],1),tu=kn,tv=np.array([0,0,1,1.]),ku=3,kv=1)
def knee_row(A,B,mesh,maxdev_min=0.25):
    """for each station i, slice the mesh with the plane containing A[i]->B[i] and the local normal; the knee is the
    slice point (between A and B) farthest from the chord A[i]B[i]. Falls back to the chord midpoint."""
    sys.path.insert(0,'work'); from slice import section
    K=[];dev=[]
    tA=np.gradient(A,axis=0); tA/=np.linalg.norm(tA,axis=1)[:,None]
    for i in range(len(A)):
        a,b=A[i],B[i]; ch=b-a; L=np.linalg.norm(ch)
        if L<0.5: K.append(0.5*(a+b)); dev.append(0); continue
        n=np.cross(ch,tA[i]); pn=np.cross(n,ch); pn/=np.linalg.norm(pn)  # plane normal = wall tangent component normal to the chord
        best=None
        for pl in section(mesh,pn,a):
            da=np.linalg.norm(pl-a,axis=1); db=np.linalg.norm(pl-b,axis=1)
            i0,i1=np.argmin(da),np.argmin(db)
            if da[i0]>3 or db[i1]>3: continue
            lo,hi=sorted((i0,i1)); seg=pl[lo:hi+1]
            if arclen(seg)[-1]>3*L+5: continue
            for p in seg:
                t=np.dot(p-a,ch)/L**2
                if t<=0.02 or t>=0.98: continue
                dd=np.linalg.norm(p-(a+t*ch))
                if dd>0.5*L+0.5: continue
                if best is None or dd>best[0]: best=(dd,p)
        knee_row.hits=getattr(knee_row,'hits',0)+(best is not None)
        if best is None or best[0]<maxdev_min: K.append(0.5*(a+b)); dev.append(0)
        else: K.append(best[1]); dev.append(best[0])
    return np.array(K),np.array(dev)
def ruled3(A,K,B,density=0.5,cuts=None):
    """two-strip ruled surface through matched rows top A, knee K, bottom B (stations already matched index-wise);
    v-degree 1 so the knee is a crease. C0 joins at `cuts`."""
    cuts=cuts or []; idx=[0]+list(cuts)+[len(A)-1]; rows=[[],[],[]]; kn=[]; off=0.0
    for a0,a1 in zip(idx[:-1],idx[1:]):
        u=np.linspace(0,1,a1-a0+1); sp=[make_interp_spline(u,R[a0:a1+1],k=3) for R in (A,K,B)]
        t=sp[0].t+off
        if not kn: kn=list(t[:-1]); rows=[list(s.c) for s in sp]
        else: kn+=list(t[4:-1]); rows=[r+list(s.c[1:]) for r,s in zip(rows,sp)]
        off+=1.0
    return dict(net=np.stack([np.array(r) for r in rows],1),tu=np.array(kn+[off]),tv=np.array([0,0,0.5,1,1.]),ku=3,kv=1)
def ruled(A,B,n=G('ruled_n',60),anchorsA=None,anchorsB=None):
    """A,B dense polylines with matched ends; piecewise-arclength correspondence between anchors"""
    def par(P,anc):
        s=arclen(P); s=s/s[-1]
        if anc is None: return s
        a=[0]+[s[i] for i in anc]+[1]; return s,a
    if anchorsA is None:
        sa=arclen(A)/arclen(A)[-1]; sb=arclen(B)/arclen(B)[-1]; u=np.linspace(0,1,n)
        pa=np.array([np.interp(u,sa,A[:,i]) for i in range(3)]).T; pb=np.array([np.interp(u,sb,B[:,i]) for i in range(3)]).T
    else:
        sa=arclen(A)/arclen(A)[-1]; sb=arclen(B)/arclen(B)[-1]
        ka=[0]+[sa[i] for i in anchorsA]+[1]; kb=[0]+[sb[i] for i in anchorsB]+[1]
        u=np.linspace(0,1,n); ua=np.interp(u,np.linspace(0,1,len(ka)),ka); ub=np.interp(u,np.linspace(0,1,len(kb)),kb)
        pa=np.array([np.interp(ua,sa,A[:,i]) for i in range(3)]).T; pb=np.array([np.interp(ub,sb,B[:,i]) for i in range(3)]).T
    sp_a=make_interp_spline(u,pa,k=3); sp_b=make_interp_spline(u,pb,k=3)
    net=np.stack([sp_a.c,sp_b.c],1)  # (n,2,3)
    return dict(net=net,tu=sp_a.t,tv=np.array([0,0,1,1.]),ku=3,kv=1)
bottom=np.vstack([Bi3,Lci[1:],O_front[1:],Lco[::-1][1:],Bo3[::-1][1:]])
aT=[np.argmin(np.linalg.norm(T3-O3[ici],axis=1)),np.argmin(np.linalg.norm(T3-O3[ico],axis=1))]
aB=[len(Bi3)-1+3,len(Bi3)-1+3+len(O_front)-1]
# matched stations along the vent wall, then knee row from mesh slices
def matched(A,B,ia,ib,n_per_mm=1.5):
    outA=[];outB=[]
    for (pa_,pb_) in zip(split_at(A,ia),split_at(B,ib)):
        L=max(arclen(pa_)[-1],arclen(pb_)[-1]); n=max(8,int(L*n_per_mm)); u=np.linspace(0,1,n)
        sa=arclen(pa_)/arclen(pa_)[-1]; sb=arclen(pb_)/arclen(pb_)[-1]
        qa=np.array([np.interp(u,sa,pa_[:,i]) for i in range(3)]).T; qb=np.array([np.interp(u,sb,pb_[:,i]) for i in range(3)]).T
        if outA: qa,qb=qa[1:],qb[1:]
        outA.append(qa); outB.append(qb)
    return np.vstack(outA),np.vstack(outB)
WA,WB=matched(T3,bottom,aT,aB)
WK,kd=knee_row(WA,WB,m)
# smooth knee row lightly (keep ends on the chord)
from scipy.ndimage import gaussian_filter1d
def sanitize_knee(A,K,B):
    K=K.copy(); ch=B-A; L=np.linalg.norm(ch,axis=1)+1e-12
    t=((K-A)*ch).sum(1)/L**2; q=A+t[:,None]*ch; dist=np.linalg.norm(K-q,axis=1)
    bad=(L<4.0)|(t<0.15)|(t>0.85)|(dist>0.4*L)
    K[bad]=0.5*(A[bad]+B[bad]); return K,bad.sum()
WK,nb=sanitize_knee(WA,WK,WB)
WK=np.c_[[gaussian_filter1d(WK[:,i],4.0,mode='nearest') for i in range(3)]].T
WK,nb2=sanitize_knee(WA,WK,WB); WK[0]=0.5*(WA[0]+WB[0]); WK[-1]=0.5*(WA[-1]+WB[-1])
print('knee stations reset to chord midpoint: %d (+%d after smoothing)'%(nb,nb2))
print('knee slices hit',knee_row.hits); print('vent wall knee: stations %d, knee offset from chord max %.2f mean %.2f mm'%(len(WK),kd.max(),kd.mean()))
nA=len(split_at(T3,aT)[0]); 
ia_=[ (np.searchsorted(np.cumsum([0]+[len(p)-1 for p in split_at(T3,aT)]) ,0)) ]
seg_len=[max(8,int(max(arclen(pa_)[-1],arclen(pb_)[-1])*1.5)) for pa_,pb_ in zip(split_at(T3,aT),split_at(bottom,aB))]
cuts=list(np.cumsum([s-1 for s in seg_len])[:-1])
W=ruled3(WA,WK,WB,0.5,cuts)
curves['WK']=WK
Wb=ruled_pieces(Tb3,Bb3[::-1],[],[],0.5)
cc=corners(Cout3); print('outline corners at',[Cout3[i][[0,2]].round(1).tolist() for i in cc])
ka=int(np.argmax(Cout3[:,0]))   # acute rear corner: split the roll into two faces there
cc1=[i for i in cc if i<ka-2]; cc2=[i-ka for i in cc if i>ka+2]
R=ruled_pieces(Cin3[:ka+1],Cout3[:ka+1],cc1,cc1,1.2); R2=ruled_pieces(Cin3[ka:],Cout3[ka:],cc2,cc2,1.2)
curves['CinA']=Cin3[:ka+1]; curves['CinB']=Cin3[ka:]; curves['CoutA']=Cout3[:ka+1]; curves['CoutB']=Cout3[ka:]
curves['segK']=np.linspace(Cin3[ka],Cout3[ka],4)
L=ruled_pieces(Ot3,O_rear,[],[],0.5)
d_corner=dict(CoutA=cc1,CinA=cc1,CoutB=cc2,CinB=cc2)
pickle.dump(dict(corner_idx=d_corner,L=L,R2=R2,S=S,F=F,Fb=Fb,curves=curves,W=W,Wb=Wb,R=R,ici=ici,ico=ico),open('work/model_half.pkl','wb'))
print('saved')
