from bulge import *
import sys
TH=8.;X0=104.;INS=7.
def dense(P,n=4000):return resample(P,n)
# tray (passenger, mirrored to +x): foot line of the recess
_tp=np.array([[60,-545],[105,-544],[184,-541.9],[238,-537.8],[296,-530],[349,-521],[392,-511.8],[430,-501.5],[471,-487],[503,-472],[514,-465.5],[523,-457.8],[532,-447.5],[537,-437.5],[538,-430],[536.5,-422],[531,-415.8],[524,-412.5],[504,-410.6],[463,-410.3],[402,-410],[300,-409.6],[200,-409.3],[115,-409],[60,-409]])
def _tray():
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(_tp,axis=0),axis=1))];w=np.ones(len(s))/.45
    f=[UnivariateSpline(s,_tp[:,i],w=w,k=4,s=len(s)*.8) for i in(0,1)];return np.stack([g(np.linspace(0,s[-1],6000)) for g in f],1)
TRAY=_tray();_tt=cKDTree(TRAY)
def dtray(xy):
    """signed distance to the recess foot line, + = outside"""
    xy=np.asarray(xy,float).reshape(-1,2);d,i=_tt.query(xy);i=np.clip(i,1,5998);T=TRAY[i+1]-TRAY[i-1];q=xy-TRAY[i];return d*np.sign(T[:,1]*q[:,0]-T[:,0]*q[:,1])
DEP=4.4;CR=5.0
trayz=lambda xy:floor_(xy)-DEP
def h_pas(xy):
    b=base(xy);t=trayz(xy);w=np.clip(dtray(xy)/CR,0,1);return t+(b-t)*w
def hit(P,a,b):
    """intersection of polyline P with segment a-b"""
    a,b=np.asarray(a,float),np.asarray(b,float);n=np.array([-(b-a)[1],(b-a)[0]]);d=(P-a)@n;L=(b-a)@(b-a);o=[]
    for i in np.where(d[:-1]*d[1:]<=0)[0]:
        p=P[i]+(P[i+1]-P[i])*d[i]/(d[i]-d[i+1]);u=(p-a)@(b-a)/L
        if -.05<=u<=1.05:o.append(p)
    return o
def ucurve(h):
    o=[]
    def root(x,y0,y1):
        y=np.linspace(y0,y1,600);P=np.c_[np.full(600,x),y];d=bulge(P)-h(P);i=np.argmax(d<0);return P[i-1]+(P[i]-P[i-1])*d[i-1]/(d[i-1]-d[i])
    a=[root(x,-560,-612) for x in np.linspace(X0,146,12)]
    b=[foot(t,h) for t in np.linspace(-np.pi/2,np.pi/2,181)]
    c=[root(x,-520,-460) for x in np.linspace(146,X0,12)]
    P=np.array(a+b+c);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    f=[UnivariateSpline(s,P[:,i],k=4,s=len(s)*.25**2) for i in(0,1)];Q=np.stack([g(np.linspace(0,s[-1],3000)) for g in f],1);return Q
def near(P,q):return P[np.argmin(np.linalg.norm(P-np.asarray(q),axis=1))]
def offs(P,q,d):
    """point q on curve P moved d to the curve's outside (left of travel is inside for our U curves)"""
    i=np.clip(np.argmin(np.linalg.norm(P-q,axis=1)),1,len(P)-2);T=unit(P[i+1]-P[i-1]);return q+d*np.array([T[1],-T[0]])
RX=[104,150,202,264,330,392,452,510,574,614,647,673,694,709,717.3,720.8];LXc=[104,152,204,264,322,380,436,490,549,587,609,623,637,650,662,671.5]
def compact(c):
    u=np.unique(c.F);m={int(v):i for i,v in enumerate(u)};o=Cage(c.name);o.P=np.array(c.P)[u].tolist();o.F=[[m[v] for v in f] for f in c.F];o.cr={tuple(sorted((m[a],m[b]))):z for (a,b),z in c.cr.items()};o.tag={tuple(sorted((m[a],m[b]))):z for (a,b),z in c.tag.items()};o.co={m[v] for v in c.co};return o
def vth(xy):
    """vertical thickness that gives TH mm square to the surface"""
    xy=np.asarray(xy,float).reshape(-1,2);g=[(base(xy+d)-base(xy-d))/6 for d in(np.array([3.,0]),np.array([0,3.]))];return TH*np.minimum(np.sqrt(1+g[0]**2+g[1]**2),1.7)
def build(pas):
    RG=globals()['RG']-(4 if pas else 0)
    h=h_pas if pas else base
    ro=[RIM[np.argmin(abs(RIM[:,0]-x)),:2] for x in RX];lo=[LIP[np.argmin(abs(LIP[:,0]-x))] for x in LXc]
    re,le=RIM[-1,:2]+[0,1.5],LIP[-1]+[.5,1.8];e=unit(re-le)
    def nrm(C,p,s):i=np.clip(np.argmin(np.linalg.norm(C[:,:2]-p,axis=1)),1,len(C)-2);T=unit(C[i+1,:2]-C[i-1,:2]);return s*np.array([-T[1],T[0]]),T
    mr=[nrm(RIM,p,1)[0]*INS for p in ro];ml=[nrm(LIP,p,-1)[0]*INS for p in lo];mr[0]=np.array([0,INS]);ml[0]=np.array([0,-INS])
    back=np.array([e[1],-e[0]]);back=back*np.sign(-back[1])   # away from the tail end
    ro.append(re);mr.append(nrm(RIM,re,1)[0]*INS+back*INS);lo.append(le);ml.append(nrm(LIP,le,-1)[0]*INS+back*INS)
    N=len(ro);A=np.array(ro)+mr;B=np.array(lo)+ml
    XY=[];KD=[];edge={}
    def node(p,k):XY.append(np.asarray(p,float));KD.append(k);return len(XY)-1
    G=np.zeros((8,N),int)
    for c in range(N):
        a,b=A[c],B[c];W=np.linalg.norm(b-a);s=np.linspace(0,W,800);Q=a+(b-a)*s[:,None]/W;d=ramp(Q)-floor_(Q);j=np.argmax(d<0) if (d<0).any() else 799;nx=min(s[j],W*.8)
        in1=np.array([0,8,(nx-INS-14)*(.55) if not pas else nx-15.,nx-7,nx+7,0,W-17,W]);in1[5]=(in1[4]+in1[6])/2
        if c<=3:in1[5]=max(np.interp(-462,*np.array([Q[:,1],s]))if 1 else 0,0)
        ev=W*np.array([0,.15,.31,.46,.6,.74,.87,1]);w=np.clip((W-80)/90,0,1);w=w*w*(3-2*w);r=w*in1+(1-w)*ev
        for k in range(8):G[k,c]=node(a+(b-a)*r[k]/W,'b')
    F=[];cr=[];cut=None
    def ins(rows,cb,rings,F):
        """rows: id rows (each a list of ids, column 0 on the cut). Replace the block of cells between rows[0] and rows[-1], columns 0..cb by rings and an inner grid."""
        path=list(rows[0][:cb+1])+[r[cb] for r in rows[1:-1]]+list(rows[-1][:cb+1][::-1]);al=[path]+rings
        for p,q in zip(al,al[1:]):
            assert len(p)==len(q),(len(p),len(q))
            for i in range(len(p)-1):F.append([p[i],p[i+1],q[i+1],q[i]])
        return path
    def inner(ring,cb,nr,kind,left=None,rowfix=None):
        I=np.zeros((nr+1,cb+1),int);I[0]=ring[:cb+1];I[nr]=ring[::-1][:cb+1]
        for r in range(1,nr):I[r,cb]=ring[cb+r]
        P=lambda i:XY[i]
        lt=np.linspace(0,1,nr+1) if left is None else np.array(left)
        L=np.array([P(I[0,0])+(P(I[nr,0])-P(I[0,0]))*u for u in lt]);Rr=np.array([P(i) for i in I[:,cb]]);ch=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Rr,axis=0),axis=1))];rt=ch/ch[-1]
        T_=np.array([P(i) for i in I[0]]);B_=np.array([P(i) for i in I[nr]]);cu=lambda X:np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]/np.linalg.norm(np.diff(X,axis=0),axis=1).sum();us=(cu(T_)+cu(B_))/2
        for r in range(1,nr):
            for k in range(cb):
                u=us[k];v=lt[r]*(1-u)+rt[r]*u
                p=(1-u)*L[r]+u*Rr[r]+(1-v)*T_[k]+v*B_[k]-((1-u)*(1-v)*T_[0]+u*(1-v)*T_[-1]+(1-u)*v*B_[0]+u*v*B_[-1])
                if k==0:p[0]=X0
                I[r,k]=node(p,kind)
        return I
    def cells(M,F,skip=lambda r,c:False):
        M=np.asarray(M)
        for r in range(M.shape[0]-1):
            for c in range(M.shape[1]-1):
                if not skip(r,c):F.append([M[r,c],M[r,c+1],M[r+1,c+1],M[r+1,c]])
    TB=8
    if pas:
        cells(G,F,lambda r,c:c<TB and 2<=r<6)
        fr=[];rr=[]
        for c in range(TB):
            q=sorted(hit(TRAY,A[c],B[c]),key=lambda p:p[1]);fr.append(q[0]);rr.append(q[-1])
        fr[0][0]=rr[0][0]=X0
        i0=np.argmin(np.linalg.norm(TRAY-[523,-458],axis=1));i1=np.argmin(np.linalg.norm(TRAY-[526.5,-413.3],axis=1));seg=TRAY[i0:i1+1];tip=list(resample(seg,5))
        foot_=fr+tip+rr[::-1]
        # crest at CR outside, inner ring 11 inside
        fx=lambda p:(p.__setitem__(0,X0),p)[1] if abs(p[0]-X0)<3 else p
        crest=[node(fx(offs(TRAY,p,CR)),'c') for p in foot_];ft=[node(p,'f') for p in foot_];ir=[node(fx(offs(TRAY,p,-11.)),'t') for p in foot_]
        ins([list(G[r]) for r in range(2,7)],TB,[crest,ft,ir],F)
        I=inner(ir,TB,4,'t',left=[0,.30,.60,.80,1])
        # pull row 2 to y=-464 inboard (rear side of the bulge block)
        rowsB=[list(G[1]),list(G[2]),crest,ft,list(I[0]),list(I[1]),list(I[2])]
        cr.append((ft,'tray'))
        drop=set(map(int,G[1][:0]))
        # cells of the inner grid and rings inside the bulge block are removed below
        cells(I,F)
        chain=[G[0,0],G[1,0],G[2,0],crest[0],ft[0],*I[:,0],ft[-1],crest[-1],G[6,0],G[7,0]]
    else:
        cells(G,F);rowsB=[list(G[r]) for r in range(1,6)];chain=list(G[:,0])
    cb=3;blk=set()
    for p,q in zip(rowsB,rowsB[1:]):
        for c in range(cb):blk.add(frozenset(map(int,(p[c],p[c+1],q[c+1],q[c]))))
    n0=len(F);F=[f for f in F if frozenset(map(int,f)) not in blk];assert n0-len(F)==len(blk),(n0-len(F),len(blk))
    U=ucurve(h);S=lambda q:near(U,q)
    if pas:
        dt=dtray(U);m=(U[:,0]>200);pick=lambda v:U[m][np.argmin(abs(dt[m]-v)+100*(U[m][:,1]>-500))]
        tipn=[S([205,-578]),S([222,-562]),pick(CR),pick(0),S([233,-526]),S([222,-505]),S([204,-488])]
    else:tipn=[S([204,-578]),S([222,-562]),S([231,-549]),S([233.4,-534]),S([213,-495])]
    fc=[XY[i] for i in rowsB[0][:cb]];rc_=[XY[i] for i in rowsB[-1][:cb]]
    UF=[U[0],S([146,-597]),S([178,-591])]+tipn+[S([176,-480]),S([143,-483]),U[-1]];UF[0]=np.array([X0,U[0,1]]);UF[-1]=np.array([X0,U[-1,1]])
    uf=[node(p,'h') for p in UF]
    # inner ring: 15 inside, evenly spread along the tip
    ia=[offs(U,p,-RG) for p in UF];k0,k1=cb,cb+len(tipn)-1;ia[k0:k1+1]=list(resample(np.array([offs(U,p,-RG) for p in U[np.argmin(np.linalg.norm(U-UF[k0],axis=1)):np.argmin(np.linalg.norm(U-UF[k1],axis=1))+1:25]]),k1-k0+1));ia[0][0]=ia[-1][0]=X0
    ia=[node(p,'u') for p in ia]
    ins(rowsB,cb,[uf,ia],F);IB=inner(ia,cb,len(rowsB)-1,'u');cells(IB,F)
    if pas:   # recess line now starts at the bulge
        k=[i for i in range(len(tipn)) if tipn[i] is tipn[3]][0];cr=[([uf[cb+3]]+ft[cb:],'tray')]
    else:cr=[]
    cr.append((uf,'bulge'))
    lo_,hi_=chain.index(rowsB[0][0]),chain.index(rowsB[-1][0]);chain=chain[:lo_+1]+[uf[0]]+list(IB[:,0])+[uf[-1]]+chain[hi_:]
    XY=np.array(XY);n=len(XY);Z=np.zeros(n);KD=np.array(KD)
    for k,f in dict(b=h,c=base,f=trayz,t=trayz,h=h,u=bulge).items():
        s=KD==k
        if s.any():Z[s]=f(XY[s])
    if pas:Z[uf[cb+3]]=trayz(XY[uf[cb+3]])[0];Z[uf[cb+2]]=base(XY[uf[cb+2]])[0]
    top=np.c_[XY,Z];bot=np.c_[XY,base(XY)-vth(XY)]
    # outline loop with inward vectors
    bd=[(G[0,c],A[c]-mr[c],mr[c],'r') for c in range(N)]
    for r in range(1,7):
        p=XY[G[r,N-1]];d=((p-le)@back);bd.append((G[r,N-1],p-back*d,back*d,'e'))
    bd+=[(G[7,c],B[c]-ml[c],ml[c],'l') for c in range(N-1,-1,-1)]
    # height of the edge
    P=[];ids={}
    c=Cage('dash pad '+('passenger' if pas else 'driver'))
    T=c.pts(top);Bt=c.pts(bot);sd=[]
    for i,O,m,k in bd:
        q=O+m*2/7;ze=(np.interp(np.argmin(np.linalg.norm(RIM[:,:2]-O,axis=1)),np.arange(6000),RIM[:,2])+1.0) if k=='r' else base(q)[0]
        if k=='r' and i==G[0,N-1]:ze=base(O+m*4/7)[0]
        tv=TH if k=='l' else vth(O+m)[0];zb=base(O+m)[0]-vth(O+m)[0] if k!='r' else ze-tv;zb=min(zb,ze-TH);sd.append(c.pts([[*(O+m*1.6/7),ze],[*O,ze-2.0],[*O,zb+2.2],[*(O+m*1.8/7),zb-.1]]))
    for f in F:c.F.append([T[i] for i in f]);c.F.append([Bt[i] for i in f][::-1])
    R=[[T[b[0]],*s,Bt[b[0]]] for b,s in zip(bd,sd)]
    for p,q in zip(R,R[1:]):
        for j in range(5):c.F.append([p[j],p[j+1],q[j+1],q[j]])
    # flat end at x=X0
    for a,b in zip(chain,chain[1:]):c.F.append([T[a],T[b],Bt[b],Bt[a]])
    for r in (R[0],R[-1]):c.F.append([r[0],r[1],r[4],r[5]]);c.F.append([r[1],r[2],r[3],r[4]])
    loop=[T[i] for i in chain]+R[-1][1:5]+[Bt[i] for i in chain[::-1]]+R[0][1:5][::-1];c.crease(loop,10,closed=True)
    for l,k in cr:c.crease([T[i] for i in l],SH[k],tag=k)
    c.F=[[int(v) for v in f] for f in c.F]
    c.orient('out')
    # make the limit surface run through the measured points (edge rolls and the recess shoulder stay as control points)
    used=np.zeros(len(c.P),bool);used[np.unique(c.F)]=True
    X=np.vstack([top,bot]);hold=np.r_[np.isin(KD,['c','f']),np.zeros(n,bool)];en=[b[0] for b in bd if b[3]=='e'];co_=[G[0,N-1],G[7,N-1]];zonly=np.zeros(2*n,bool);zonly[en]=True;zonly[np.array(en)+n]=True;hold[co_]=True;hold[np.array(co_)+n]=True
    P=np.array(c.P);keep=np.where(used)[0];cc_=compact(c);L=limit(cc_,2)[2][:len(keep)];nn=int(used[:2*n].sum());kk=keep[:nn];L=L[:nn]
    for _ in range(ITER):
        d=X[kk]-L@P[keep];d[hold[kk]]=0;d[zonly[kk],:2]=0;P[kk]+=d
    # least squares on the heights: dense limit points onto the measured surfaces (evens out the poles)
    T4=limit(cc_,3);TT,Qf,root=T4[2],T4[4],T4[5];m_=TT.shape[0];typ=np.zeros(m_,int);kd=lambda f:{KD[bk[v]] for v in f};bk={int(T[i]):i for i in range(n)}
    code={}
    for j,f in enumerate(cc_.F):
        o=[int(keep[v]) for v in f]
        if not all(v in bk for v in o):code[j]=0;continue
        q=kd(o);code[j]=3 if 'u' in q else 0 if {'c','f'}<=q else 2 if q&{'f','t'} else 1
    rk=np.array([code[r] for r in root])
    for v in (1,2,3):
        typ[Qf[rk==v].ravel()]=v
    for v in (0,):typ[Qf[rk==v].ravel()]=0
    W3=TT@P[keep];s=np.where(typ>0)[0];fz=np.zeros(m_)
    for v,f in ((1,base),(2,trayz),(3,bulge)):
        q=typ==v
        if q.any():fz[q]=f(W3[q,:2])
    if pas:s=s[(dtray(W3[s,:2])<-.5)|(typ[s]!=2)]
    du=cKDTree(U).query(W3[s,:2])[0];we=np.where(du<2.5,.05,1.)
    fr_=np.where((kk<n)&~hold[kk])[0];A_=TT[s];res=fz[s]-W3[s,2];D_=sp.diags(we);M=D_@A_[:,fr_];nf=len(fr_)
    ok=np.zeros(m_);ok[s]=we;E_=np.vstack([Qf[:,[0,1]],Qf[:,[1,2]],Qf[:,[2,3]],Qf[:,[3,0]]]);E_=E_[(typ[E_[:,0]]==typ[E_[:,1]])&(ok[E_]>.5).all(1)];ln=np.linalg.norm(W3[E_[:,0],:2]-W3[E_[:,1],:2],axis=1);RF=fz-W3[:,2]
    G_=sp.diags(GW/ln)@(TT[E_[:,0]]-TT[E_[:,1]])[:,fr_];rg=GW/ln*(RF[E_[:,0]]-RF[E_[:,1]])
    dz=spsolve((M.T@M+G_.T@G_+RID*sp.eye(nf)).tocsc(),M.T@(we*res)+G_.T@rg);print('slope rms',(np.sqrt(np.mean(rg**2))/GW).round(4),(np.sqrt(np.mean((rg-G_@dz)**2))/GW).round(4));P[kk[fr_],2]+=dz
    print('height fit rms before/after',np.sqrt((we*res)@(we*res)/len(s)).round(3),np.sqrt(np.mean((we*res-M@dz)**2)).round(3),'max move',abs(dz).max().round(2))
    c.P=P.tolist();return compact(c)
import os
SH=dict(tray=10,bulge=3);ITER=2;RID=.02;GW=8.;RG=float(os.environ.get('RG',20));SH['bulge']=int(os.environ.get('SB',3))
if __name__=='__main__':
    p=int(sys.argv[1]);c=build(p);c.weld(1e-6) if 0 else None;print(quality(c))
    tg=trimesh.util.concatenate([PASm if p else DRV,flip(load('dashPad_a.blkleather_mgl',pieces=[2])) if p else load('dashPad_a.blkleather_mgl',pieces=[3])])
    if 'q' in sys.argv:
        X,Tri,*_=limit(c);print('selfx',selfx(X,Tri));
    sheet(c,tg,'pad.png',views=((-.3,.9,.7),(0,0,1),(.6,.7,.35)),size=(860,560))
    if 'z' in sys.argv:
        r=[]
        L_=[((190,-530,595),200,(-.3,.8,.8)),((190,-530,595),200,(0,0,1)),((560,-430,590),200,(-.2,.6,.8)),((690,-290,600),160,(-.3,.7,.6))] if not p else [((190,-530,595),200,(-.3,.8,.8)),((190,-530,595),200,(0,0,1)),((520,-430,590),200,(-.2,.6,.8)),((520,-430,590),200,(0,0,1))]
        for ctr,w,v in L_:
            r.append(np.vstack([np.asarray(sheet(c,None,'/tmp/x.png',views=(v,),size=(660,480),crop=(ctr,w)))]))
        from PIL import Image;Image.fromarray(np.hstack(r)).save('padz.png')
