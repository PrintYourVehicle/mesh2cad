"""Optional aftermarket parts in the source model (not stock P400): front splitter, rear wing, sill intake grilles.   python3 parts/race_kit.py [quick]"""
import sys, bpy; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
from common import *
import build123d as b, trimesh
import common
tess=common.tess
from mathutils.bvhtree import BVHTree
MATE=dict(foot_embed=1.5,   # mm the wing stays' feet reach into the tail skin
          grille_gap=0.0)   # mm between the sill opening's edge and the sill grille
def T3(p): return tuple(float(x) for x in p)
def unit(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def even(xs,Y,deg):
    """fair rail: even polynomial in x, so the part is exactly symmetric and has no facets"""
    xs=np.asarray(xs)/700.; A=np.stack([xs**(2*i) for i in range(deg+1)],-1); k,*_=np.linalg.lstsq(A,np.asarray(Y),rcond=None); print('   rail residual max',np.abs(A@k-Y).max().round(2),'mm')
    return lambda x:np.stack([(np.asarray(x)/700.)**(2*i) for i in range(deg+1)],-1)@k
def rails_solid(rails, X):
    """solid between closed ring of rails (each x -> (y,z)): ruled B-spline faces plus flat ends"""
    xs=np.linspace(-X,X,25); E=[b.Spline(*[T3((x,*r(x))) for x in xs]) for r in rails]; n=len(E)
    fs=[b.Face.make_surface_from_curves(E[i],E[(i+1)%n]) for i in range(n)]
    fs+=[b.Face(b.Wire.make_polygon([e@t for e in E],close=True)) for t in (0,1)]
    s=b.Solid(b.Shell(fs)); 
    if s.volume<0: s=b.Solid(-b.Shell(fs)) 
    return s
def half_space(p,n,size=2500):
    """big box on the +n side of the plane through p"""
    pl=b.Plane(origin=T3(p),z_dir=T3(n)); return pl.location*b.Pos(0,0,size/2)*b.Box(size,size,size)
def near_edges(s,p0,p1,tol):
    """edges whose middle lies within tol of segment p0-p1"""
    p0,p1=map(np.asarray,(p0,p1)); out=[]
    for e in s.edges():
        m=np.array(tuple(e@.5)); t=np.clip((m-p0)@(p1-p0)/((p1-p0)@(p1-p0)),0,1)
        if np.linalg.norm(m-p0-t*(p1-p0))<tol: out.append(e)
    return out
def tryf(s,edges,r,lab):
    for q in (r,r*.7,r*.45):
        try:
            t=b.fillet(edges,q)
            if t.is_valid and len(t.solids())==1: print('  ',lab,'fillet',round(q,2),'on',len(edges)); return t.solids()[0]
        except Exception: pass
    print('  ',lab,'fillet FAILED'); return s

def section(VF,x):
    m=trimesh.Trimesh(VF[0],tris(VF[1]),process=False); s=trimesh.intersections.mesh_plane(m,np.array([1.,0,0]),np.array([x,0,0])).reshape(-1,3); return s[:,1:]

# ---------- splitter ----------
def splitter():
    S=src('bumperF_race BlackPlastic'); xs=[.1,100.1,200.1,300.1,400.1,500.1,580.1,650.1,690.1,705.1]; R=[[] for _ in range(5)]
    for x in xs:
        P=section(S,x); rt=P[P[:,1].argmax()]; lo=P[P[:,1].argmin()]; my=P[P[:,0].argmin()]
        # top line: farthest section point still on the upper side; its nose end sits just above the front-most point
        nose=P[(P[:,0]<my[0]+1.0)]; nt=nose[nose[:,1].argmax()]
        rb=P[P[:,0].argmax()]; d=unit(rb-lo); h=(P-lo)@np.array([d[1],-d[0]]); heel=P[h.argmax()]     # underside: rear edge, and the knee behind the front lip
        for r,p in zip(R,(rt,nt,lo,heel,rb)): r.append(p)
    # the two top rails are fitted directly; the three lower ones as gently varying offsets from them, so they cannot cross past the last section
    rt,nt=even(xs,R[0],3),even(xs,R[1],3); off=lambda i,base,m:(lambda g:(lambda x:base(x)+g(x)))(even(xs[:m],np.array(R[i][:m])-base(np.array(xs[:m])),1))
    f=[rt,nt,off(2,nt,10),off(3,nt,8),off(4,rt,10)]; X=775; print('  end section',[q(X).round(1).tolist() for q in f])
    s=rails_solid(f,X); print('  splitter blank valid',s.is_valid,round(s.volume/1000))
    # ends: flat cut through the source's outer end plate
    A,Bp,C=np.array([720.,-1922,103.]),np.array([761.3,-1827,208.5]),np.array([743.8,-1797.4,167.7]); n=unit(np.cross(Bp-A,C-A)); n*=np.sign(n[0])
    for sg in (1,-1): s=s-half_space(A*[sg,1,1],n*[sg,1,1])
    s=s.solids()[0]
    for sg in (1,-1):       # rounded plan corner
        p=A*[sg,1,1]; e=[e for e in near_edges(s,p+[0,0,-4],p+[0,0,8],9) if e.length<14]; s=tryf(s,e,14,'corner')
    s0=s; long=[e for e in s.edges() if e.length>1200]; long.sort(key=lambda e:(e@.5).Y); s=tryf(s,long[:2],1.6,'nose')   # front lip
    # end plates (gusset under each end, screwed to the wing)
    from scipy.optimize import brentq
    h=lambda x:(np.r_[x,f[3](x)]-A)@n; k=brentq(h,690,774); knee=np.r_[k,f[3](k)]; t=9.; pl=[]     # the gusset's lower edge starts at the blade's own knee: no step
    for sg in (1,-1):
        M=np.array([sg,1,1]); a,bb,c=knee,Bp-unit(Bp-A)*2,C; f3=b.Face(b.Wire.make_polygon([T3((A+unit(Bp-A)*12)*M),T3(bb*M),T3(c*M),T3(a*M)],close=True)); g=b.Solid.extrude(f3,b.Vector(*T3(-n*M*t))); pl.append(g)
    s=(s+pl[0]+pl[1]); s=s.solids()[0] if len(s.solids())==1 else s
    print('  splitter solids',len(s.solids()),'valid',s.is_valid); P=[Part('splitter',s,'black',S,'ruled blade on fair rails read from ten sections; aftermarket, not stock')]
    # screws and under-straps
    T=lambda sh: BVHTree.FromPolygons([T3(v) for v in tess(sh)[0]],[tuple(map(int,q)) for q in tess(sh)[1]])
    bv=T(s); I=[i for i in islands(*src('bumperF_race Steel')) if i[0][:,0].mean()>0]; k=1
    for V,F in sorted(I,key=lambda i:i[0][:,0].mean()):
        if len(F)>10:
            c=V.mean(0); q=bv.find_nearest(T3(c)); o=np.array(q[0]); nn=unit(np.array(q[1])); 
            if nn@(c-o)<0 and np.linalg.norm(c-o)>.3: nn=-nn
            print('   screw',c.round(1),'surface',o.round(1),'n',nn.round(2)); h=3.0; w=b.Plane(origin=T3(o-nn*.6),z_dir=T3(nn)).location; hd=b.Cylinder(6.4,h+.6,align=(b.Align.CENTER,)*2+(b.Align.MIN,)); hd=b.fillet(hd.faces().sort_by(b.Axis.Z)[-1].edges(),2.0)-b.Pos(0,0,1.4)*b.extrude(b.RegularPolygon(2.3,6),5)
            P.append(Part(f'splitter_screw_{k}_left',(w*hd).solids()[0],'steel',(V,F),'button-head screw, diameter and place measured, hex socket assumed')); k+=1
    k=1
    for V,F in sorted(I,key=lambda i:i[0][:,0].mean()):
        if len(F)<10:                                   # triangular bracket between the blade's underside and the chin
            o=V[np.argsort(V[:,1])]; p=[o[i:i+2].mean(0) for i in (0,2,4)]; w=np.ptp(V[:,0]); x0=p[1][0]-w/2; f3=b.Face(b.Wire.make_polygon([T3((x0,q[1],q[2])) for q in p],close=True))
            P.append(Part(f'splitter_bracket_{k}_left',b.Solid.extrude(f3,b.Vector(float(w),0,0)),'steel',(V,F),'triangular bracket under the blade, measured')); k+=1
    return P

# ---------- wing ----------
def wing():
    W=islands(*src('wing_race BlkPlasticMGL'))[0]; x=[0,179,352,518,622,697]
    T0=even(x,[(2157.2,546.7),(2156.3,546.),(2154.6,544.1),(2153.1,541.8),(2150.7,540.8),(2148.4,541.1)],2); B0=even(x,[(2162.5,541.6),(2160.3,542),(2158.,541.2),(2154.7,538.5),(2153.3,538.4),(2150.7,538.1)],2)
    # rear edge: straight extensions of the two faces past the source's bevelled lip
    xs=[.1,150.1,300.1,400.1,500.1,570.1,640.1,675.1]; a,c=[],[]
    for v in xs:
        P=section(W,v); t0,b0=T0(v),B0(v); d=unit(P[P[:,1].argmax()]-t0); e=((P-t0)@d).max(); n=np.array([d[1],-d[0]]); th=((P-t0)@n); lo=np.percentile(th[(P-t0)@d>e*.75],98); a.append(t0+d*e); c.append(t0+d*e+n*lo)
    T1,B1=even(xs,a,2),even(xs,c,2); s=rails_solid([T0,T1,B1,B0],760); print('  wing blank valid',s.is_valid,round(s.volume/1000,1))
    n=unit(np.cross([1.,0,0],np.r_[0,T1(650)-T0(650)])); n*=np.sign(n[2]); e0,e1=np.array([701.4,2149.,541.]),np.array([692.3,2213.5,593.]); m=unit(np.cross(e1-e0,n)); m*=np.sign(m[0])
    for sg in (1,-1): s=s-half_space(e0*[sg,1,1],m*[sg,1,1])
    s=s.solids()[0]
    for sg in (1,-1):
        E=[e for e in s.edges() if e.length<9 and (e@.5).X*sg>600]; hi=[e for e in E if (e@.5).Z>580]; s=tryf(s,hi,9,'tip corner'); E=[e for e in s.edges() if e.length<9 and (e@.5).X*sg>600 and (e@.5).Z<550]; s=tryf(s,E,3,'tip foot')
    top=max(s.faces(),key=lambda f:f.area); fs=sorted(s.faces(),key=lambda f:-f.area)[:2]
    s=tryf(s,[e for f in fs for e in f.edges()],1.2,'all edges')
    P=[Part('wing_blade',s,'black',W,'ruled blade on fair symmetric rails read from the mesh; aftermarket, not stock')]
    # stays: ball-less turnbuckles between the tail skin and the blade
    body=join(src('bumperR_a carpaint'),src('trunk_a carpaint')); bb=BVHTree.FromPolygons([T3(v) for v in body[0]],[tuple(map(int,q)) for q in tris(body[1])]); V,Tr=tess(s); wb=BVHTree.FromPolygons([T3(v) for v in V],[tuple(map(int,q)) for q in Tr])
    allI=islands(*src('wing_race Steel'))+islands(*src('wing_race BlkPlasticMGL'))[1:]
    for k,(lo,hi) in enumerate([((602.3,2155.0,519.7),(603.2,2209.8,571.7)),((258.7,2172.4,529.5),(259.8,2231.3,581.1))],1):
        big=k==2; x0=(lo[0]+hi[0])/2; lo,hi=[np.array([x0,p[1],p[2]]) for p in (lo,hi)]; rp=10.3 if big else 9.5; sh=None
        for p,bv,em in ((lo,bb,MATE['foot_embed']),(hi,wb,.6)):
            q=bv.find_nearest(T3(p)); o=np.array(q[0]); nn=unit(p-o); nn[0]=0; nn=unit(nn); d=np.linalg.norm(p-o); r=5.6 if big else 4.9
            loc=b.Plane(origin=T3(o),x_dir=(1,0,0),z_dir=T3(nn)).location; A3=(b.Align.CENTER,b.Align.CENTER,b.Align.MIN)
            pad=b.Pos(0,0,-em)*b.Cylinder(rp,em+2.4,align=A3); pad=b.chamfer(pad.faces().sort_by(b.Axis.Z)[-1].edges(),.8)
            lug=b.Pos(0,0,-em+.2)*b.Box(3.4,2*r,d+em-.2,align=A3)+b.Pos(0,0,d)*b.Rot(0,90,0)*b.Cylinder(r,3.4)
            pin=b.Pos(0,0,d)*b.Rot(0,90,0)*b.Cylinder(2.9 if big else 2.7,9.4 if big else 8.8); u=loc*(pad+lug+pin); sh=u if sh is None else sh+u
        ax=hi-lo; L=np.linalg.norm(ax); ax/=L; loc=b.Plane(origin=T3((lo+hi)/2),x_dir=(1,0,0),z_dir=T3(ax)).location
        rod=b.Cylinder(1.7,L)+b.extrude(b.RegularPolygon(3.3,6,major_radius=True),17,both=True); sh=sh+loc*rod; so=sh.solids(); print('   stay',k,'solids',len(so),'length',round(L,1))
        near=join(*[i for i in allI if abs(i[0][:,0].mean()-x0)<15]); P.append(Part(f'wing_stay_{"inner" if big else "outer"}_left',so[0] if len(so)==1 else sh,'steel',near,'turnbuckle stay: pins, pads, rod and hex barrel at measured places and sizes; foot follows the source tail skin'))
    return P

# ---------- sill intake grille ----------
def sill_grille():
    G=[i for i in islands(*src('skirtL_a grilleplasticfilled_001')) if i[0][:,0].mean()>0][0]; l=boundary_loops(*G)[0]; o=l.mean(0); c=np.linalg.svd(l-o,full_matrices=False)[2]; ex=c[0]*np.sign(c[0][2]); n=c[2]*np.sign(c[2][0]); ey=np.cross(n,ex)
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import badges
    from shapely.geometry import Polygon
    p=np.c_[(l-o)@ex,(l-o)@ey]; g=Polygon(p).buffer(0).buffer(-MATE['grille_gap'],join_style=2)
    # long sides are gentle curves, ends are rounded: smooth closed spline through an even resample keeps both
    q=smooth_resample(np.array(g.simplify(.3).exterior.coords)[:-1],60,s=.5,closed=True); f=b.Face(b.Wire(b.Spline(*[T3(v) for v in q],periodic=True))); f=f if f.normal_at().Z>0 else -f
    inner=Polygon(q).buffer(-5); x0,y0,x1,y1=inner.bounds; bars=[]
    for y in np.arange(np.ceil(y0/7)*7+.5,y1,7.):
        from shapely.geometry import LineString
        cut=inner.buffer(-2).intersection(LineString([(x0-5,y),(x1+5,y)]))
        for s in getattr(cut,'geoms',[cut]):
            if s.length>12: (a,_),(d,_)=s.coords[0],s.coords[-1]; bars.append(b.Pos(float(a+d)/2,float(y),0)*b.SlotOverall(float(abs(d-a))+4,4.))
    t=3.; pl=b.extrude(f,-t); sl=b.extrude(b.Sketch()+bars,-10,both=False); pl=(pl-b.Pos(0,0,2)*b.extrude(b.Sketch()+bars,-10)); pl=pl.solids()[0]; print('   grille slots',len(bars))
    loc=b.Plane(origin=T3(o),x_dir=T3(ex),z_dir=T3(n)).location
    return [Part('sill_grille_left',loc*pl,'black',G,'outline and place measured; the source is one flat plate with a picture on it, so the slot pattern is a guess')]
def build():
    P=[]
    for f in (splitter,wing,sill_grille): print(f.__name__); P+=f()
    return P+[mirror(p) for p in P if p.name.endswith('_left')]
if __name__=='__main__': run_group('race_kit',build(),bop='quick' not in sys.argv)
