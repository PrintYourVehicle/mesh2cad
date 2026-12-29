from itk import *
import sys
from rnd import rev,torus,dome_rows,domefit
from rails import bar
G='console';H='shifterAssy_a.';B='CenterConsoleBezels_a.'
AX=unit((.1133,.1730,.9783))
def rings(c,cs,rs,a,n=12,sharp={},cap=(1,1),ref=(0,1,0),dome=(0,0),ell=None):
    a=unit(a);x=unit(np.cross(ref,a));y=np.cross(a,x);f=circle_scale(n);t=2*np.pi*(np.arange(n)+.5)/n
    R=np.array([r if np.ndim(r) else (r,r) for r in rs],float)
    X=[[np.array(p)+f*(r[0]*np.cos(q)*x+r[1]*np.sin(q)*y) for q in t] for p,r in zip(cs,R)];u=Cage('u');I=u.grid(X,wrap_v=True)
    for i,z in sharp.items():u.crease(I[i],z,closed=True)
    if cap[0]:u.cap(I[0],dome=dome[0])
    if cap[1]:u.cap(I[-1],dome=dome[1])
    u.orient('out');c.add(u);return I
def gate():
    c=Cage('shifter gate');yc=-161.35
    con=[(-42.6,0),(-42.6,18),(-42.6,36),(-42.6,48.9),(-22.8,48.9),(-22.8,36),(-22.8,18),(-22.8,8.1),(-9.4,8.1),(-9.4,18),(-9.4,36),(-9.4,48.9)]
    rin=[(-50,0),(-50,19),(-50,38),(-50,54.8),(-19,54.8),(-18.8,38),(-18.8,21),(-18.8,13.5),(-13.4,13.5),(-13.4,21),(-13.4,38),(-13.2,54.8)]
    out=[(-62.4,0),(-62.4,20),(-62.4,44),(-62.4,60.8),(-40,60.8)]
    outR=[(-13.2,60.8)]
    mx=lambda L:L+[(-x,y) for x,y in L[::-1]]
    C=mx(con);R=mx(rin);O=mx(out+outR)
    def half(z,s,flip):
        d={};
        def P(q):
            k=(round(q[0],3),round(s*q[1],3))
            if k not in d:d[k]=c.pts([(q[0],yc+s*q[1],z)])[0]
            return d[k]
        F=[]
        for i in range(len(C)-1):F.append([C[i],C[i+1],R[i+1],R[i]])
        n=len(R)-1
        # fingers: strip between the two ring columns
        for s2 in(0,1):
            g=[(4,11),(5,10),(6,9),(7,8)]
            if s2:g=[(n-a,n-b) for a,b in g]
            for (a,b),(e,f) in zip(g,g[1:]):F.append([R[a],R[b],R[f],R[e]])
        # border: ring -> outer
        ri=[0,1,2,3,4,11];ri=ri+[n-i for i in ri[::-1]]
        for i in range(len(O)-1):F.append([R[ri[i]],R[ri[i+1]],O[i+1],O[i]])
        for q in F:c.F.append([P(v) for v in q])
        return [P(v) for v in C],[P(v) for v in O]
    top=[half(264.1,s,0) for s in(1,-1)];bot=[half(256.9,s,1) for s in(1,-1)]
    for (ct,ot),(cb,ob) in zip(top,bot):
        for t,b in((ct,cb),(ot,ob)):
            for i in range(len(t)-1):c.F.append([t[i],t[i+1],b[i+1],b[i]])
            c.crease(t,3);c.crease(b,10)
    c.weld(.001);c.orient('out');return c
def ident(c):return c
def items():
    yield 'gate',gate(),load(H+'chrome',pieces=[0]),dict(material='chrome',views=('top',(-.6,-.6,.7),(.5,.8,.35)),notes='Closed plate with the real H-gate opening: one continuous edge round all three slots and four fingers.'),None
    # rubber boot
    P=[(51.7,252.9),(47,244),(42.3,236.2),(38,235.6),(34,239.4),(28.5,235.8),(24.3,238.6),(19,235.8),(16,235.9),(13,238.6),(10,236.2),(7.8,239.),(6.1,243.)]
    c=Cage('shifter boot');o=np.array([0.,-161.45,0]);n=16;f=circle_scale(n);t=2*np.pi*np.arange(n)/n
    sq=lambda h:[(h/max(abs(np.cos(q)),abs(np.sin(q)))*np.array([np.cos(q),np.sin(q)])) for q in t]
    X=[[o+np.array([a*61.,b*59.5,256.6]) for a,b in sq(1.)],[o+np.array([a*56.5,b*55.5,256.4]) for a,b in [(.93*x,.93*y) if abs(abs(x)-abs(y))<.01 else (x,y) for x,y in sq(1.)]]]+[[o+np.array([f*r*np.cos(q),f*r*np.sin(q),z]) for q in t] for r,z in P]
    c.grid(X,wrap_v=True);c.orient(lambda p:(0,0,1));yield 'boot',c,load(H+'rubbertrim'),dict(material='rubber',views=('top',(-.6,-.6,.7),(.3,.8,-.5)),notes='Round concertina rings are true circles about the gate centre; the game rings lean about 2 degrees and are faceted.'),1.2
    # lever
    C=[(-.55,-161.1,233.),(-.43,-160.94,234.4),(1.05,-159.4,261),(2.5,-157.55,276.5),(5.2,-153.4,302),(7.78-.08,-149.66-.2,324.8),(7.78,-149.66,325.94)];rs=[3.2,5,5,5,5,5,5]
    k=np.array([7.78,-149.66,325.94]);C+=[k,k+AX*3.9,k+AX*6,k+AX*8.4,k+AX*10.4,k+AX*10.4];rs+=[8.8,8.85,9.5,10.7,10.1,6.5];C[0]=np.array(C[1])
    c=Cage('shifter lever');rings(c,C,rs,AX,sharp={1:10,6:10,7:3,10:2,11:3});yield 'lever',c,load(H+'chrome',pieces=[1,2]),dict(material='chrome',views=('front34',(1,0,.1),(0,-1,.1)),notes='Rod and collar as one closed solid, true circles.'),None
    # knob
    pr=[(6,-30.4),(10.1,-30.4),(12.75,-27.6),(17.15,-16.2),(20.2,-5),(21.7,5.5),(22.8,17),(22.05,23.2),(19.6,26.8),(15.5,29.9),(10.2,32.1),(5.5,33.05)]
    o=np.array([12.397,-142.579,366.]);n=12;c=Cage('shifter knob');f=circle_scale(n);I=c.revolve([(r/f,h) for r,h in pr],o,AX,n=n,sharp={1:10},ref=(0,1,0));c.cap(I[0]);g=c.cap(I[-1])
    for i,j in((1,1),(1,2),(2,1),(2,2)):
        q=np.array(c.P[g[i,j]]);d=q-o;h=d@AX;c.P[g[i,j]]=(q+AX*(33.4-((d@d)-h*h)/76.-h)).tolist()
    c.orient('out');c=interpolate(c);domefit(c,o,AX,13.,lambda r2:33.4-.01091*r2-1.527e-5*r2*r2,sorted({int(v) for v in np.unique(g)}|{int(v) for v in I[-2]}));yield 'knob',c,load(H+'wood_001'),dict(material='wood',views=('front34',(1,0,.1),(-.3,-.5,1)),notes='Closed; true surface of revolution about the axis fitted to the mesh (rms 0.33 mm of the 20-gon).'),None
    # handbrake
    a=np.array([0,.956,-.293]);w=np.array([0,.293,.956]);o=np.array([110.6,104.,310.6]);d=unit(a*91.5+w*9.8);p=lambda s:o+d*s;u=unit(np.cross(d,(1,0,0)));u=u*np.sign(u[2])
    q=lambda s,wv:o+a*s+w*wv
    S=[(-7.7,3.4),(-7.7,5.2),(-7.1,5.85),(-3,5.85),(-.1,5.85),(0,8.4),(.7,9.1),(6,9.1),(35,9.1),(65,9.1),(88,9.1),(92.6,9.1)]
    cs=[p(s) for s,_ in S]+[q(95.5,10.3),q(100.,10.7),q(105,11.1),(q(118,12.1)),q(131,13.2),q(136,13.6),q(136,13.6)];rs=[(r,r) for _,r in S]+[(7.3,9.1),(5.,9.1),(4.5,9.1),(4.5,10.2),(4.5,11.4),(4.5,11.8),(2.7,7.1)]
    c=Cage('handbrake lever');rings(c,cs,rs,d,sharp={1:2,4:10,5:2,11:1,17:10},ref=(0,0,1));yield 'hblever',c,load('handBrake_a.metalpainted_001',pieces=[0,2]),dict(material='metal',views=('front34',(1,0,.1),'top'),notes='Release button, round grip and flat neck in one closed solid; 10-gon of the game made round. Neck ends inside the gaiter.'),None
    # gaiter
    uv=[(.28,1),(.70,.89),(.93,.53),(1,.15),(.74,0),(.25,0)];uv=uv+[(-x,y) for x,y in uv[::-1]]
    sec=lambda y,x0,x1,zt,zb,k=1.:[((x0+x1)/2+k*x*(x1-x0)/2,y,(zt+zb)/2+k*(v-.5)*(zt-zb)) for x,v in uv]
    X=[sec(232.6,105.6,115.6,296.4,271.6),sec(231.6,104.3,116.9,297.6,270.2),sec(231.6,102.3,118.9,299,268.2),sec(235.5,100.2,121,300,265.6),sec(250,98.8,122.1,300.1,263.6),sec(275,95.9,124.,299.9,261.),sec(305,93.3,125.9,299.5,260.7),sec(340,90,128.2,299.1,260.7),sec(368,87.6,130.7,298.8,260.7),sec(375.6,87.8,130.4,298.4,260.9),sec(379.2,90.8,127.4,295.8,262.8),sec(379.4,94,124.2,293.2,265.)]
    c=Cage('handbrake gaiter');c.grid(X,wrap_v=True);c.orient(lambda p:(p[0]-110.5,0,p[2]-280));c=interpolate(c);yield 'gaiter',c,load('handBrake_a.blkleather_mgl'),dict(material='leather',views=((-.7,-.7,.5),(.8,.6,.5),(-1,0,.15)),notes='Soft tube with both mouths turned in; underside made flat, resting on the tunnel (the game mesh is open and sunk below the floor there).'),1.0
    c=bar('handbrake bracket',110.8,[((376.3,293.3),(369.3,256.)),((390,296.9),(381,257.)),((412,302.8),(392,258)),((433.5,308.4),(403.4,258.9))],hw=13.05,startn=True,endn=True,ins=2.6);yield 'bracket',c,load('handBrake_a.metalpainted_001',pieces=[1]),dict(material='metal',views=((-.7,-.7,.5),(.8,.6,.5),(1,0,.15)),notes='Plate between gaiter and backrest, closed.'),None
    # switch
    cx,cy=86.0,-66.95
    def rr(hx,hy,z,r=3.):
        xs=[-hx,-hx+r,hx-r,hx];ys=[-hy,-hy+r,hy-r,hy];q=[(x,ys[0]) for x in xs[:3]]+[(hx,y) for y in ys[:3]]+[(x,hy) for x in xs[:0:-1]]+[(-hx,y) for y in ys[:0:-1]];return [(cx+x,cy+y,z) for x,y in q]
    X=[rr(20,25,261.4,8),rr(25.8,30.85,261.4),rr(25.8,30.85,265.3),rr(20.4,25.85,265.3),rr(20.4,25.85,268.6),rr(18.6,24.2,268.5,3),rr(10.2,14.7,265.5,1.5),rr(10.2,14.7,262.4,1.5),rr(8,12,262.4,3)]
    c=Cage('console window switch plate');I=c.grid(X,wrap_v=True)
    for i,z in{1:10,2:3,3:10,4:3,6:3,7:10}.items():c.crease(I[i],z,closed=True)
    c.cap(I[0]);c.cap(I[-1]);c.orient('out');yield 'swplate',c,load(B+'chrome',pieces=[0]),dict(material='chrome',views=((-.6,-.6,.6),'top',(.8,.3,.5)),notes='Closed; stands on the leather instead of sinking 5 mm into it.'),None
    c=bar('console window switch rocker',86.05,[((-81.3,262.9),(-81.3,262.45),.12),((-76.4,264.5),(-76.4,262.45),.5),((-70.6,265.4),(-70.6,262.45),.8),((-69.3,269.9),(-69.3,262.45),1.5),((-67,270.1),(-67,262.45),1.5),((-64.6,269.9),(-64.6,262.45),1.5),((-63.3,265.4),(-63.3,262.45),.8),((-57.5,264.5),(-57.5,262.45),.5),((-52.6,262.9),(-52.6,262.45),.12)],hw=9.7,vert=True,ins=.7)
    for r in(2,3,5,6):c.crease([r*8+k for k in range(8)],2,closed=True)
    c.crease([r*8 for r in range(9)]);c.crease([r*8+7 for r in range(9)])
    for x,s in((75.9,-1),(96.2,1)):rev(c,[(2.8,0),(5.1,0),(4.75,2.4),(3.6,5.2),(2.,7.6),(1.1,8.3)],(x,cy,267.),(s,0,0),n=8,sharp={1:10},dome=.2)
    yield 'rocker',c,load(B+'chrome',pieces=[3,5,6]),dict(material='chrome',views=((-.6,-.6,.6),'top',(.8,.3,.5)),notes='Rocker plus its two pivot caps, three closed pieces.'),None
    # ignition
    a=unit((0,.065,.998));o=np.array([88.2,-241.8,262.6])
    c=rev(Cage('ignition bezel'),[(11,-1.2),(16.42,-1.2),(16.42,1),(16.42,3.7),(13.95,5.75),(11,5.75)],o,a,sharp={1:10,3:3,4:3});yield 'ignbezel',c,load(B+'chrome',pieces=[2]),dict(material='chrome',views=((-.6,-.6,.6),'top','left'),notes='Closed solid, true circles.'),None
    n=12;f=circle_scale(n);x=np.array([1.,0,0]);y=np.cross(a,x);t=np.radians(45+30*np.arange(n));cir=lambda r,h:[o+a*h+f*r*(np.cos(q)*x+np.sin(q)*y) for q in t]
    hx,hy=.95,6.6;xs=np.linspace(hx,-hx,4);ys=np.linspace(hy,-hy,4);sl=[(v,hy) for v in xs[:3]]+[(-hx,v) for v in ys[:3]]+[(v,-hy) for v in xs[:0:-1]]+[(hx,v) for v in ys[:0:-1]]
    sl_=lambda h:[o+a*h+v[0]*x+v[1]*y for v in sl];c=Cage('ignition lock barrel');I=c.grid([cir(7,5.75),cir(9.98,5.75),cir(9.98,7.3),cir(9.0,7.3),sl_(7.3),sl_(6.2)],wrap_v=True)
    for i,z in{1:10,2:3,4:10,5:10}.items():c.crease(I[i],z,closed=True)
    c.cap(I[0]);c.cap(I[-1]);c.orient('out');yield 'barrel',c,load(B+'metalpainted_001',pieces=[5]),dict(material='metal',views=((-.6,-.6,.6),'top','left'),notes='Closed, with a real key slot.'),None
    b=load(B+'metalpainted_001',pieces=[4]);kd=unit((0,2.35,26.5));ky=np.cross(kd,x);kc=np.array([88.1,-243.55,251.7]);top=o+a*7.3
    c=Cage('ignition key blade');h0,h1=(18.6-0.0),27.6;I=[c.pts([kc+kd*h+sx*.78*x+sy*4.7*ky for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]) for h in(17.1,h1)];c.faces(I,wrap_v=True);c.F+= [I[0],I[1]];c.crease(I[0],closed=True);c.crease(I[1],closed=True)
    for j in range(4):c.crease([I[0][j],I[1][j]])
    c.corner(I[0]+I[1]);c.orient('out');yield 'blade',c,b,dict(material='metal',views=((-.6,-.6,.6),'front','left'),notes='Plain box; ends in the slot of the barrel instead of running through the console.'),None
    O=[(-249.7,295.3),(-245,295.8),(-240,295.8),(-235,295.4),(-230.9,294.7),(-230.8,290),(-231,284.5),(-231.4,279.3),(-233.8,275),(-238,273),(-242,272.8),(-246,273.6),(-249.5,276.8),(-250.7,282),(-250.6,287),(-250.1,291.5)]
    N=[(-246.8,293.4),(-243.4,293.6),(-240.2,293.6),(-237,293.4),(-233.6,293.1),(-233.5,292.2),(-233.4,291),(-233.5,290.1),(-235.5,290),(-237.8,290),(-240.2,290),(-242.6,290.1),(-245,290.2),(-246.9,290.3),(-246.9,291.4),(-246.9,292.4)]
    O=np.array(O);N=np.array(N);M=O+(N-O)*np.clip(1.5/np.linalg.norm(N-O,axis=1),0,.5)[:,None];xx=lambda x0,Q:[(x0,*v) for v in Q]
    c=Cage('ignition key head');I=c.grid([xx(85.7,N),xx(85.7,M),xx(86.9,O),xx(89.7,O),xx(91.0,M),xx(91.0,N)],wrap_u=True,wrap_v=True);c.crease(I[0],3,closed=True);c.crease(I[5],3,closed=True);c.orient('out')
    yield 'keyhead',c,load(B+'plastic_smooth_colored'),dict(material='plastic',views=((-.8,-.6,.5),'left','front'),notes='Closed, with the ring slot open.'),None
if __name__=='__main__':
    from PIL import Image
    pics=[]
    for k,c,m,kw,sol in items():
        if sys.argv[1]!='all' and k not in sys.argv[1].split(','):continue
        if len(sys.argv)>2:
            d=deviation(c,m,5000);X,T,*_=limit(c);print(c.name,quality(c)['quads'],'poles',quality(c)['poles'],quality(c)['poles_on_creases'],'open',quality(c)['open_edges'],'S2M',list(d['surface_to_mesh'].values()),'M2S',list(d['mesh_to_surface'].values()),'selfx',selfx(X,T),'solid',selfx(*limit(thicken(c,sol))[:2]) if sol else '',flush=True)
            sheet(c,m,f'out/s_{k}.png',views=kw['views'],size=(460,380));pics.append(Image.open(f'out/s_{k}.png'))
        else:save(c,G,target=m,solid=sol,**kw)
    for i in range(0,len(pics),2):
        q=pics[i:i+2];O=Image.new('RGB',(sum(p.width for p in q),max(p.height for p in q)));x=0
        for p in q:O.paste(p,(x,0));x+=p.width
        O.save(f'out/S{i//2}.png')
