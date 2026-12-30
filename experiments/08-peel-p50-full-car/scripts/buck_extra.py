"""Flat panels for the wells, engine bay, rear tunnel and foot pan, flat patterns for the glass, outline templates, and the bulge former."""
from buck import *
from body import p_door,p_dr,p_ws,p_sd,p_rw,p_dw,FR,grow
from scipy.optimize import least_squares
from scipy.sparse import lil_matrix
from scipy.spatial import Delaunay
f4=W+'/skin4.stl';m4=trimesh.load(f4) if os.path.exists(f4) else None
if m4 is None:m4=mesh(skin(4),.05,.04);m4.export(f4)
m4.merge_vertices(digits_vertex=5)
def plane(o,x,y,clip):
    """section of the inside of the body by a plane, limited to clip (plane coordinates)"""
    o,x,y=map(lambda v:np.array(v,float),(o,x,y));x/=np.linalg.norm(x);y/=np.linalg.norm(y);s=m4.section(plane_origin=o,plane_normal=np.cross(x,y));g=Polygon()
    for d in s.discrete:p=Polygon(np.c_[(d-o)@x,(d-o)@y]).buffer(0);g=g.symmetric_difference(p)
    g=g.intersection(Polygon(clip));return max(g.geoms,key=lambda q:q.area).simplify(.05) if hasattr(g,'geoms') else g.simplify(.05)
R_=lambda a,b,c,d:[(a,c),(b,c),(b,d),(a,d)]
def panels():
    P={};FW=[(-760,60),(-760,350),(-345,350),(-300,335),(-262,150),(-240,60)]
    P['FW1 front well, inner wall']=(plane((280,0,0),(0,1,0),(0,0,1),FW),2)
    for i,(a,b) in enumerate(((1,2),(2,3),(3,4))):
        A,B=np.array(FW[a],float),np.array(FW[b],float);L=np.linalg.norm(B-A);d=(B-A)/L;P[f'FW{i+2} front well, '+('roof','upper slope','back slope')[i]]=(plane((280,A[0],A[1]),(1,0,0),(0,d[0],d[1]),R_(0,400,0,L)),2)
    EB=[(-235,60),(-235,372),(38,372),(108,190),(108,60)];P['EB1 engine bay, inner wall']=(plane((-292,0,0),(0,1,0),(0,0,1),EB),1)
    for i,(a,b) in enumerate(((0,1),(1,2),(2,3),(3,4))):
        A,B=np.array(EB[a],float),np.array(EB[b],float);L=np.linalg.norm(B-A);d=(B-A)/L;P[f'EB{i+2} engine bay, '+('front wall','roof','rear slope','rear wall')[i]]=(plane((-292,A[0],A[1]),(-1,0,0),(0,d[0],d[1]),R_(0,400,0,L)),1)
    P['RT1 rear tunnel, front wall']=(plane((-36,424,0),(1,0,0),(0,0,1),R_(-99,99,0,350)),1)
    for i,x in enumerate((-135,63)):P[f'RT{i+2} rear tunnel, '+('right','left')[i]+' wall']=(plane((x,424,0),(0,1,0),(0,0,1),R_(0,330,0,350)),1)
    P['RT4 rear tunnel, roof']=(plane((-36,424,350),(1,0,0),(0,1,0),R_(-99,99,0,330)),1)
    pan=[(-170,-360),(170,-360),(170,-285),(55,-115),(-55,-115),(-170,-285)];P['FP1 foot pan, bottom']=(Polygon(pan),1)
    for i,(a,b) in enumerate(((0,1),(1,2),(2,3),(3,4))):
        A,B=np.array(pan[a],float),np.array(pan[b],float);L=np.linalg.norm(B-A);d=(B-A)/L;s=m4.section(plane_origin=[A[0],A[1],0],plane_normal=[-d[1],d[0],0]);t=np.linspace(0,L,12);lo=[]
        for q in t:
            l,_,_=m4.ray.intersects_location([[*(A+d*q),320]],[[0,0,-1]]);lo.append(float(l[:,2].min()))
        P[f'FP{i+2} foot pan, '+('front','side','slant','back')[i]+' strip']=(Polygon([(0,0),(L,0)]+[(q,z-179) for q,z in zip(t[::-1],lo[::-1])]),2 if i in(1,2) else 1)
    P['BU1 bulge former, side']=(Polygon([(118*np.cos(a),94*np.sin(a)) for a in np.linspace(0,2*np.pi,72)]).difference(bx(-SLOT/2,0,SLOT/2,200)),1);P['BU2 bulge former, across']=(Polygon([(62*np.cos(a),94*np.sin(a)) for a in np.linspace(0,2*np.pi,72)]).difference(bx(-SLOT/2,-200,SLOT/2,0)),1)
    return {k:v for k,v in P.items() if v[0].area>100}
def unroll(out2,pl,m):
    """flat pattern of a slightly curved window: keep all edge lengths, least squares"""
    P=Polygon(out2).buffer(-3.5);b=P.bounds;st=22.;ex=np.array([P.exterior.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,120,endpoint=False)]);X,Y=np.meshgrid(np.arange(b[0],b[2],st),np.arange(b[1],b[3],st));I_=np.c_[X.ravel(),Y.ravel()];I_=I_[shapely.contains_xy(P.buffer(-9),I_[:,0],I_[:,1])];p=np.vstack([ex,I_])
    o=np.array([tuple(pl.from_local_coords(Vector(float(a),float(b_),0))) for a,b_ in p]);n=np.array(tuple(pl.z_dir));q=[]
    for a in o:
        l,_,_=m.ray.intersects_location([a-n*900,],[n]);l=np.asarray(l).reshape(-1,3);l=l[np.argmin(np.abs((l-a)@n))];q.append(l)
    q=np.array(q);t=Delaunay(p).simplices;t=t[shapely.contains_xy(P.buffer(.5),*p[t].mean(1).T)];e=np.unique(np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),1),axis=0);L=np.linalg.norm(q[e[:,0]]-q[e[:,1]],axis=1);N=len(p)
    S=lil_matrix((len(e),2*N));r=np.arange(len(e))
    for k in(0,1):S[r,2*e[:,0]+k]=1;S[r,2*e[:,1]+k]=1
    r=least_squares(lambda u:np.linalg.norm(u.reshape(-1,2)[e[:,0]]-u.reshape(-1,2)[e[:,1]],axis=1)-L,p.ravel(),jac_sparsity=S,max_nfev=40);u=r.x.reshape(-1,2);dev=np.abs((q-q.mean(0))@np.linalg.svd(q-q.mean(0))[2][2]).max()
    return Polygon(u[:120]),np.abs(r.fun/L).max()*100,dev
if __name__=='__main__':
    t0=time.time()
    for d in('flat_panels','glass_patterns','outline_templates'):os.makedirs(f'{BD}/{d}',exist_ok=True)
    P=panels();rows=[]
    for k,(g,q) in P.items():rows.append((k,q,*[round(b) for b in (g.bounds[2]-g.bounds[0],g.bounds[3]-g.bounds[1])]));print(rows[-1],g.is_valid)
    allp={}
    for k,(g,q) in P.items():
        for i in range(q):allp[k.split()[0]+('' if q==1 else ' L' if i==0 else ' R')]=g if i==0 else AF.scale(g,-1,1)
    n,pos=nest(allp)
    for si in range(n):
        Q={k:AF.translate(AF.rotate(allp[k],p[1],origin=(0,0)),p[2],p[3]) for k,p in pos.items() if p[0]==si};write(f'panels_sheet_{si+1}',Q,{k:lab(Q[k]) for k in Q},SHEET,'flat_panels')
    print('panel sheets',n,round(time.time()-t0,1));gl={}
    m0=m4
    for nm,o2,pl in(('windscreen',p_ws,FR),('side_window_right',p_sd,SIDE),('rear_window',p_rw,REAR),('door_window',p_dw,SIDE)):
        if nm=='side_window_right':mm=m4.slice_plane([0,0,0],[-1,0,0])
        elif nm=='door_window':mm=m4.slice_plane([0,0,0],[1,0,0])
        else:mm=m4
        g,er,dev=unroll(o2,pl,mm);b=g.bounds;g=AF.translate(g,20-b[0],20-b[1]);gl[nm]=dict(size=(round(b[2]-b[0]),round(b[3]-b[1])),stretch=round(er,2),bow=round(dev,1));print(nm,gl[nm]);write(nm,{nm.replace('_',' '):g},{nm.replace('_',' '):lab(g)},(round(b[2]-b[0]+40),round(b[3]-b[1]+40)),'glass_patterns')
    for nm,o2 in(('door_opening',p_dr),('door_panel_3mm_smaller',p_door),('windscreen_opening',p_ws),('side_window_opening',p_sd),('rear_window_opening',p_rw),('door_window_opening',p_dw)):
        g=Polygon(o2);b=g.bounds;g=AF.translate(g,20-b[0],20-b[1]);write(nm,{nm.replace('_',' '):g},{nm.replace('_',' '):lab(g)},(round(b[2]-b[0]+40),round(b[3]-b[1]+40)),'outline_templates')
    json.dump(dict(panels=rows,glass=gl),open(W+'/buck_extra.json','w'));print(round(time.time()-t0,1))
