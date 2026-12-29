from common import *
import sys,json as J
from scipy.ndimage import gaussian_filter1d
C=load('doorCardLF_a.chrome',pieces=[0]);RU=load('doorCardLF_a.rubbertrim')
S_,fi=trimesh.sample.sample_surface(C,150000,seed=2);nx=C.face_normals[fi,0]
face=S_[np.abs(nx)>.75];kf=cKDTree(face[:,1:]);allk=cKDTree(S_[:,1:])
card=Cage.of(J.load(open('card.json')))
def offs(P,d):   # offset a polyline outward (to its left when walking the loop clockwise, see side())
    t=np.gradient(P,axis=0);t/=np.hypot(*t.T)[:,None];return P+np.c_[t[:,1],-t[:,0]]*np.asarray(d)[...,None]*SG
# loop: front edge up, top to the horn tip, tip edge, rear down, bottom forward
FB,FT,TT_,RT,RB=np.array([-479.2,203.7]),TOP[0],TOP[-1],REAR[-1],bottom[1]
sides=dict(front=resample(np.array([FB,FT]),200),top=TOP,tip=resample(np.array([TT_,RT]),30),rear=REAR[::-1],bottom=resample(np.array([RB,FB]),300))
SG=-1 if True else 1
o_out=dict(front=lambda P:np.full(len(P),8.4),top=lambda P:np.interp(P[:,0],[380,520],[8.4,9.8]),tip=lambda P:np.full(len(P),6.5),rear=lambda P:np.interp(P[:,0],[380,450,560,700],[4.5,3.9,3.6,3.2]),bottom=lambda P:np.full(len(P),7.4))
o_in=dict(front=-5.,top=.15,tip=-3.,rear=-5.,bottom=-5.)
# check the sign: outward must leave the panel
if OUT.contains(Point(*offs(sides['top'],np.full(len(TOP),3.))[300])):SG=1
def isect(A,B):
    a=LineString(ext(A));b=LineString(ext(B));p=a.intersection(b);assert not p.is_empty;p=p if p.geom_type=='Point' else list(p.geoms)[0];return np.array([p.x,p.y])
def ext(P,l=25):return np.vstack([P[0]+unit(P[0]-P[3])*l,P,P[-1]+unit(P[-1]-P[-4])*l])
names=list(sides);outc={k:offs(P,o_out[k](P)) for k,P in sides.items()};inc={k:offs(P,np.full(len(P),o_in[k]) if k not in('front','rear') else np.interp(P[:,0],[640,690],[-5,-3]) if k=='rear' else np.interp(P[:,1],[511,523],[-5,.15])) for k,P in sides.items()}
mid={k:offs(P,(o_out[k](P)+ (0 if k=='top' else -1))*.5) for k,P in sides.items()}
# stations (fractions of each side, corners excluded)
top_y=[-410,-345,-285,-248,-222,-196,-170,-155,-147.5,-139,-122,-60,60,180,300,385,440,480,515]
tl=LineString(TOP);f_top=[tl.project(Point(y,np.interp(y,TOP[:,0],TOP[:,1])))/tl.length for y in top_y];f_top+=list(np.linspace(f_top[-1],1,8)[1:-1])
fr=dict(front=[.03,.25,.5,.75,.9,.945,.97,.987],top=[.018]+f_top,tip=[.5],rear=[.035,.12,.25,.38,.5,.62,.74,.86,.97],bottom=[.02,.18,.36,.54,.72,.88,.985])
def measure(k):
    P=mid[k];O=outc[k];x=np.array([np.median(face[kf.query(p,12)[1]][:,0]) for p in P])
    e=np.array([(lambda q:S_[q][:,0].max() if q else np.nan)(allk.query_ball_point(p,3.5)) for p in O])
    t=np.linspace(0,1,len(P));g=lambda v:np.interp(t,t[~np.isnan(v)],v[~np.isnan(v)]);return g(x),g(e)
from numpy.polynomial import polynomial as Po
ST=[]        # (inner yz, outer yz, xf, xe, kind, corner)
prevs=names[-1:]+names[:-1]
MX={}
def lin_end(v,s,a,b):       # replace the last a mm (measured near the tip, where both rails mix) by the line fitted over a..b mm
    d=s[-1]-s;m=(d>a)&(d<b);c=np.polyfit(d[m],v[m],1);w=np.clip((a+25-d)/25,0,1);w=w*w*(3-2*w);return v*(1-w)+np.polyval(c,d)*w
for k in('top','rear','front','bottom'):
    P=sides[k];x,e=measure(k);t=np.linspace(0,1,len(P));s_=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    if k=='top':x=lin_end(x,s_,45,130);e=lin_end(e,s_,45,130);x=gaussian_filter1d(x,18,mode='nearest');e=gaussian_filter1d(e,18,mode='nearest')
    elif k=='rear':
        le=lin_end(B(P)[::-1],s_[-1]-s_[::-1],30,110)[::-1];x=lin_end(x[::-1],s_[-1]-s_[::-1],60,150)[::-1];e=lin_end(e[::-1],s_[-1]-s_[::-1],60,150)[::-1]
        x=np.polyval(np.polyfit(t,x,5),t);e=np.polyval(np.polyfit(t,e,5),t);print('rear face-leather',(x-le).min().round(2),(x-le).max().round(2));x=le+3.15+np.logaddexp(0,(x-le-3.15)*1.5)/1.5;x=le+5.5-np.logaddexp(0,(5.5-(x-le))*-1.5)/1.5;x=gaussian_filter1d(x,12,mode='nearest')
    else:
        m=(t>.04)&(t<.96);x=np.maximum(np.polyval(np.polyfit(t[m],x[m],1),t),B(P)+3.15);e=np.polyval(np.polyfit(t[m],e[m],1),t)
    MX[k]=(x,e)
print('tip x: top',MX['top'][0][-1].round(1),MX['top'][1][-1].round(1),'rear',MX['rear'][0][0].round(1),MX['rear'][1][0].round(1))
g_=np.linspace(0,1,len(sides['tip']));MX['tip']=tuple(MX['top'][q][-1]*(1-g_)+MX['rear'][q][0]*g_ for q in(0,1))
for k,pk in zip(names,prevs):
    P=sides[k];x,e=MX[k];t=np.linspace(0,1,len(P))
    x0=x[0];e0=e[0]
    if ST:x0=(x[0]+last[0])/2 if k!='top' else x[0];e0=(e[0]+last[1])/2
    ST.append([isect(inc[pk],inc[k]),isect(outc[pk],outc[k]),x0,e0,k,True]);last=(x[-1],e[-1])
    for f in fr[k]:
        ST.append([resample(inc[k],at=[f])[0],resample(outc[k],at=[f])[0],np.interp(f,t,x),np.interp(f,t,e),k,False])
def ring(s):
    I,O,xf,xe,k,co=s;w=O-I;L=np.hypot(*w);u=w/L;sl=-.6*(co and k in('tip','rear'));g=lambda q,x:[x+sl*((I+w*q)[1]-857.),*(I+w*q)];tp=k=='top' or (k=='tip' and co);xe=max(xe,xf+12);fi=1-1.8/L*(1 if not co else 1.25)
    b=.38*7.8/L if not tp else .0
    q0=max(0,1-7.9/ L) if not tp else 0       # visible band is the same 8 mm everywhere
    r=[g(0,xf+(4.6 if tp else 2.0)),g(0,xf+(3.2 if tp else .25)),g(q0+(1-q0)*.30 if tp else max(q0,.0)+(1-q0)*.30,xf-.1),g(q0+(1-q0)*.72,xf-.1),g(1,xf+.9),g(1,xf+3.6),g(1,(xf+3.6+xe)/2),g(1,xe),g(fi,xe),g(fi,(xf+4+xe)/2),g(fi,xf+4.6 if tp else xf+3.0)]
    return r
def rails(R,stops):
    """control rings whose limit curve passes through the given rings along the sweep (sections keep their control shape)"""
    R=np.array(R,float);m=len(R);Q=R.copy()
    for a,b in stops:
        idx=[i%m for i in range(a,b+1)];n=len(idx)
        if n<3:continue
        X=R[idx];q=X.copy()
        for _ in range(12):
            d=np.zeros_like(X);t=np.zeros_like(X);d[1:-1]=X[1:-1]-(q[:-2]+4*q[1:-1]+q[2:])/6;t[1:-1]=X[2:]-X[:-2]
            u0=X[1:-1]-X[:-2];u1=X[2:]-X[1:-1];l0=np.linalg.norm(u0,axis=2,keepdims=True);l1=np.linalg.norm(u1,axis=2,keepdims=True);t[1:-1]=u0/l0**2+u1/l1**2;t[1:-1]/=np.linalg.norm(t[1:-1],axis=2,keepdims=True)
            q+=d-(d*t).sum(2,keepdims=True)*t
        Q[idx]=q
    return Q
def trim():
    c=Cage('door trim left');R=[ring(s) for s in ST];m=len(R);co=[i for i,s in enumerate(ST) if s[5]];R=rails(R,[(a,b if b>a else b+m) for a,b in zip(co,co[1:]+co[:1])]);I=c.grid(R,wrap_u=True,wrap_v=True)
    for j in(0,7,8):c.crease(I[:,j],10,closed=True)
    for i,s in enumerate(ST):
        if s[5]:c.crease(I[i],10,closed=True)
    c.orient('out');return c,C
# ---------------- window seal
def seal():
    c=Cage('door window seal left');t=np.linspace(0,1,len(TOP));x,e=measure('top');s0=tl.project(Point(-60,616.7));L=tl.length
    e=lin_end(e,t*tl.length,45,130);e=gaussian_filter1d(np.pad(e,60,mode='reflect',reflect_type='odd'),14)[60:-60];base=ext(TOP,1);lp=tl
    line=np.vstack([[[-180.,617.15]],TOP[(TOP[:,0]>-120)]]);sl=LineString(line);W=resample(line,700);nn=np.gradient(W,axis=0);nn/=np.hypot(*nn.T)[:,None];nn=np.c_[-nn[:,1],nn[:,0]]
    xe=np.interp([tl.project(Point(*p)) for p in W],t*L,e);a=np.argmax(W[:,0]>-90);b=np.argmax(W[:,0]>-20);sl_=(xe[b]-xe[a])/(W[b,0]-W[a,0]);xe[:a]=xe[a]+sl_*(W[:a,0]-W[a,0])
    oo=np.interp(W[:,0],[380,520],[8.4,9.8])+.3;H=np.interp(W[:,0],[-180,400,520,700],[1.03,1.0,1.5,1.42]);H=gaussian_filter1d(H,25,mode='nearest')
    sec=[(-.9,.6),(1.3,-1.2),(2.8,.3),(4.7,5),(6.15,8.6),(5.6,10.3),(2.6,12.6),(-1.2,14.6),(-2.0,13.4),(.7,11.0),(2.6,8.3),(1.7,4.3)]
    fs=np.r_[0,.012,.08,.18,.28,.38,.46,.53,.59,.65,.71,.77,.83,.89,.95,.99,1.]
    R=[]
    for f in fs:
        i=int(round(f*(len(W)-1)));R.append([[xe[i]+q,*(W[i]+nn[i]*(oo[i]+p*H[i]))] for p,q in sec])
    R=rails(R,[(0,len(R)-1)]);I=c.grid(R,wrap_v=True)
    # flat ends: the C-shaped section closed with a strip of quads (outside row to inside row)
    n=12
    for r,fl in((I[0],False),(I[-1],True)):
        c.crease(r,10,closed=True)
        # outside points 1..7, inside points 0,11,10,9,8  -> ladder
        lad=[(1,2,11,0),(2,3,10,11),(3,4,9,10),(4,5,6,9),(9,6,7,8)]
        for q in lad:c.F.append([int(r[j]) for j in q])
    c.orient('out');return c,RU
if __name__=='__main__':
    for k in sys.argv[2:]:
        c,tg=dict(trim=trim,seal=seal)[k]();J.dump(c.json(),open(f'{k}.json','w'))
        if sys.argv[1]=='t':
            X,Tri,*_=limit(c,3);print(k,quality(c),'selfx',selfx(X,Tri),deviation(c,tg,5000));sheet(c,tg,f't_{k}.png',((-1,0,0),(-.8,.9,.7),(-.8,-.9,.3)),size=(800,600))
        else:save(c,'doors',target=tg,mirror_copy=True,material=dict(trim='chrome',seal='rubber')[k],views=((-1,0,0),(-.8,.9,.7),(-.8,-.9,.3)),notes=dict(trim='One closed solid ring of constant section with mitred corners; face depth and flange depth follow the mesh, smoothed. The loose 19 mm2 chrome scrap of the left source mesh is ignored (it exists only on the left).',seal='Lip seal with a constant C section; closed solid.')[k])
