from itk import *
import sys
G='console';L='CenterConsoleStructure_a.blkleather_mgl'
RIM=np.array([(-216.2,648),(-221.2,640),(-228.8,624),(-245.6,597.6),(-281.5,536.6),(-317.3,475.5),(-340.2,435),(-353.2,410.8),(-360.2,388),(-362,367.3),(-358.9,348.8),(-351.7,333),(-341.6,320),(-326.7,308.4),(-305,296.6),(-292,289.5),(-280,284.8)])
BOT=np.array([(-657,328),(-612,317),(-560,305),(-495,290),(-431,277),(-380,270.5),(-340,266.5),(-309,263.8),(-280,262)])
FR0=np.array([-620.,604.]);NOT=np.array([-456.,429.]);TIP=np.array([-657.,328.])
from scipy.interpolate import splprep,splev
_s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(RIM,axis=0),axis=1))];_t=splprep(RIM.T,u=_s,s=6.0)[0]
rim=lambda s:np.array(splev(s,_t));rtan=lambda s:unit(np.array(splev(s,_t,der=1)))
def s_at(y):
    q=np.linspace(_s[10],_s[-1],2000);Y=np.array(splev(q,_t))[0];return q[np.argmin(abs(Y-y))]
# column data at the top: y of the interior columns and top height profile (control values)
YT=[-560,-502,-479,-441,-414,-330];ZP=np.array([(-632,619.8),(-560,622.2),(-502,623.8),(-479,625.2),(-441,637.4),(-414,639.6),(-330,643.4),(-206,647.6)])
zt=lambda y:np.interp(y,ZP[:,0],ZP[:,1])
W=131.;TH=15.
def roll(d,h=TH,back=24):   # (inward a, depth b): support, start, two apex points, inner start, inner end
    return [(24,0),(8,0),(-.6,1.6),(-.6,h-1.6),(8,h),(back,h)]
def side(ycut):
    """rows from below the bend down to the bottom; each row = list of (x_depth,y,z) columns front -> rear roll"""
    se=s_at(ycut);sn=_s[7]+6
    ss=[42,85,130,180,sn];lf=[.12,.36,.62,.88,1.]
    k=5;ss+=list(np.linspace(sn,se,k+1)[1:]);lD=[.11,.36,.62,.83,1.]
    rows=[]
    ftop=(np.array([-625.,*YT])+625)/(-242+625);funi=np.arange(7)/7
    for i,s in enumerate(ss):
        last=i==len(ss)-1
        left=FR0+(NOT-FR0)*lf[i] if i<5 else NOT+(TIP-NOT)*lD[i-5]
        p=rim(s);t=rtan(s);inn=np.array([t[1],-t[0]]);inn=inn*np.sign(-inn[0]) if abs(inn[0])>.2 else inn*np.sign(-inn[1]) 
        if last:
            zb=np.interp(p[0],BOT[:,0],BOT[:,1]);H=p[1]-zb;R=[]
            for (a,b) in roll(0):
                aa=H if (a>=20 and b==0) else min(H,a) if a>=20 else a*min(1,H/24);R.append((b,p[0],p[1]-aa))
            sup=np.array([p[0],zb]);A=resample(BOT[BOT[:,0]<p[0]].tolist()+[sup.tolist()],n=8)[:-1];row=[(0,*q) for q in A]
        else:
            # near the cut the support line must stay above the bottom edge
            R=[(b,*(p+inn*a)) for a,b in roll(0)];sup=np.array(R[0][1:]);w=min(1,i/4);f=(1-w)*ftop+w*funi
            row=[(0,*(left+(sup-left)*q)) for q in f]
        rows.append(row+R)
    return rows
def flips(c):
    X,T,_,_,Q,root=limit(c);n=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-30;import collections as C
    e={};b=[]
    for i,t in enumerate(T):
        for p,q in zip(t,np.roll(t,-1)):
            k=(min(p,q),max(p,q))
            if k in e:
                if n[e[k]]@n[i]<0:b.append(X[t].mean(0).round(1).tolist())
            else:e[k]=i
    print('flipped neighbours',len(b),b[:6])
def build():
    c=Cage('console front arch');M=[]
    def toprow(x):
        yr=np.interp(x,[0,48,87,109,131],[-206.8,-207.8,-210.5,-213,-216.2]);yf=np.interp(x,[0,50,90,109,131],[-630,-628,-626,-626,-634]);m=np.interp(x,[80,131],[1,1.155])
        r=[(yf,zt(yf))]+[(y,zt(y)) for y in YT]
        z0=zt(yr-20)+.3
        for a,b in [(24,0),(8,0),(-.6,1.2),(1.5,9.5),(12,13.5),(57,25.5)]:
            r.append((yr-m*a,(zt(yr-m*a) if b==0 else z0-b)))
        return r
    for s,cut in((-1,-330.),(1,-281.)):
        R=side(cut);S=[[(s*(W-d),y,z) for d,y,z in r] for r in R]
        # bend row: control corner
        t=toprow(131);cr=[]
        dp=[0]*8+[0,1.6,TH-1.6,TH,TH]
        for (y,z),d in zip(t,[0]*8+[0,1.6,TH-1.6,TH,TH]):cr.append((s*(W-d),y,z))
        # inner end of the return: blend a so the corner is not twisted
        cr[-1]=(s*(W-TH),t[-1][0]+10,t[-1][1]+3)
        T=[[(s*(x-d*0),y,z) for y,z in toprow(x)] for x in(93,47)]
        T[0][-1]=(s*90,*toprow(93)[-1]);
        M.append([cr]+S if 0 else (T,cr,S))
    (Tm,cm,Sm),(Tp,cp,Sp)=M
    rows=Sm[::-1]+[cm]+Tm+[[(0,y,z) for y,z in toprow(0)]]+Tp[::-1]+[cp]+Sp
    X=np.array(rows);I=c.grid(X);n=len(rows);k=7
    for r,s in((0,1),(n-1,-1)):
        c.corner([I[r,0],I[r,k],I[r,-1]])
    c.orient(lambda p:(np.sign(p[0])*1.,0,0) if p[2]<560 and abs(p[0])>125 else (0,0,1 if p[2]>0 and p[1]<-260 else 0))
    return c
def target():
    m=load(L,pieces=[1]);ce=m.triangles_center;k=np.where(ce[:,0]>0,ce[:,1]<-281,ce[:,1]<-330)|(ce[:,2]>330);m.update_faces(k);m.remove_unreferenced_vertices();return m
if __name__=='__main__':
    c=build();print(quality(c));m=target()
    if len(sys.argv)>1:
        print(deviation(c,m));X,T,*_=limit(c);print('selfx',selfx(X,T));flips(c);s=thicken(c,3.);X,T,*_=limit(s);print('solid',selfx(X,T))
        sheet(c,m,'out/arch.png',views=('front34','rear34','left'));sheet(c,m,'out/arch_c.png',views=((-.8,-.8,.5),(.9,.5,.3),(-.8,.5,.3)),crop=((0,-430,460),420))
    else:save(c,G,target=m,solid=3.,material='leather',views=('front34','rear34','left'),notes='Bridge that carries the gauge stack. Ends under the two clip bands. Rolled edge round the opening is one continuous smooth roll.')
