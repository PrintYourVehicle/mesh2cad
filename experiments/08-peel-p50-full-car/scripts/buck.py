"""Slot-together plywood bucks for shaping the body by hand. Two bucks, split at the belt line like the car: the upper one stands on its base board,
the lower one is built upside down. Rib edges follow the INSIDE of a 4 mm laminate, so foam sanded flush to the ribs plus 4 mm of glass gives the real outer skin."""
import warnings;warnings.filterwarnings('ignore')
from cad import *
import ezdxf,shapely,shapely.affinity as AF
from shapely.geometry import Polygon,box as bx,MultiPolygon,LineString
from shapely.ops import unary_union
TH=12.;SLOT=12.3;SHEET=(1220,2440);BD=OUT+'/buck';ST=[-600,-500,-375,-250,-125,0,125,250,375,500,610];LX=[-330,-110,110,330]
def skmesh():
    m=mesh(skin(4),.05,.03);T=BELT.location.inverse();a=np.array([tuple(T.position+Vector(0,0,0))]);t=BELT;o=np.array(tuple(t.origin));R=np.array([tuple(t.x_dir),tuple(t.y_dir),tuple(t.z_dir)]);m.vertices=(m.vertices-o)@R.T;return m,o,R
def sec(m,axis,c):
    n=np.zeros(3);n[axis]=1;s=m.section(plane_origin=n*c,plane_normal=n);k=[1,2] if axis==0 else [0,2] if axis==1 else [0,1];g=None
    if s is None:return Polygon()
    for d in s.discrete:
        p=Polygon(d[:,k]).buffer(0);g=p if g is None else g.symmetric_difference(p)
    return g
def rib(m,axis,c,up,cross,bottom_slot,H={}):
    """flat rib in (h,w) coordinates, w=0 on the base board"""
    g=sec(m,axis,c-TH/2).intersection(sec(m,axis,c+TH/2)).simplify(.05)
    g=g.intersection(bx(-2000,0,2000,2000)) if up else AF.scale(g.intersection(bx(-2000,-2000,2000,0)),1,-1,origin=(0,0))
    if g.is_empty:return None,[]
    g=max(g.geoms,key=lambda q:q.area) if hasattr(g,'geoms') else g;full=g;x0,_,x1,y1=g.bounds;rows=[]
    webs=[bx(q-32,-1,q+32,2000) for q in cross]+[bx(-2000,0,2000,45)]
    if y1>450:webs.append(bx(-2000,330,2000,390))
    inner=g.buffer(-62 if up else -45).difference(unary_union(webs))
    for q in (inner.geoms if hasattr(inner,'geoms') else [inner]):
        q=q.buffer(-14).buffer(14)
        if q.area>5000:g=g.difference(q)
    for q in cross:
        l=full.intersection(LineString([(q,0),(q,3000)]))
        if l.is_empty or l.length<40:continue
        h=H.get(q,l.bounds[3])
        # height of the lower of the two edges of the slot
        g=g.difference(bx(q-SLOT/2,-5,q+SLOT/2,h/2+.6) if bottom_slot else bx(q-SLOT/2,h/2-.6,q+SLOT/2,3000));rows.append((q,h))
    tabs=[];b=full.intersection(bx(-3000,0,3000,.5)).bounds;E=sorted([b[0]]+[q for q,_ in rows]+[b[2]])
    for a,c_ in zip(E,E[1:]):
        if c_-a>110:mid=(a+c_)/2;tabs.append(mid)
    tabs=[min(tabs),max(tabs)] if len(tabs)>2 else tabs
    for t in tabs:g=g.union(bx(t-30,-TH,t+30,1))
    if hasattr(g,'geoms'):g=max(g.geoms,key=lambda q:q.area)
    return g,tabs
def build(m,up):
    P='U' if up else 'L';out={};HT={}
    for i,c in enumerate(ST):
        cr=[]
        for q in LX:
            l=sec(m,1,c).intersection(LineString([(q,0),(q,3000 if up else -3000)]))
            if not l.is_empty and l.length>=40:cr.append(q);HT[(q,c)]=l.length
        g,t=rib(m,1,c,up,cr,True,{q:HT[(q,c)] for q in cr})
        if g is not None:out[f'{P}S{i+1}']=dict(g=g,axis=1,c=c,tabs=t)
    for i,c in enumerate(LX):
        cr=[ST[int(k[2:])-1] for k in list(out) if k[1]=='S' and not sec(m,1,ST[int(k[2:])-1]).intersection(LineString([(c,0),(c,3000 if up else -3000)])).is_empty and sec(m,1,ST[int(k[2:])-1]).intersection(LineString([(c,0),(c,3000 if up else -3000)])).length>=40]
        g,t=rib(m,0,c,up,cr,False,{y:HT[(c,y)] for y in cr})
        if g is not None:out[f'{P}X{i+1}']=dict(g=g,axis=0,c=c,tabs=t)
    b=sec(m,2,.2 if up else -.2);b=Polygon(max(b.geoms,key=lambda q:q.area).exterior if hasattr(b,'geoms') else b.exterior)
    for k,v in out.items():
        for t in v['tabs']:
            r=bx(t-30.5,v['c']-SLOT/2,t+30.5,v['c']+SLOT/2) if v['axis']==1 else bx(v['c']-SLOT/2,t-30.5,v['c']+SLOT/2,t+30.5);b=b.difference(r)
    for x,y,w,h in((0,-430,200,120),(0,-190,150,110),(0,60,150,110),(0,310,150,110)):b=b.difference(bx(x-w/2,y-h/2,x+w/2,y+h/2).buffer(12))
    out[f'{P}B']=dict(g=b.simplify(.05),axis=2,c=0,tabs=[]);return out
def nest(parts,gap=9,res=6):
    """raster nesting, four rotations, biggest first"""
    from scipy.signal import fftconvolve
    from matplotlib.path import Path as MP
    W_,H_=int(SHEET[0]//res),int(SHEET[1]//res);sheets=[];pos={}
    def ras(g):
        g=g.buffer(gap/2+res*.5);x0,y0,x1,y1=g.bounds;nx,ny=int(np.ceil((x1-x0)/res))+1,int(np.ceil((y1-y0)/res))+1;X,Y=np.meshgrid(x0+(np.arange(nx)+.0)*res,y0+np.arange(ny)*res);M_=shapely.contains_xy(g,X.ravel(),Y.ravel()).reshape(ny,nx);return M_,x0,y0
    for k in sorted(parts,key=lambda k:-parts[k].area):
        best=None
        for si in range(len(sheets)+1):
            if si==len(sheets):sheets.append(np.zeros((H_,W_)))
            for rot in(0,90,180,270):
                g=AF.rotate(parts[k],rot,origin=(0,0));M_,x0,y0=ras(g)
                if M_.shape[0]>H_ or M_.shape[1]>W_:continue
                c=fftconvolve(sheets[si],M_[::-1,::-1].astype(float),'valid')<.5
                if c.any():
                    y,x=np.argwhere(c)[0]
                    sc=y+M_.shape[0]+.01*x
                    if best is None or sc<best[0]:best=(sc,si,rot,x,y,x0,y0,M_)
            if best:break
        assert best,k
        _,si,rot,x,y,x0,y0,M_=best;sheets[si][y:y+M_.shape[0],x:x+M_.shape[1]]+=M_;pos[k]=(si,rot,x*res-x0,y*res-y0)
    return len(sheets),pos
def rings(g):
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        yield np.array(q.exterior.coords),False
        for i in q.interiors:yield np.array(i.coords),True
def write(name,parts,labels,size,folder):
    """one sheet: DXF, SVG and full-size PDF"""
    d=ezdxf.new('R2010');d.units=4;ms=d.modelspace();d.layers.add('CUT_OUTSIDE',color=1);d.layers.add('CUT_INSIDE',color=5);d.layers.add('ENGRAVE',color=3);d.layers.add('SHEET',color=8);w,h=size
    ms.add_lwpolyline([(0,0),(w,0),(w,h),(0,h)],close=True,dxfattribs=dict(layer='SHEET'));sv=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="none" stroke="#999" stroke-width="1"/>']
    from reportlab.pdfgen import canvas
    c=canvas.Canvas(f'{BD}/{folder}/{name}.pdf',pagesize=(w*72/25.4,h*72/25.4));c.scale(72/25.4,72/25.4);c.setLineWidth(.35)
    for k,g in parts.items():
        for p,ins in rings(g):
            ms.add_lwpolyline([tuple(q) for q in p[:-1]],close=True,dxfattribs=dict(layer='CUT_INSIDE' if ins else 'CUT_OUTSIDE'));sv.append('<path fill="none" stroke="%s" stroke-width=".4" d="M%sZ"/>'%('#00f' if ins else '#f00','L'.join(f'{a:.2f} {h-b:.2f}' for a,b in p[:-1])));t=c.beginPath();t.moveTo(*p[0]);[t.lineTo(*q) for q in p[1:-1]];t.close();c.drawPath(t)
        x,y=labels[k];ms.add_text(k,height=14,dxfattribs=dict(layer='ENGRAVE')).set_placement((x,y),align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER);sv.append(f'<text x="{x:.1f}" y="{h-y:.1f}" font-family="sans-serif" font-size="16" text-anchor="middle" fill="#0a0">{k}</text>');c.setFont('Helvetica-Bold',14);c.drawCentredString(x,y-4,k)
    c.setFont('Helvetica',10);c.drawString(12,h-16,f'Peel P50 buck, {name}, 1:1');c.save();d.saveas(f'{BD}/{folder}/{name}.dxf');open(f'{BD}/{folder}/{name}.svg','w').write('\n'.join(sv)+'</svg>')
def lab(g):
    c=shapely.maximum_inscribed_circle(g,1.).coords[0];return c[0],c[1]
if __name__=='__main__':
    t0=time.time();os.makedirs(BD+'/cut_sheets_12mm',exist_ok=True);m,o,R=skmesh();print('mesh',round(time.time()-t0,1));A={**build(m,True),**build(m,False)};print(len(A),'ribs',round(time.time()-t0,1))
    pickle.dump(dict(ribs=A,o=o,R=R),open(W+'/buck.pkl','wb'));n,pos=nest({k:v['g'] for k,v in A.items()});print('sheets',n,round(time.time()-t0,1))
    for si in range(n):
        P={k:AF.translate(AF.rotate(A[k]['g'],p[1],origin=(0,0)),p[2],p[3]) for k,p in pos.items() if p[0]==si};L={k:lab(P[k]) for k in P}
        u=unary_union(list(P.values()));b=u.bounds;ov=sum(P[k].area for k in P)-u.area;print(f'sheet {si+1}:',sorted(P),'inside',b[0]>=0 and b[1]>=0 and b[2]<=SHEET[0] and b[3]<=SHEET[1],'overlap',round(ov,2),'used %.0f%%'%(u.area/SHEET[0]/SHEET[1]*100));write(f'sheet_{si+1:02d}',P,L,SHEET,'cut_sheets_12mm')
    pickle.dump(dict(ribs=A,o=o,R=R,pos=pos,n=n),open(W+'/buck.pkl','wb'))
