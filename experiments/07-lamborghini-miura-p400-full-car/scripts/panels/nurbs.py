"""Skin cage -> a few large EXACT uniform bicubic B-spline faces (the cage is the control net), then trimmed into panels with OpenCASCADE."""
import json,numpy as np,skinlib as S
from OCP.gp import gp_Pnt
from OCP.collections import Array2_gp_Pnt as TColgp_Array2OfPnt,HArray1_gp_Pnt as TColgp_HArray1OfPnt
from OCP.collections import Array1_double as TColStd_Array1OfReal,Array1_int as TColStd_Array1OfInteger
from OCP.Geom import Geom_BSplineSurface
from OCP.GeomAPI import GeomAPI_Interpolate,GeomAPI_PointsToBSpline
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
def surf(net):
    """net (n,m,3) including one ghost row all round -> Geom_BSplineSurface over the inner cells, clamped by Segment"""
    n,m=net.shape[:2];A=TColgp_Array2OfPnt(1,n,1,m)
    for i in range(n):
        for j in range(m): A.SetValue(i+1,j+1,gp_Pnt(*map(float,net[i,j])))
    def kn(q):
        K=TColStd_Array1OfReal(1,q+4);M=TColStd_Array1OfInteger(1,q+4)
        for i in range(q+4): K.SetValue(i+1,float(i-3));M.SetValue(i+1,1)
        return K,M
    ku,mu=kn(n);kv,mv=kn(m);s=Geom_BSplineSurface(A,ku,kv,mu,mv,3,3);s.Segment(0.,float(n-3),0.,float(m-3));return s
def skin_nets():
    c=json.load(open(S.SKIN));P=np.array(c['P']);mir=np.array(c['mir']);nh=c['half'];key={tuple(k):i for i,k in enumerate(map(tuple,c['keys']))}
    iD,iR,iA,iDoor,NU,NV,NA=[c[k] for k in('iD','iR','iA','iDoor','NU','NV','NA')];nR=iA-iR+1
    R=lambda k:P[key[k]];L=lambda k:P[mir[key[k]]]
    def full(f,kmax): return np.array([f(-k,L) for k in range(kmax,0,-1)]) if False else None
    def sym(get,kmin,kmax):                      # rows of points for stations -kmax..kmax (mirrored) or kmin..kmax
        rows=[]
        for k in range(kmin,kmax+1): rows.append(np.array([ (R if k>=0 else L)(q) for q in get(abs(k))]))
        return np.array(rows)
    ref=lambda a,ax,e: np.concatenate(([2*np.take(a,[0],ax)-np.take(a,[1],ax)] if e[0] else [])+[a]+([2*np.take(a,[-1],ax)-np.take(a,[-2],ax)] if e[1] else []),ax)
    N={}
    # side: whole car round the nose, rows b1..b(NV-2), neighbours b0 and b(NV-1)
    N['side']=ref(sym(lambda k:[('b',k,j) for j in range(0,NV)],-(NU-1),NU-1),0,(1,1))
    kE=min(k for k in range(NU) if ('e',k,1) in key)
    N['sill_row']=ref(sym(lambda k:[('b',k,NV-3),('b',k,NV-2),('b',k,NV-1)][:3],-(kE-1),kE-1),1,(0,1))   # b(NV-2)..b(NV-1) ahead of the valance
    N['sill_row']=N['sill_row']
    N['upper']=sym(lambda k:[('b',k,j) for j in range(-NA,3)],-iDoor,iDoor)                      # a4..b1, over the nose, crown, door top (cells up to iDoor-1)
    # hood: columns -7..7 (neighbour = pole line), rows a4 .. last
    def col(m): 
        if m<iD: return [('b',m,j) for j in range(-3,-NA-1,-1)]+[('h',m,i) for i in range(nR)]
        return None
    H=[]
    for m in range(-iD,iD+1):
        a=abs(m);G=R if m>=0 else L
        if a<iD: H.append([G(q) for q in col(a)])
        else: H.append(None)
    # the pole line as the neighbour column: a3, a4 of the diagonal, then a5 (pole) and the pole line's rows
    for s_,G in ((0,L),(-1,R)): H[s_]=[G(('b',iD,-3)),G(('b',iD,-4)),G(('b',iD,-NA))]+[G(('b',iR+i,-NA)) for i in range(nR)]
    N['hood']=ref(np.array(H),1,(0,1))
    for s_,G in (('L',L),('R',R)):               # rear outer hood: columns m=7..pole line..a4, rows behind the pole
        N['hood_out'+s_]=ref(np.array([[G(('h',iD-2,i)) ,G(('h',iD-1,i)),G(('b',iR+i,-NA)),G(('b',iR+i,-NA+1)),G(('b',iR+i,-NA+2))] for i in range(-1,nR)] if False else
            [[G(('b',iD-2,-NA)),G(('b',iD-1,-NA)),G(('b',iD,-NA)),G(('b',iD,-NA+1)),G(('b',iD,-NA+2))]]*0+[[G(('h',iD-2,i)),G(('h',iD-1,i)),G(('b',iR+i,-NA)),G(('b',iR+i,-NA+1)),G(('b',iR+i,-NA+2))] for i in range(nR)]),0,(0,0))
        # door ledge inside a4 (only the strip a5..a4 along the door)
        N['ledge'+s_]=ref(np.array([[G(('b',k,j)) for j in range(-NA,-2)] for k in range(iA+1,iDoor+1)]),1,(1,0))
        N['quarter'+s_]=ref(ref(np.array([[G(('c',k,j)) if j else G(('b',k,0)) for j in range(6,-1,-1)]+[G(('b',k,1)),G(('b',k,2))] for k in range(iDoor,NU)]),0,(0,1)),1,(1,0))
        # first station behind the slit: interpolated patches (irregular vertex at the slit's foot) are handled by the caller
    g=[]
    for k in range(kE,NU): 
        r=[('b',k,NV-3),('b',k,NV-2),('b',k,NV-1)]+[('e',k,m) for m in range(1,5)]
        g.append([R(q) for q in r]+[L(q) for q in r[:-1][::-1]])
    N['valance']=ref(np.array(g),0,(0,1))
    return N,c
def irregular(c):
    """cage quads that no exact net covers but the panels need: the slit's foot (door / cabin) and the valance's front corner"""
    iDoor,NU,NV,NA=c['iDoor'],c['NU'],c['NV'],c['NA'];key={tuple(k):i for i,k in enumerate(map(tuple,c['keys']))};kE=min(k for k in range(NU) if ('e',k,1) in key)
    V=lambda *k:key[k];C=lambda k,j:V('c',k,j) if j else V('b',k,0)
    W=[{V('b',iDoor-1,-j),V('b',iDoor,-j),V('b',iDoor,-j-1),V('b',iDoor-1,-j-1)} for j in range(0,NA)]
    W+=[{C(iDoor,j),C(iDoor+1,j),C(iDoor+1,j+1),C(iDoor,j+1)} for j in range(6)]+[{V('b',k,0),V('b',k+1,0),V('b',k+1,1),V('b',k,1)} for k in (iDoor-1,iDoor)]
    W+=[{V('b',k,NV-2),V('b',k,NV-1),V('b',k+1,NV-1),V('b',k+1,NV-2)} for k in (kE-1,kE)]+[{V('e',kE,m) if m else V('b',kE,NV-1),V('e',kE+1,m) if m else V('b',kE+1,NV-1),V('e',kE,m+1),V('e',kE+1,m+1)} for m in range(4)]
    iA,iR,iD=c['iA'],c['iR'],c['iD'];n=iA-iR
    W+=[{V('h',iD-1,n-1),V('h',iD-1,n),V('b',iA,-NA),V('b',iA-1,-NA)},{V('b',iA-1,-NA),V('b',iA,-NA),V('b',iA,-NA+1),V('b',iA-1,-NA+1)}]      # hood's rear outer corner, by the cowl
    mir=c['mir'];W+=[{mir[v] for v in w} for w in W];return [i for i,q in enumerate(c['F']) if set(q) in W],W
if __name__=='__main__':
    N,c=skin_nets();from scipy.spatial import cKDTree;import trimesh
    m=S.skin(5)
    for k,n in N.items():
        s=surf(n);u0,u1,v0,v1=s.Bounds();P=np.array([[p.X(),p.Y(),p.Z()] for p in (s.Value(u,v) for u in np.linspace(u0,u1,60) for v in np.linspace(v0,v1,25))]);P=P*np.where(P[:,:1]<0,[[-1,1,1]],[[1,1,1]])
        d=trimesh.proximity.closest_point(m,P)[1];print(k,n.shape,'cells',(n.shape[0]-3)*(n.shape[1]-3),'max off the limit surface',d.max().round(4))
    print(len(irregular(c)[0]),'irregular quads')
