"""Black liners that close the view through two openings: the fog lamp bays in the mouth (measured from 'hood_a frame') and optional pans under the
bonnet vents (not in the source).   python3 parts/liners.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from common import *; import build123d as b, bpy
MATE = dict(bay_wall=2.0,      # sheet thickness of the bay box
            bay_lip=1.5,       # the box stops this far behind the plane through the source's front edge
            bay_back=10.0,     # back wall this far behind the source's, so the lamp housing clears it
            vent_out=14.0,     # pan reaches this far outside the vent opening
            vent_under=9.0,    # pan rim sits this far under the bonnet skin
            vent_depth=70.0)   # pan depth
V3=lambda p: b.Vector(*map(float,p))
def hexa(c):
    """solid from 8 corners: front quad (4), back quad (4), same order; ruled between them, faces split only if not flat"""
    f=lambda q: b.Face(b.Wire.make_polygon([V3(p) for p in q],close=True))
    return b.Solid.make_loft([f(c[:4]).outer_wire(),f(c[4:]).outer_wire()],True)
def bay():
    I=[t for t in islands(*src('hood_a frame')) if len(t[1])==10 and t[0][:,0].mean()>0][0]; v=I[0]
    ib,it,bib,bit,bot,bob,ot,ob=v                    # corner order as stored: inner bottom/top front, inner back, outer back, outer front
    n=np.cross(it-ib,ob-ib); n/=np.linalg.norm(n); n*=np.sign(n[1])       # front plane, pointing rearward
    yb=float(v[:,1].max())+MATE['bay_back']; w=MATE['bay_wall']
    zb=lambda y,x: np.interp(y,[-2090,-1948],[190.,196.])+np.interp(x,[381,575],[0,6.]); zt=lambda y: np.interp(y,[-2090,-1948],[288.5,283.])
    # inner space: straight walls, front carried past the trim plane, side walls as measured; outer wall out to the round lamp's box
    def quad(y,xi,xo,g): return [(xi-g,y,zb(y,xi)-g),(xo+g,y,zb(y,xo)-g),(xo+g,y,zt(y)+g),(xi-g,y,zt(y)+g)]
    inner=hexa(quad(-2090,382,581,0)+quad(yb,393,582,0)); outer=hexa(quad(-2090,382,581,w)+quad(yb+w,393,582,w))
    s=outer.cut(inner)
    pl=b.Plane(origin=V3(ib+n*MATE['bay_lip']),z_dir=V3(n)); keep=pl.location*b.Pos(0,0,300)*b.Box(1200,1200,600); s=s&keep
    f=read_step(f'{OUT}/nose.step'); L=[f]; 
    while L[0].label!='mouth_frame': L=L[1:]+list(L[0].children)       # run parts/nose.py first
    s=s-L[0]
    s=max(s.solids(),key=lambda q:q.volume)
    return Part('fog_lamp_bay_left',s,'black',I,'Box measured; outer wall moved out to meet the round lamp housing, back wall 10 mm further back for clearance.')
def pan():
    P=np.array(json.load(open(f'{CACHE}/vent_outline.json'))); g=MATE['vent_out']; w=2.0
    x0,x1=P[:,0].min()-g,P[:,0].max()+g; x0=max(x0,3.0); y0,y1=P[:,1].min()-g,P[:,1].max()+g
    A=np.c_[P[:,:2],np.ones(len(P))]; a,c,d=np.linalg.lstsq(A,P[:,2],rcond=None)[0]; print('bonnet plane under the vent, worst error mm',abs(A@[a,c,d]-P[:,2]).max())
    n=np.array([-a,-c,1.]); n/=np.linalg.norm(n); o=np.array([(x0+x1)/2,(y0+y1)/2,0]); o[2]=a*o[0]+c*o[1]+d-MATE['vent_under']
    pl=b.Plane(origin=V3(o),x_dir=(1,0,-n[0]/n[2]),z_dir=V3(n)); L,W=x1-x0,(y1-y0)/n[2]
    body=b.extrude(b.RectangleRounded(L,W,22),-MATE['vent_depth']); hole=b.extrude(b.RectangleRounded(L-2*w,W-2*w,20),-MATE['vent_depth']+w)
    body=body.fillet(10,body.faces().sort_by(b.Axis.Z)[0].edges()); hole=hole.fillet(8,hole.faces().sort_by(b.Axis.Z)[0].edges())
    s=(pl.location*(body-hole)).solids()[0]
    return Part('bonnet_vent_pan_left',s,'black',None,'Not in the source: an optional dark pan so you do not see through the empty front of the car. Leave it out to look into the front compartment.',True)
def build(): L=[bay(),pan()]; return L+[mirror(p) for p in L]
if __name__=='__main__':
    o=json.load(open('openings.json'))['curves']['vent'] if not os.path.exists(f'{CACHE}/vent_outline.json') else None
    if o:
        k=max(o,key=lambda q: len(o[q]) if isinstance(o[q],list) else 0); json.dump(o[k],open(f'{CACHE}/vent_outline.json','w'))
    run_group('liners',build())
