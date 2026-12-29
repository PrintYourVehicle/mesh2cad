from itk import *
import sys
G='console'
def rev(c,prof,o,a,n=16,sharp={},capbot=True,captop=True,dome=0,dbot=0,ref=(0,0,1)):
    """closed solid of revolution: prof bottom->top; ends closed with cap grids. c: Cage to add to"""
    t=Cage('t');I=t.revolve(prof,o,a,n=n,sharp=sharp,ref=ref)
    if capbot:t.cap(I[0],dome=dbot)
    if captop:t.cap(I[-1],dome=dome)
    t.orient('out');c.add(t);return c
def torus(c,prof,o,a,n=16,sharp={}):
    t=Cage('t');t.revolve(prof,o,a,n=n,sharp=sharp,wrap_u=True);t.orient('out');c.add(t);return c
def dome_rows(R,h0,H,k=(.94,.78,.52,.26)):
    # spherical cap of height H over radius R, rim height h0
    rho=(R*R+H*H)/(2*H);return [(R*f,h0+np.sqrt(rho*rho-(R*f)**2)-(rho-H)) for f in k]
def domefit(t,o,a,rfit,hs,free):
    """least squares: move the free control points along the axis so the LIMIT surface inside radius rfit lies on height hs(r^2)"""
    from scipy.sparse.linalg import lsqr
    X,_,T,_,_,_=limit(t,3);a=unit(a);P=np.array(t.P);d=X-o;h=d@a;r2=(d*d).sum(1)-h*h;top=h>np.median([(P[v]-o)@a for v in free])-6
    w=np.asarray(T.tocsr()[:,free].sum(1)).ravel();k=np.where((r2<rfit**2)&top&(w>.02))[0];A=T.tocsr()[k][:,free];dh=lsqr(A,hs(r2[k])-h[k],atol=1e-12,btol=1e-12,iter_lim=4000)[0]
    for v,x in zip(free,dh):t.P[v]=(P[v]+a*x).tolist()
    h=(np.asarray(T@np.array(t.P))-o)@a;print('dome fit: max error',abs(h[k]-hs(r2[k])).max().round(4),'mm')
def revdome(c,prof,o,a,R,h0,H,n=16,sharp={},k=(.8,.55,.3),rfit=1.):
    """closed revolve with a spherical top (cap of height H over radius R at height h0), fitted on the final surface"""
    a=unit(a);o=np.asarray(o,float);rho=(R*R+H*H)/(2*H);hs=lambda r2:h0+H-rho+np.sqrt(np.maximum(rho*rho-r2,0))
    t=Cage('t');P=list(prof)+[(R*q,hs((R*q)**2)) for q in k];I=t.revolve(P,o,a,n=n,sharp=sharp);t.cap(I[0]);g=t.cap(I[-1])
    m=len(prof);free=sorted({int(v) for v in np.unique(g)}|{int(v) for i in range(m,len(P)) for v in I[i]});domefit(t,o,a,R*rfit,hs,free)
    t.orient('out');c.add(t);return c
B='CenterConsoleBezels_a.';C='CenterConsoleStructure_a.';H='shifterAssy_a.'
def go(which):
    w=lambda k:which in('all',k)
    if w('rear'):
        a=unit((0,-.826,.5637));o=np.array([57.7,449.9,335.35])  # on the leather
        c=torus(Cage('console rear vent bezel left'),[(36,8.6),(40,8.6),(44.2,8.6),(44.2,5),(44.2,0),(40.5,0),(38.5,0),(38.5,-8),(38.5,-14.5),(36,-14.5),(36,-3)],o,a,sharp={0:3,2:3,4:3,6:10,8:10,9:10})
        save(c,G,target=load(C+'chrome',pieces=[1]),mirror_copy=True,material='chrome',views=((-.5,-.8,.6),'left','rear34'),notes='20-gon rings of the game mesh made true circles about their measured axis; back of the ring closed.')
        t=load(C+'metalpainted_001',pieces=[1]);P=t.vertices;c0=None
        b=(-.0,-.471,.882);V=P@unit(b);lo=P[V<V.mean()];hi=P[V>V.mean()];c0,n0,r0,_=fit_circle(np.unique(lo.round(2),axis=0));c1,n1,r1,_=fit_circle(np.unique(hi.round(2),axis=0));print(c0,n0,r0,c1,n1,r1)
        n0=n0*np.sign(n0[2]);h=(c1-c0)@n0;print('h',h,'centre offset',c1-c0-h*n0)
        rr=35.8;c=Cage('console rear vent disc left')
        c=rev(c,[(24,0),(rr-1.5,0),(rr,.8),(rr,h*.55),(34.3,h),(32,h),(24,h)],c0,n0,sharp={4:3});save(c,G,target=t,mirror_copy=True,material='metal',views=((-.5,-.8,.6),'left','rear34'),notes='Closed solid; 0.2 mm smaller than the bezel bore so the disc is free to tilt.')
        c=Cage('console rear vent back plate left');rev(c,[(24,-16.4),(35.9,-16.4),(35.9,-14.6),(24,-14.6)],o,a,sharp={1:10,2:10});save(c,G,target=load(C+'exhausthole',pieces=[1]),mirror_copy=True,material='plastic',views=((-.5,-.8,.6),'left'),notes='The flat dark backing behind the disc, as a 1.8 mm plate.')
    if w('side'):
        o=(0,-489.9,248.15);a=(1,0,0)
        c=torus(Cage('console side vent bezel left'),[(31.4,139.0),(33.0,141.2),(35.2,142.3),(37.45,141.2),(37.45,136),(37.45,130.4),(34.5,130.4),(31.4,130.4)],o,a,sharp={1:2,2:1,3:3,5:10,7:10})
        save(c,G,target=load(C+'blkplastic_lgl',pieces=[0]),mirror_copy=True,material='plastic',views=((.8,-.5,.3),'left',(.2,-1,.1)),notes='16-gon made a true circle.')
        c=Cage('console side vent disc left');revdome(c,[(22,132.5),(31.2,132.5),(31.2,136),(31.2,139.7)],o,a,31.2,139.7,4.4,sharp={1:10,3:10})
        save(c,G,target=load(C+'blkplastic_rough',pieces=[0]),mirror_copy=True,material='plastic',views=((.8,-.5,.3),'left',(.2,-1,.1)),notes='The game disc is a 16-sided cone with one centre point; modelled as the shallow dome it stands for. Ribbed label patch left out.')
    if w('knobs'):
        # two pull knobs: tilted front one, upright rear one
        for nm,o,a,base,kn,bs,ks in(('front',(-82.05,-244.83,260.47),(0,.075,.997),[(7,-3),(11.12,-3),(11.12,0),(9.31,6.9),(8,6.9),(5.2,6.9)],(5.54,2.6,6.1,23.2,13.05,26.55,12.42,27.6),(4,),(0,1)),
                                    ('rear',(-82.06,-65.83,259.35),(0,0,1),[(11,-2),(18.07,-2),(18.07,.2),(15.51,7.1),(12.08,7.2),(8.6,13.7),(7,13.7),(4.6,13.7)],(5.12,11.4,7.0,30.4,12.95,33.9,12.4,35.0),(1,),(2,3))):
            c=rev(Cage(f'console pull knob {nm} base'),base,o,a,n=12,sharp={i:(3 if i>1 else 10) for i in range(1,len(base)-2)});save(c,G,target=load(B+'chrome',pieces=list(bs)),material='chrome',views=((-.6,-.6,.6),'left','top'),notes='Closed solid.')
            r0,h0,r1,h1,R,h2,R2,h3=kn
            p=[(r0*.6,h0),(r0,h0),(r0,(h0+h1)/2),(r1,h1-.6),(8.5,h1),(R-.4,h1),(R,h1+.8),(R,h2-.5),(R2,h2+.35)]
            p=[(r0*.6,h0),(r0,h0),(r0*.6+r1*.4,(h0+h1)/2),(r1,h1-1.6),(r1,h1),(9,h1),(R-.4,h1)]+p[6:];c=revdome(Cage(f'console pull knob {nm}'),p,o,a,R2,h2+.35,1.5,n=12,sharp={1:10,4:3,6:2},rfit=.8);save(c,G,target=load(B+'metalpainted_001',pieces=list(ks)),material='metal',views=((-.6,-.6,.6),'left','top'),notes='Stem and head one closed solid.')
    if w('buttons'):
        c=Cage('console tunnel buttons');t=load(C+'chrome',pieces=[2,3])
        for x,z in((51.05,260.8),(-49.75,260.85)):revdome(c,[(6,-.8),(9.05,-.8),(9.05,.1),(8.5,1.25)],(x,-21.85,z),(0,0,1),8.5,1.25,1.8,n=12,sharp={1:10,2:2},rfit=.85)
        save(c,G,target=t,material='chrome',views=((-.6,-.6,.6),'left','top'),notes='Two buttons, closed.')
        c=Cage('shifter gate screws');t=load(H+'chrome',pieces=[3,4,5,6])
        for q in(3,4,5,6):
            m=load(H+'chrome',pieces=[q]);e=(m.bounds[0]+m.bounds[1])/2
            revdome(c,[(6,-.9),(9.05,-.9),(9.05,0),(8.5,1.15)],(e[0],e[1],m.bounds[0][2]+.1),(0,0,1),8.5,1.15,1.5,n=12,sharp={1:10,2:2},rfit=.85)
        save(c,G,target=t,material='chrome',views=((-.6,-.6,.6),'left','top'),notes='Four dome heads, closed.')
if __name__=='__main__':go(sys.argv[1] if len(sys.argv)>1 else 'all')
