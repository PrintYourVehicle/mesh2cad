from dk import *
from scipy.interpolate import PchipInterpolator as PC
import sys
XT=[60,330,400,460,500,541,576,614,655,688]
LV={538.3:([-362.4,-362.4,-362.7,-364,-366,-370,-374,-378.6,-382,-387.5],(698,-393),(727.8,-505)),
482.8:([-371.5,-371.5,-371.8,-373.5,-375.3,-378.7,-382,-386,-390,-395.5],(699,-400.5),(727.8,-533)),
471.2:([-376,-376,-376.3,-377.3,-379,-383,-387,-390.7,-394,-399.5],(699.5,-405),(728,-540)),
376.9:([-478,-478,-477.8,-477.5,-476.5,-475.3,-474.5,-474.5,-475,-476],(713,-477.5),(730.5,-588)),
370.:([-489,-489,-488.8,-488.5,-487.5,-486.3,-485.5,-485.5,-486,-487],(714,-488.5),(731,-592)),
327.5:([-614.6]*10,(730,-614.6),(733,-614.6))}
ZL=sorted(LV,reverse=True)
PASS=False;FB=1.6
def _off(l):return 2.3 if PASS and l<400 and l>330 else (.8 if PASS and 400<l<500 else 0)
def lerpz(z,f):
    for a,b in zip(ZL,ZL[1:]):
        if a>=z>=b:t=(a-z)/(a-b);return (1-t)*np.asarray(f(a),float)+t*np.asarray(f(b),float)
def fy(x,z):return float(lerpz(z,lambda l:PC(XT,LV[l][0])(x)+_off(l)*np.clip((690-x)/40,0,1)))
def colpt(k,z,xs):
    """control point of column k at height z: columns at x, then the rounded corner and the return wing"""
    n=len(xs)
    if k<n:
        x=xs[k]+max(0,(391-z)/63.5)*7*np.clip((xs[k]-600)/56,0,1);return [x,fy(x,z),z]
    C=lerpz(z,lambda l:LV[l][1]);E=lerpz(z,lambda l:LV[l][2]);p=C+(E-C)*[0,.22,.6,1.][k-n];return [*p,z]
def rrect(x0,x1,z0,z1,R,xs,zs):
    """control points of a rounded rectangle, clockwise from top left: corner, xs on top, corner, zs down, corner, xs back, corner, zs up"""
    q=R*(1-np.sqrt(.5));d=(6*q-R)/4
    return [(x0+d,z1-d)]+[(x,z1) for x in xs]+[(x1-d,z1-d)]+[(x1,z) for z in zs]+[(x1-d,z0+d)]+[(x,z0) for x in xs[::-1]]+[(x0+d,z0+d)]+[(x0,z) for z in zs[::-1]]
def build(pas):
    global PASS;PASS=pas
    c=Cage('dash panel '+('passenger' if pas else 'driver'))
    if pas:
        xs=[110,170,228,270,320,380,440,502,555,597,630,660,685];zs=[538.3,530,494,482.8,471.2,442,402,391,376.9,370,349,327.5];b=(2,9,1,6);box=(248.5,576.5,420.5,515.5);R=21.5
        back=lambda x,z:-489-(512-z)*.255-(x-253)/318*6;rolls=[(0,0),(3.6,1.2),(5.2,6)];ws=None
    else:
        xs=[110,160,215,270,303,332,378,423.5,453,500,550,600,636,656.5,671.5,688];zs=[538.3,534,519,482.8,471.2,446,426,402,391,376.9,370,349,327.5];b=(4,8,1,7);box=(323,432.5,417,528.);R=9.
        back=lambda x,z:-405-(525-z)*.36;rolls=[(0,0),(2.6,1.),(4.,4.2)]
    K=len(xs)+4;I=np.array(c.pts([colpt(k,z,xs) for z in zs for k in range(K)])).reshape(len(zs),K);c0,c1,r0,r1=b
    skip={(r,k) for r in range(r0,r1) for k in range(c0,c1)}
    if not pas:sc=xs.index(656.5);rs=zs.index(391);skip|={(r,sc) for r in range(rs,len(zs)-1)}
    c.faces(I,skip=skip)
    ring=[I[r0,k] for k in range(c0,c1+1)]+[I[r,c1] for r in range(r0+1,r1+1)]+[I[r1,k] for k in range(c1-1,c0-1,-1)]+[I[r,c0] for r in range(r1-1,r0,-1)]
    xi,zi=xs[c0+1:c1],zs[r0+1:r1];x0,x1,z0,z1=box;prev=ring;U=lambda e:rrect(x0+e,x1-e,z0+e*FB,z1-e,max(R-e,1.5),[np.clip(x,x0+R,x1-R) for x in xi],[np.clip(z,z0+R,z1-R) for z in zi])
    rows=[];lo=lambda z:float(np.clip((z0+R+8-z)/(R+4),0,1))
    for e,d in rolls:rows.append([[x,fy(x,z)-d*(1+(FB-1)*lo(z)),z] for x,z in U(e)])
    e=rolls[-1][0]
    for t in(.5,1.):
        q=U(e+(1.5 if pas else .6)*t);rows.append([[x,(1-t)*(fy(x,z)-rolls[-1][1]*(1+(FB-1)*lo(z)))+t*back(x,z),z] for x,z in q])
    m=np.array(rows[-1]);ctr=m.mean(0);ins=(14 if pas else 9);
    sc_=(m-ctr)*[1-2*ins/np.ptp(m[:,0]),1,1-2*ins/np.ptp(m[:,2])]+ctr;rows.append([[x,back(x,z),z] for x,_,z in sc_])
    ids=[c.pts(r) for r in rows]
    for p,q in zip([ring]+ids,ids):
        for i in range(len(p)):j=(i+1)%len(p);c.F.append([p[i],p[j],q[j],q[i]])
    bk=ids[-2];c.crease(bk,10,closed=True)
    # fill the back
    nc,nr=c1-c0,r1-r0;L=ids[-1];n=len(L);G=np.zeros((nr+1,nc+1),int)
    for k in range(nc+1):G[0,k]=L[k];G[nr,k]=L[(2*nc+nr-k)%n]
    for r in range(nr+1):G[r,nc]=L[nc+r];G[r,0]=L[(n-r)%n]
    P=np.array(c.P)
    for r in range(1,nr):
        for k in range(1,nc):
            u,v=k/nc,r/nr;p=(1-u)*P[G[r,0]]+u*P[G[r,nc]];x=((1-v)*P[G[0,k]]+v*P[G[nr,k]])[0];z=p[2];G[r,k]=c.pts([[x,back(x,z),z]])[0]
    c.faces(G);c.F=[[int(v) for v in f] for f in c.F]
    c.corner([I[0,0],I[0,-1],I[-1,0],I[-1,-1]])
    if not pas:c.corner([I[-1,sc],I[-1,sc+1]])
    u=sorted({v for f in c.F for v in f});m={v:i for i,v in enumerate(u)};c.P=[c.P[v] for v in u];c.F=[[m[v] for v in f] for f in c.F];c.cr={tuple(sorted((m[a],m[b]))):z for (a,b),z in c.cr.items()};c.co={m[v] for v in c.co}
    c.orient();
    i=0;q=np.array(c.P)[c.F[i]];
    if np.cross(q[2]-q[0],q[3]-q[1])[1]<0:c.F=[f[::-1] for f in c.F]
    return c,I
def rail():
    xs=[110,160,215,270,330,390,440,490,540,590,630,660,682];Q=np.array([colpt(k,538.3,xs)[:2] for k in range(len(xs)+4)]);T=np.gradient(Q,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];N=np.c_[-T[:,1],T[:,0]];N[0]=[0,1];n0=len(xs);sf=np.array([1]*n0+[.75,.6,.5,.45])
    # mitre: keep the profile thickness constant through the corner
    c=Cage('dash rail left');sec_=[(-9.5,573.4),(-6.5,573.4),(-6.5,560),(-6.5,547.2),(4.2,547.2),(6.9,545),(6.9,540.6),(4.2,538.4),(-6.5,538.4),(-9.5,538.4),(-9.5,547.2),(-9.5,560)]
    I=c.grid([[[*(q+n*(o*f if o>-7 else -6.5*f-3)),z] for o,z in sec_] for q,n,f in zip(Q,N,sf)],wrap_v=True)
    for R in(I[0],I[-1]):
        c.F+=[[int(R[i]) for i in f] for f in((0,1,2,11),(11,2,3,10),(10,3,8,9),(3,4,7,8),(4,5,6,7))];c.crease(R,10,closed=True)
    for j in(0,1,3,9):c.crease(I[:,j],10)
    return c.orient('out')
def flip(m):m=m.copy();m.vertices[:,0]*=-1;m.faces=m.faces[:,::-1];return m
def tg(sg):
    b=((0,-9e3,0),(9e3,9e3,9e3)) if sg>0 else ((-9e3,-9e3,0),(0,9e3,9e3));return load('dashStructure_a.blkleather_mgl',box=b)
if __name__=='__main__':
    w=sys.argv[1];sv='save' in sys.argv;V=((-.4,.9,.4),(0,1,0),(.9,.5,.15))
    if w=='rail':
        c=rail();t=load('dashPad_a.blkleather_mgl',pieces=[0,1],box=((0,-9e3,0),(9e3,9e3,576)))
        t.update_faces(~((t.face_normals[:,2]<-.6)&(t.triangles_center[:,2]>573)|(t.triangles_center[:,2]>573.2)));t.remove_unreferenced_vertices()
        k=dict(target=t,views=V,material='leather',mirror_copy=True,notes='In the game this strip is one mesh with the dash pad; here it is its own closed bar. Driver and passenger side are made exactly mirrored (game sides differ by 1-3 mm at the outer corner). ')
    else:
        p=w=='passenger';c,_=build(p);t=tg(-1 if p else 1)
        if p:c.P=[[-a,b,z] for a,b,z in c.P];c.F=[f[::-1] for f in c.F];V=((.4,.9,.4),(0,1,0),(-.2,.9,-.25))
        else:V=((-.4,.9,.4),(0,1,0),(.2,.9,-.25))
        k=dict(target=t,views=V,material='leather',solid=3. if p else 2.,notes=('Glovebox is a closed box with one rolled edge radius all round. ' if p else 'Steering column opening closed with a plain back wall (separate black patch in the game). Lever slot has even width. '))
    if sv:save(c,'dash',**k)
    else:X,Tri,*_=limit(c);print(quality(c),'selfx',selfx(X,Tri),deviation(c,t,5000));sheet(c,t,w+'.png',views=V)
