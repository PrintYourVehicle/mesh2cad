from itk import *
import sys
from tunnel import LIPE
from arch import flips
G='console';L='CenterConsoleStructure_a.blkleather_mgl'
F=np.array([401.,263.]);d1=unit((89,132));P1=np.array([490.,395.])
TIP=np.array([441.3,90.4]);Q1=np.array([523.7,273.6]);Q2=np.array([640.,565.])
UP=[(121.5,0),(129,-1.),(131.8,-7),(129,-11.5),(129.8,-16)]
def build(rh=40.5):
    c=Cage('console backrest');H=54;cx=57.7;sc=87.3;t=np.tan(np.radians(22.5))*H
    S=[0,sc-H,sc-t,sc,sc+t,sc+H];prof=[F+d1*s for s in S]+[P1,np.array([519.,446.6]),np.array([550.,501.7]),np.array([581.,556.8]),np.array([600.,590.6]),np.array([645.4,607.3])]
    prof=np.array(prof);n=len(prof);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]
    out=resample([TIP,Q1,Q2],at=(arc/arc[-1])**.95)
    rows=[]
    for i,(p,a) in enumerate(zip(prof,arc)):
        T=d1 if i<7 else unit(prof[min(i+1,n-1)]-prof[i-1]);N=np.array([-T[1],T[0]]);w=np.interp(a,[0,34,87,141,170],[0,.38,.7,.95,1]);lip=[]
        for (x0,h0),(x1,h1) in zip(LIPE,UP):
            x=(1-w)*x0+w*x1;h=(1-w)*h0+w*h1
            q=(np.array([401-h0*.53,F[1]+h0]) if i==0 else np.array([p[0],p[1]+h]) if i==n-1 else p+N*h);lip.append((x,*q))
        e=np.array(lip[-1][1:]);xo=np.interp(out[i][1],[90,273.6,600],[137.3,131.2,130.9]);xl=lip[-1][0]
        fl=[(xl*.5+xo*.5+(0 if i==0 else .3),*(e*.5+out[i]*.5)),(xo,*out[i])]
        half=[(x,*p) for x in(cx-t,cx,cx+t,cx+H)]+lip+fl
        rows.append([(-x,y,z) for x,y,z in half[::-1]]+[(0,*p)]+half)
    X=np.array(rows);m=X.shape[1];mid=m//2
    I=np.array(c.pts(X)).reshape(n,m);sk={(i,j) for i in range(1,5) for j in list(range(mid,mid+4))+list(range(mid-4,mid))}
    c.faces(I,skip=sk);f=circle_scale(16);Nn=np.array([0,-d1[1],d1[0]]);ctr=F+d1*sc
    for j0,s in((mid,1),(mid-4,-1)):
        ring=[I[1,j] for j in range(j0,j0+4)]+[I[i,j0+4] for i in range(1,5)]+[I[5,j] for j in range(j0+4,j0,-1)]+[I[i,j0] for i in range(5,1,-1)]
        C=np.array([s*cx,*ctr]);A=np.radians(225+22.5*np.arange(16));r=c.pts([C+f*rh*(np.cos(a)*np.array([1,0,0])+np.sin(a)*np.array([0,*d1])) for a in A]);c.faces([ring,r],wrap_v=True)
    c.corner([I[0,0],I[0,-1],I[-1,0],I[-1,-1]])
    c.weld(1e-6);c.orient(lambda p:(0,-.83,.56) if abs(p[0])<100 else (0,0,0));return c
if __name__=='__main__':
    c=build();print(quality(c));m=load(L,pieces=[0]);ce=m.triangles_center;m.update_faces((ce[:,1]>401)|(m.triangles[:,:,1].min(1)>400));m.remove_unreferenced_vertices()
    if len(sys.argv)>1:
        print(deviation(c,m));X,T,*_=limit(c);print('selfx',selfx(X,T));flips(c);s=thicken(c,3.);X,T,*_=limit(s);print('solid',selfx(X,T))
        sheet(c,m,'out/back.png',views=('front34',(.5,-.8,.5),'left'));sheet(c,m,'out/back_c.png',views=((.8,-.6,.5),(.9,-.2,.1),(.7,.6,.3)),crop=((120,420,290),150))
        sheet(c,m,'out/back_d.png',views=((.8,-.6,.5),(.9,-.2,.1),(0,-.83,.56)),crop=((60,600,570),260))
    else:save(c,G,target=m,solid=3.,material='leather',views=('front34',(.5,-.8,.5),'left'),notes='The two openings are true circles r=40.5 about the bezel axes (game: 20-gon r=44.2, same as the bezel edge), so the bezels overlap the leather by 3.7 mm. Lower edge meets the console tunnel point for point.')
