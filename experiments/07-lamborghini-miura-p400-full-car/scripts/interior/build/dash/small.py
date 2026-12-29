from dk import *
import sys
def capflat(c,ring,inset,flip=False):
    """flat cap with one more ring inside, so the poles are off the crease"""
    P=np.array(c.P)[ring];m=P.mean(0);I=c.pts(m+(P-m)*inset);c.faces([list(ring),I],wrap_v=True);c.cap(I);return I
def stadium(name,spine,W,N,prof,sharp,m,skirt=None):
    """slot-shaped solid: rings at (half width, height) round a spine curve. True half circles at both ends (5 segments each)."""
    c=Cage(name);S=spine;T=np.gradient(S,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];f=6/(4+2*np.cos(np.radians(36)));rows=[]
    W=np.array([unit(w-t*(w@t)) for w,t in zip(np.broadcast_to(W,S.shape),T)]);NN=np.cross(T,W);NN*=np.sign(NN[:,2:3])
    for d,h in prof:
        a=[S[i]+W[i]*d+NN[i]*h for i in range(len(S))]
        e1=[S[-1]+NN[-1]*h+f*d*(np.cos(q)*W[-1]+np.sin(q)*T[-1]) for q in np.radians([36,72,108,144])]
        b=[S[i]-W[i]*d+NN[i]*h for i in range(len(S))][::-1]
        e0=[S[0]+NN[0]*h+f*d*(-np.cos(q)*W[0]-np.sin(q)*T[0]) for q in np.radians([36,72,108,144])]
        rows.append(a+e1+b+e0)
    I=c.grid(rows,wrap_v=True);k=len(S);n=I.shape[1]
    for i,z in sharp.items():c.crease(I[i],z,closed=True)
    def cap(R):
        A=R[:k];E1=R[k:k+4];B=R[k+4:2*k+4][::-1];E0=R[2*k+4:]
        for i in range(k-1):c.F.append([A[i],A[i+1],B[i+1],B[i]])
        c.F.append([A[-1],E1[0],E1[3],B[-1]]);c.F.append([E1[0],E1[1],E1[2],E1[3]]);c.F.append([A[0],B[0],E0[0],E0[3]]);c.F.append([E0[0],E0[1],E0[2],E0[3]])
    cap(list(I[0]));cap(list(I[-1]));c.F=[[int(v) for v in q] for q in c.F];return c.orient('out')
def vents():
    m=load('vents_a.blkplastic_lgl',box=((-100,-9e3,0),(100,9e3,9e3)))
    S=np.array([[x,-459.1,629.05] for x in np.linspace(-81.4,81.4,7)])
    c=stadium('defroster vent centre',S,np.array([0,.963,.27]),None,[(12,-.0),(15.4,0),(12.1,2.85),(8.6,5.9),(5.7,8.45),(4.5,8.95),(3.3,8.35),(1.9,6.3),(1.7,3.5),(1.1,3.5)],{1:10,8:10},7)
    yield c,m,((-.3,.8,.7),(0,-.27,.963),(1,.3,.4)),'plastic','Closed solid with a real 3.5 mm wide slot with half-round ends. '
    m=load('vents_a.blkplastic_lgl',box=((440,-9e3,0),(600,9e3,9e3)))
    P=np.array([[457.6,-538.1],[479.1,-528.8],[498.3,-520.4],[517.25,-511.6],[532,-504],[546.5,-496.1],[566.1,-484],[572.6,-479.6]]);k=np.polyfit(P[:,0],P[:,1],3)
    x=np.linspace(457.6,572.8,60);C=np.c_[x,np.polyval(k,x)];C=resample(C,8);z=np.polyfit([457.6,479.1,517.25,546.5,566.1,572.8],[608.35,608.6,608.95,608.7,608.3,608.0],2);S=np.c_[C,np.polyval(z,C[:,0])]
    T=np.gradient(S,axis=0);a=np.radians(25.8);W=[]
    for t in T:w=np.array([t[1],-t[0]]);w/=np.linalg.norm(w);W.append([w[0]*np.cos(a),w[1]*np.cos(a),np.sin(a)])
    c=stadium('defroster vent left',S,np.array(W),None,[(9.,-8.5),(12.4,-8.5),(12.4,-4.6),(11.2,-2.4),(8.7,-.5),(5.4,1.45),(4.2,1.6),(3.1,1.1),(1.75,0),(1.6,-2.2),(1.,-2.2)],{1:10,9:10},8)
    yield c,m,((-.3,.8,.7),(0,-.4,.9),(1,.3,.4)),'plastic','Slot with half-round ends along one smooth arc. Skirt goes about 4 mm further down than the open game shell so that it sinks into the pad. '
def rev(c,prof,o,a,n,sharp,ref=(0,0,1)):
    I=c.revolve(prof,o,a,n=n,sharp=sharp,ref=ref);return I
def solidrev(c,prof,o,a,n,sharp,in0=.6,in1=.6,ref=(0,0,1)):
    I=rev(c,prof,o,a,n,sharp,ref);capflat(c,list(I[0]),in0);capflat(c,list(I[-1]),in1);return I
def hexring(o,a,R,h,ref=(0,0,1)):
    a=unit(a);x=unit(np.asarray(ref)-a*(np.asarray(ref)@a));y=np.cross(a,x);K=[o+a*h+R*(np.cos(t)*x+np.sin(t)*y) for t in np.radians(np.arange(0,360,60))];return [p for i in range(6) for p in (K[i],(K[i]+K[(i+1)%6])/2)]
def circ(o,a,r,h,ref=(0,0,1),n=12):
    a=unit(a);x=unit(np.asarray(ref)-a*(np.asarray(ref)@a));y=np.cross(a,x);f=circle_scale(n);return [np.asarray(o)+a*h+f*r*(np.cos(t)*x+np.sin(t)*y) for t in 2*np.pi*np.arange(n)/n]
def hexnut(c,o,a,R,h0,h1,rows,sharp):
    """hex prism from h0 to h1, then circles rows=[(r,h)], capped flat at the end"""
    X=[hexring(o,a,R*.6,h0),hexring(o,a,R,h0),hexring(o,a,R,h1)]+[circ(o,a,r,h) for r,h in rows];I=c.grid(X,wrap_v=True);c.cap(I[0]);capflat(c,list(I[-1]),.6)
    c.crease(I[1],10,closed=True);c.crease(I[2],10,closed=True)
    for j in range(0,12,2):c.crease([I[1][j],I[2][j]],10)
    for i in sharp:c.crease(I[3+i],10,closed=True)
    return I
def controls():
    V=((0,1,0),(.6,1,.5),(1,.1,.1));Y=(0,1,0);o=np.array([377.97,-369.36,560.13])
    c=Cage('ignition switch nut');hexnut(c,o,Y,9.9,-4.9,3.7,[(7.75,4.9),(6.3,4.9),(6.3,2.5)],[0,1,2]);yield c.orient('out'),load('dashPad_a.chrome'),V,'chrome','True hexagon and round bore. '
    c=Cage('ignition switch barrel');solidrev(c,[(6.15,-4.4+0),(6.15,4.4),(5.8,5.0),(3.9,4.8),(3.45,4.2),(3.45,3.2)],o,Y,16,{0:10,5:10});yield c.orient('out'),load('dashPad_a.aluminum_brushed'),V,'metal','Closed solid; only its front face exists in the game mesh. '
    c=Cage('ignition switch centre');solidrev(c,[(3.35,3.3),(3.35,4.35),(3.1,4.6)],o,Y,12,{0:10,2:3});yield c.orient('out'),load('dashPad_a.plastic_smooth_colored'),V,'plastic','Plain plug, no key slot modelled (print in the game). '
    a=(.2,.98,0);o=np.array([655.65,-378.8,519.1])
    c=Cage('toggle switch nut');hexnut(c,o,a,7.6,-6.5,0,[(5.95,1.15),(2.85,1.15),(2.7,2.1),(2.1,2.2),(2.05,1.4)],[0,1,4]);yield c.orient('out'),load('dashStructure_a.chrome'),V,'chrome','Target mesh also contains the lever. '
    c=Cage('toggle switch lever');solidrev(c,[(1.95,1.2),(1.95,3.),(1.95,4.4),(2.4,5.6),(2.4,8.5),(2.4,12.),(2.4,14.3),(1.9,15.3),(.9,15.8)],o,a,12,{0:10});yield c.orient('out'),load('dashStructure_a.chrome'),V,'chrome','Target mesh also contains the nut. '
    a=(-.02,-.5,.868);o=np.array([666.05,-485.2,363.8])
    c=Cage('heater lever knob');solidrev(c,[(3.4,-12.7),(6.4,-10.6),(8.1,-8.4),(8.1,-7),(8.1,-1.5),(8.1,-.1),(4.7,2.0),(2.5,2.4)],o,a,16,{5:2,7:3},.55,.5);yield c.orient('out'),load('dashStructure_a.blkplastic_sgl','dashStructure_a.blkplastic_ridges_001'),((.3,1,-.3),(1,.1,.1),(0,1,.1)),'plastic','Ridges of the game texture left out. '
    c=Cage('heater lever stem');solidrev(c,[(2.55,1),(2.55,4),(2.55,9),(2.55,12.1)],o,a,12,{0:10,3:10});yield c.orient('out'),load('dashStructure_a.aluminum_ridgesnoise_001'),((.3,1,-.3),(1,.1,.1),(0,1,.1)),'metal',''
def gauges():
    from pod import tgt
    V=((0,1,0),(-.5,1,.4),(1,.3,.2))
    for nm,x,sp,bx in(('tacho',263.85,'tach',(150,380)),('speedo',489.87,'speed',(380,620))):
        o=np.array([x,0,554.]);Y=(0,1,0);b=((bx[0],-9e3,0),(bx[1],9e3,9e3))
        c=Cage('gauge bezel '+nm);pr=[(68.3,-345.2),(66.1,-341.6),(64.4,-339.4),(62.7,-341.0),(60.3,-343.5),(60.3,-349.4),(57.6,-349.4),(57.6,-352.5),(68.3,-352.5)];f=circle_scale(24);t=2*np.pi*np.arange(24)/24
        I=c.grid([[[x+f*r*np.cos(q),h,554.+f*r*np.sin(q)] for q in t] for r,h in pr],wrap_u=True,wrap_v=True)
        for i in(0,4,5,6,7,8):c.crease(I[i],10,closed=True)
        yield c.orient('out'),load('gaugePod_a.blkplastic_lgl',box=b),V,'plastic','True ring, closed solid. '
        c=Cage('gauge dial '+nm);solidrev(c,[(58.15,-352),(58.15,-350)],o,Y,24,{0:10,1:10},.7,.7);yield c.orient('out'),load('gaugeCluster_a.gauge_001',box=b),V,'dial','Plain disc, no print. '
        m=load(sp+'_a.aluminum_machine',sp+'_a.blkplastic_lgl',sp+'_a.gauge_needle_002');N=load(sp+'_a.gauge_needle_002').vertices;q=N[np.linalg.norm(N[:,[0,2]]-[x,554],axis=1)>40].mean(0);d=np.array([q[0]-x,0,q[2]-554.]);L=np.linalg.norm(d);d/=L;w=np.cross((0,1,0),d)
        c=Cage('gauge needle hub '+nm);solidrev(c,[(7.2,-350),(7.2,-348.7),(6.7,-347.4),(3.6,-346.2),(1.6,-345.3)],o,Y,16,{0:10,1:3},.6,.5)
        hub=load(sp+'_a.aluminum_machine');tail=load(sp+'_a.blkplastic_lgl')
        yield c.orient('out'),hub,V,'metal','True round, closed solid. '
        c=Cage('gauge needle '+nm);X=[]
        for r,hw,t0 in((3,2.75,1.),(18,2.2,.95),(36,1.5,.8),(L+.3,.85,.6)):
            p=np.array([x,-348.75,554.])+d*r;e=np.array([0,1.,0]);X.append([p-w*hw,p-w*hw+e*.4*t0,p+e*t0,p+w*hw+e*.4*t0,p+w*hw,p])
        I=c.grid(X,wrap_v=True)
        for R in(I[0],I[-1]):c.F+=[[int(v) for v in(R[0],R[1],R[2],R[5])],[int(v) for v in(R[5],R[2],R[3],R[4])]];c.crease(R,10,closed=True)
        for j in(0,1,2,3,4):c.crease(I[:,j],10)
        yield c.orient('out'),load(sp+'_a.gauge_needle_002'),V,'needle','Closed blade with a ridge; its root sits inside the hub. '
        c=Cage('gauge needle counterweight '+nm);p=np.array([x,0,554.])-d*5.7;solidrev(c,[(6.8,-349.3),(6.8,-348.)],p,Y,16,{0:10,1:10})
        yield c.orient('out'),tail,V,'plastic','Round disc (game: ragged crescent under the hub). '
G=dict(vents=vents,controls=controls,gauges=gauges)
if __name__=='__main__':
    g=sys.argv[1];only=sys.argv[2] if len(sys.argv)>2 else ''
    for c,m,V,mat,nt in G[g]():
        if only and only not in c.name:continue
        save(c,'dash',target=m,views=V,material=mat,notes=nt,mirror_copy='left' in c.name)
