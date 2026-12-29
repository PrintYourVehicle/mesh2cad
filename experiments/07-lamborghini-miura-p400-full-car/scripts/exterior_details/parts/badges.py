"""Rear scripts, door-side badges, roof vent inserts + cutters.   python3 parts/badges.py [quick]"""
import sys, bpy; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))))
from common import *
import build123d as b, trimesh
import common
tess=common.tess
from shapely.geometry import Polygon; from shapely.ops import unary_union
from mathutils.bvhtree import BVHTree
MATE=dict(script_embed=.9,     # mm the lettering reaches behind the body surface (measured in the source)
          badge_embed=2.0,     # mm the door-side badge bases reach into the panel
          roof_wall=3.0,       # roof panel thickness: the insert's top face sits this far under the outer skin
          roof_rear_lap=5.0,   # the plate reaches this far behind the slots (the roof ends about 9 mm behind them)
          slot_grow=0.0)       # added all round every roof slot
def V3(p): return b.Vector(*map(float,p))

# ---------- 2D outline -> lines + splines ----------
def fair(Q,t0,t1):
    """one spline through a run of points that cannot overshoot: circle-arc tangents at every point, sampled as short cubics, then interpolated"""
    l=np.linalg.norm(np.diff(Q,axis=0),axis=1); e=np.diff(Q,axis=0)/l[:,None]; t=np.empty_like(Q); t[0],t[-1]=t0,t1
    if len(Q)>2: t[1:-1]=(e[:-1]*l[1:,None]+e[1:]*l[:-1,None])/(l[:-1]+l[1:])[:,None]
    t/=np.linalg.norm(t,axis=1)[:,None]
    from nanocct.Geom import Geom_BSplineCurve; from nanocct.gp import gp_Pnt; from nanocct.NCollection import NCollection_Array1 as A1
    from nanocct.BRepBuilderAPI import BRepBuilderAPI_MakeEdge
    R=[Q[0]]
    for i in range(len(l)): R+=[Q[i]+t[i]*l[i]/3,Q[i+1]-t[i+1]*l[i]/3,Q[i+1]]
    po=A1[gp_Pnt](1,len(R)); kn=A1[float](1,len(Q)); mu=A1[int](1,len(Q)); u=np.r_[0,np.cumsum(l)]
    for i,p in enumerate(R): po.SetValue(i+1,gp_Pnt(float(p[0]),float(p[1]),0.))
    for i in range(len(Q)): kn.SetValue(i+1,float(u[i])); mu.SetValue(i+1,4 if i in (0,len(Q)-1) else 3)
    c=Geom_BSplineCurve(po,kn,mu,3)
    for i in range(2,len(Q)): c.RemoveKnot(i,2,1e-3)
    return b.Edge(BRepBuilderAPI_MakeEdge(c).Edge())
def square_corners(P, short=.6, long=1.3):
    """a tiny bevel side between two long sides is a game-mesh corner: put the sharp corner back"""
    P=np.asarray(P); P=P[:-1] if np.allclose(P[0],P[-1]) else P; i=0
    while i<len(P) and len(P)>4:
        n=len(P); a,p,q,d=P[i-1],P[i],P[(i+1)%n],P[(i+2)%n]; e,f=p-a,d-q; X=e[0]*f[1]-e[1]*f[0]
        if np.linalg.norm(q-p)<short and np.linalg.norm(e)>long and np.linalg.norm(f)>long and abs(X)>.6*np.linalg.norm(e)*np.linalg.norm(f):
            w=q-a; s=(w[0]*f[1]-w[1]*f[0])/X; c=a+s*e
            if np.linalg.norm(c-p)<1.2: P[i]=c; P=np.delete(P,(i+1)%n,0); continue
        i+=1
    return P
def ring_edges(P, corner=38, straight=3.5, bend=30):
    """closed polyline -> edges. Vertices turning more than `corner` deg stay corners; sides longer than `straight` stay straight lines;
    runs of short sides become one spline, tangent to the straight lines it joins."""
    P=np.asarray(P); P=P[:-1] if np.allclose(P[0],P[-1]) else P; n=len(P); d=np.roll(P,-1,0)-P; L=np.linalg.norm(d,axis=1); u=d/L[:,None]
    turn=np.degrees(np.arccos(np.clip((np.roll(u,1,0)*u).sum(1),-1,1))); cor=turn>corner; st=L>straight
    brk=[i for i in range(n) if cor[i] or st[i] or st[i-1]]
    if not brk: return [b.Spline(*[tuple(p) for p in P],periodic=True)]
    E=[]
    for a,c in zip(brk,brk[1:]+[brk[0]+n]):
        idx=[k%n for k in range(a,c+1)]; Q=P[idx]
        if len(Q)==2: E.append(b.Line(tuple(Q[0]),tuple(Q[1]))); continue
        t0=u[(a-1)%n] if st[(a-1)%n] and not cor[a%n] else None; t1=u[c%n] if st[c%n] and not cor[c%n] else None
        def end(q0,q1,q2):          # natural end tangent of the arc through three points
            a1,a2=q1-q0,q2-q1; l1,l2=np.linalg.norm(a1),np.linalg.norm(a2); t=a1/l1-(a2/l2-a1/l1)*l1/(l1+l2); return t/np.linalg.norm(t)
        t0=end(*Q[:3]) if t0 is None else t0; t1=-end(*Q[::-1][:3]) if t1 is None else t1
        E.append(fair(Q,t0,t1))
    return E
def face2d(poly, **k):
    sh=k.pop('short',.6); w=[b.Wire(ring_edges(square_corners(r.coords,sh),**k)) for r in (poly.exterior,*poly.interiors)]; f=b.Face(w[0],w[1:]); return f if f.normal_at().Z>0 else -f

debug={}
# ---------- scripts on the tail ----------
def script(name, VF, simp, **k):
    V,F=VF; c=np.linalg.svd(V-V.mean(0),full_matrices=False)[2]; n=c[2]*np.sign(c[2][1]); ex=np.array([-1.,0,0]); ex-=n*(ex@n); ex/=np.linalg.norm(ex); ey=np.cross(n,ex); o=V.mean(0); h=(V-o)@n; top=np.median(h[h>h.max()-.6]); bot=h.min(); P=np.c_[(V-o)@ex,(V-o)@ey]
    m=trimesh.Trimesh(V,tris(F),process=False); q=(m.face_normals@n)>.95; U=unary_union([Polygon(P[t]).buffer(.01) for t in m.faces[q]])
    U=U.buffer(.35,join_style=2).buffer(-.15,join_style=2)         # close slivers; +0.2 = half of the source's 0.43 mm side bevel
    U=max(getattr(U,'geoms',[U]),key=lambda g:g.area); U=Polygon(U.exterior,[i for i in U.interiors if Polygon(i).area>3]).simplify(simp)
    f=face2d(U,**k); debug[name]=(U,f); s=b.extrude(f,top-bot); s=s.solids()[0]
    pl=b.Plane(origin=V3(o+n*bot),x_dir=V3(ex),z_dir=V3(n)); print(name,'thickness',round(top-bot,2),'faces',len(s.faces()),'stands proud',round(top-bot-MATE['script_embed'],2))
    return Part(name,pl.location*s,'chrome',VF,'outline traced from the mesh lettering, thickness measured; square top edge (the source has a 0.4 mm soft bevel there)')
def scripts():
    I=islands(*src('bumperREmblem_a blkplastic_sgl')); A=[i for i in I if i[0][:,0].mean()>0][0]; L=[i for i in I if i[0][:,0].mean()<0][0]
    lam,miu=A,L       # Lamborghini sits on the car's left (+x)
    return [script('script_lamborghini',lam,.05,straight=1.6),script('script_miura',miu,.05,straight=9,corner=40,short=1.1)]

# ---------- badge behind the door ----------
def local(V):
    c=np.linalg.svd(V-V.mean(0),full_matrices=False)[2]; return c
def side_badges():
    BV,BF=join(*[src(k) for k in names() if k.endswith(' carpaint') and 'Jamb' not in k])
    def L(n): return [i for i in islands(*src(n)) if i[0][:,0].mean()>0]
    blk=L('bodyEmblem_a blkplastic_sgl'); chrome=L('bodyEmblem_a chrome'); mark=[c for c in chrome if np.ptp(c[0][:,2])>30][0]; bar=[c for c in chrome if np.ptp(c[0][:,2])<30][0]
    def frame(V):
        A=np.c_[V[:,1],V[:,2],np.ones(len(V))]; k=np.linalg.lstsq(A,V[:,0],rcond=None)[0]; n=np.array([1,-k[0],-k[1]]); n/=np.linalg.norm(n); ey=np.array([0,0,1.])-n*n[2]; ey/=np.linalg.norm(ey); ex=np.cross(ey,n); return n,ex,ey
    # the 'b' mark: black base, chrome face on it; both outlines are the mesh's own front loops
    lp=boundary_loops(*mark); out_l=max(lp,key=lambda l:np.ptp(l[:,2])); in_l=min(lp,key=lambda l:np.ptp(l[:,2])); n,ex,ey=frame(np.vstack(lp)); o=out_l.mean(0)
    hb=[(l-o)@n for i in blk for l in boundary_loops(*i)]; H=np.concatenate(hb); hm=(mark[0]-o)@n; print('mark heights: black',H.min().round(2),H.max().round(2),'chrome',hm.min().round(2),hm.max().round(2))
    pj=lambda l:np.c_[(l-o)@ex,(l-o)@ey]; big=max((l for l in boundary_loops(*max(blk,key=lambda i:len(i[1])))),key=lambda l:np.ptp(l[:,2]))
    G=Polygon(pj(out_l),[pj(in_l)]).buffer(0); T=BVHTree.FromPolygons([tuple(v) for v in BV],[tuple(map(int,t)) for t in tris(BF)])
    def body_h(p): 
        r=T.ray_cast(tuple(p+n*40),tuple(-n)); return (np.array(r[0])-o)@n
    hbod=np.array([body_h(p) for p in out_l]); print('body under mark',hbod.round(2)); zb=hbod.min()-MATE['badge_embed']; top=np.percentile(hm,95); mid=H.max()
    def prism(g,z0,z1): return b.Plane(origin=V3(o+n*z0),x_dir=V3(ex),z_dir=V3(n)).location*b.extrude(face2d(g,corner=1,straight=.1),z1-z0)
    cham=lambda s,d:b.chamfer(s.faces().sort_by(lambda f:np.dot(tuple(f.center()),n))[-1].edges(),d)
    srcb=join(*blk); base=G.buffer(.5,join_style=2); 
    parts=[Part('side_mark_base_left',prism(base,zb,mid).solids()[0],'black',srcb,'black base under the chrome b mark'),
           Part('side_mark_left',cham(prism(G,mid,top),.3).solids()[0],'chrome',mark,'chrome b mark (Bertone), straight-sided as in the mesh')]
    # the bar: frame with a sunk insert
    V=bar[0]; n,ex,ey=frame(np.vstack(boundary_loops(*bar)[-1:])); il=boundary_loops(*bar)[-1]; o=il.mean(0); h=(V-o)@n; P=pj(V); w,hh=np.ptp(P[:,0]),np.ptp(P[:,1]); iw,ih=np.ptp(pj(il)[:,0]),np.ptp(pj(il)[:,1]); c=(P.max(0)+P.min(0))/2
    hb=min(body_h(o+ex*s*w/2+ey*t*hh/2) for s in (-1,1) for t in (-1,1)); print('bar',w.round(1),hh.round(1),'insert',iw.round(1),ih.round(1),'top',h.max().round(2),'body',round(hb,2))
    pl=b.Plane(origin=V3(o+ex*c[0]+ey*c[1]+n*(hb-MATE['badge_embed'])),x_dir=V3(ex),z_dir=V3(n)); t=h.max()-hb+MATE['badge_embed']; sink=h.max()-0
    s=b.extrude(b.RectangleRounded(w,hh,.6),t); s=b.chamfer(s.faces().sort_by(b.Axis.Z)[-1].edges(),.25)-b.Pos(0,0,t-sink-1)*b.extrude(b.RectangleRounded(iw,ih,.3),5)
    ins=b.Pos(0,0,t-sink-1)*b.extrude(b.RectangleRounded(iw-.1,ih-.1,.3),1)
    parts+=[Part('side_bar_left',(pl.location*s).solids()[0],'chrome',bar,'chrome frame, size measured'),Part('side_bar_insert_left',(pl.location*ins).solids()[0],'black',None,'plain insert: the source only has a picture here (its lettering is not in the mesh)')]
    # right side: same badge turned half a turn about the vertical, so the mark still reads correctly (as in the source)
    yc=(701.15 if True else 0); R=b.Location((0,2*yc*0,0)); r=[]
    for p in parts:
        sh=p.shape.rotate(b.Axis((0,yc,0),(0,0,1)),180); sv=None if p.src is None else (p.src[0]*[-1,-1,1]+[0,2*yc,0],p.src[1]); r.append(Part(p.name.replace('_left','_right'),sh,p.mat,sv,p.note))
    return parts+r

# ---------- roof vents ----------
def roof():
    BV,BF=src('body_a carpaint'); S=[l for l in boundary_loops(BV,BF) if 690<l[:,1].mean()<800 and np.ptp(l,axis=0).max()<150 and l[:,0].mean()>0]; S.sort(key=lambda l:l[:,0].mean()); S=np.array([(l.min(0),l.max(0)) for l in S])
    w=(S[:,1,0]-S[:,0,0]).mean(); L=(S[:,1,1]-S[:,0,1]).mean(); xc=S[:,:,0].mean(1); y0=float(S[:,:,1].mean()); w,L=float(w),float(L); pit=np.polyfit(np.arange(len(xc)),xc,1); print('slots',len(S),'w',round(w,2),'len',round(L,2),'pitch',pit.round(3),'pitch resid',np.abs(np.polyval(pit,np.arange(len(xc)))-xc).max().round(2),'y',round(y0,1))
    # smooth roof skin under the slots: even-in-x polynomial through the source's outer vertices
    m=trimesh.Trimesh(BV,tris(BF),process=False); T=BVHTree.FromPolygons([tuple(v) for v in BV],[tuple(map(int,t)) for t in m.faces]); G=[(x,y) for x in np.linspace(100,480,40) for y in (680,687,y0,771,778)]; Z=[]
    for x,y in G: r=T.ray_cast((x,y,1200.),(0,0,-1)); Z.append(r[0][2] if r[0] else np.nan)
    G=np.array(G);Z=np.array(Z); ok=Z>880; G,Z=G[ok],Z[ok]; bas=lambda x,y:np.stack([x**0,(x/400)**2,(x/400)**4,(y-y0)/40,((y-y0)/40)**2,(x/400)**2*(y-y0)/40],-1)
    for _ in range(3): k=np.linalg.lstsq(bas(G[:,0],G[:,1]),Z,rcond=None)[0]; e=Z-bas(G[:,0],G[:,1])@k; q=abs(e)<max(.6,2.5*np.std(e)); G,Z=G[q],Z[q]
    print('roof fit',len(Z),'resid',np.abs(e[q]).max().round(2)); z=lambda x,y:float(bas(np.asarray(float(x)),np.asarray(float(y)))@k)
    n=len(xc); xs=[float(v) for v in np.polyval(pit,np.arange(n))]; g=2*MATE['slot_grow']; slot=lambda x:b.Pos(x,y0,0)*b.Rot(0,0,90)*b.SlotOverall(L+g,w+g)
    cut=[Part(f'roof_slot_cutter_{i+1:02d}_left',b.Pos(0,0,z(x,y0)-14)*b.extrude(slot(x),28).solids()[0],'steel',None,'tool body: subtract from the roof panel') for i,x in enumerate(xs)]
    x0,x1,y_0,y_1=xs[0]-14,xs[-1]+14,y0-L/2-12,y0+L/2+MATE['roof_rear_lap']
    off=MATE['roof_wall']; f=b.Face.make_surface_from_array_of_points([[b.Vector(float(x),float(y),z(x,y)-off) for y in np.linspace(y_0-3,y_1+3,6)] for x in np.linspace(x0-3,x1+3,16)])
    pl=b.extrude(f,2.0,dir=(0,0,-1)); trim=b.Pos((x0+x1)/2,(y_0+y_1)/2,800)*b.extrude(b.RectangleRounded(x1-x0,y_1-y_0,8),200); pl=(pl&trim)
    sl=b.Sketch()+[slot(x) for x in xs]; pl=(pl-b.Pos(0,0,800)*b.extrude(sl,200)).solids()[0]
    ins=Part('roof_vent_insert_left',pl,'black',None,'2 mm slotted plate under the roof skin; slot size, count, pitch and place measured, plate itself is ours')
    return ins,cut
if __name__=='__main__':
    q='quick' in sys.argv; ins,cut=roof()
    run_group('badges',scripts()+side_badges()+[ins,mirror(ins)],bop=not q)
    run_group('roof_vent_cutters',cut+[mirror(c) for c in cut],bop=False)
