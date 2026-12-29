from k import *
def rring(Q,R,o=0.,bow=(0,0,0,0),pts=((.5,),)*4,Rmin=.8):
    """Rounded polygon ring (2D control points). Q: 4 apexes counter-clockwise, R: 4 corner radii, o: outward offset, bow: mm bulge of each
    side, pts[k]: interior points of side k (Q[k]->Q[k+1]) as fractions or (fraction, extra outward mm). Starts at corner 0.
    Corner = 3 control points (neighbours 1.1 R from the apex) whose limit runs through the arc middle."""
    Q=np.array(Q,float);N=[]
    for k in range(4):
        t=unit(Q[(k+1)%4]-Q[k]);N.append(A_(t[1],-t[0]))
    ap=[]
    for k in range(4):
        n0,n1=N[k-1],N[k];ap.append(np.linalg.solve(np.array([n0,n1]),[n0@Q[k]+o,n1@Q[k]+o]))
    r=[max(Rmin,x+o) for x in R];out=[]
    for k in range(4):
        a,b=ap[k],ap[(k+1)%4];p=ap[k-1];t=unit(b-a);L=np.linalg.norm(b-a)
        # corner
        u,v=unit(p-a),t;h=np.arccos(u@v)/2;tl=r[k]/np.tan(h);d=1.1*tl;mid=r[k]/np.sin(h)-r[k];av=d*np.cos(h);out.append(a+unit(u+v)*(6*mid-2*av)/4)
        B=lambda f:4*bow[k]*f*(1-f)
        out.append(a+t*d+N[k]*B(d/L)*.0);out[-1]=a+t*d+N[k]*B(d/L)
        for f in pts[k]:
            f,e=(f,0) if np.isscalar(f) else f;out.append(a+t*L*f+N[k]*(B(f)+e))
        r2=r[(k+1)%4];c_=ap[(k+2)%4];h2=np.arccos(unit(a-b)@unit(c_-b))/2;d2=1.1*r2/np.tan(h2);out.append(b-t*d2+N[k]*B(d2/L))
    return np.array(out)
def counts(pts):return len(pts[0])+3,len(pts[1])+3
def capgrid(c,ids,nx,ny,dome=None):
    ids=list(map(int,ids));P=np.array(c.P);b=ids[:nx+1];r=ids[nx:nx+ny+1];t=ids[nx+ny:2*nx+ny+1][::-1];l=(ids[2*nx+ny:]+ids[:1])[::-1]
    g=coons(P[b],P[t],P[l],P[r]);I=-np.ones((ny+1,nx+1),int);I[0]=b;I[-1]=t;I[:,0]=l;I[:,-1]=r
    for j in range(1,ny):
        for i in range(1,nx):
            q=g[j,i]
            if dome is not None:q=dome(q)
            I[j,i]=c.pts([q])[0]
    c.faces(I);return I
class Frame:
    def __init__(s,o,u,v):s.o=A_(*o);s.u=unit(u);v=A_(*v);s.v=unit(v-s.u*(v@s.u));s.n=np.cross(s.u,s.v)
    def __call__(s,p,n=0.):p=np.atleast_2d(p);return s.o+p[:,:1]*s.u+p[:,1:2]*s.v+np.broadcast_to(np.asarray(n,float),(len(p),))[:,None]*s.n
def loft(c,rings,wrap=True):return c.grid(np.array(rings),wrap_v=wrap)
def box(c,X):
    """box from 8 corners [x][y][z]"""
    X=np.array(X,float).reshape(2,2,2,3);I=np.array(c.pts(X)).reshape(2,2,2);e=[]
    for q in((I[0,0,0],I[0,0,1],I[0,1,1],I[0,1,0]),(I[1,0,0],I[1,1,0],I[1,1,1],I[1,0,1]),(I[0,0,0],I[1,0,0],I[1,0,1],I[0,0,1]),(I[0,1,0],I[0,1,1],I[1,1,1],I[1,1,0]),(I[0,0,0],I[0,1,0],I[1,1,0],I[1,0,0]),(I[0,0,1],I[1,0,1],I[1,1,1],I[0,1,1])):
        c.F.append([int(v) for v in q]);c.crease(q,10,closed=True)
    c.corner(I.ravel());return I
def cyl(c,p0,p1,prof,n=12,sharp={}):
    """closed solid of revolution between caps. prof: [(radius, distance from p0)]"""
    I=c.revolve(prof,p0,A_(*p1)-A_(*p0),n=n,sharp=sharp);c.cap(I[0]);c.cap(I[-1]);return I
