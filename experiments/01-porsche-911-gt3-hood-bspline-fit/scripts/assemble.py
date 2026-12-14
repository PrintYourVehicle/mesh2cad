import numpy as np, pickle, sys; sys.path.insert(0,'work')
from scipy.interpolate import make_interp_spline
import stepio
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']
def arclen(P): return np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
from build_helpers import piecewise_curve
def bs_curve(P,maxpts=120,cidx=None):
    if len(P)>4: return piecewise_curve(P,cidx or [],0.5)
    """interpolating cubic B-spline through polyline samples (subsampled), returns (ctrl,knots,deg)"""
    P=np.asarray(P,float)
    if len(P)<=4 or arclen(P)[-1]<1e-9:  # straight segment -> degree 1
        return np.array([P[0],P[-1]]),np.array([0,0,1,1.]),1
    idx=np.unique(np.r_[np.linspace(0,len(P)-1,min(maxpts,len(P))).round().astype(int)])
    Q=P[idx]; s=arclen(Q); s/=s[-1]
    sp=make_interp_spline(s,Q,k=3); return sp.c,sp.t,3
EDGES={  # name: (samples, maxpts)
 'T':120,'CL':40,'Bi':60,'Bo':60,'Of':200,'Or':100,'Ot':100,'Lci':2,'Lco':2,'Tb':60,'Bb':60,'seg23':2,'seg14':2,'symB':30,
 'CinA':400,'CinB':400,'CoutA':400,'CoutB':400,'segK':2,'symF':40,'symR':120,'segRF':2,'segRR':2}
FACES={
 'S_skin':('S',[[('CinA',1),('CinB',1),('symF',1),('Tb',1),('symR',1)],[('T',1),('CL',1)]]),
 'F_vent_floor':('F',[[('Bo',1),('Ot',0),('Bi',0),('CL',0)]]),
 'W_vent_wall':('W',[[('Bi',1),('Lci',1),('Of',1),('Lco',0),('Bo',0),('T',0)]]),
 'L_vent_lip':('L',[[('Ot',1),('Lco',1),('Or',0),('Lci',0)]]),
 'Wb_badge_wall':('Wb',[[('Tb',0),('seg14',1),('Bb',0),('seg23',1)]]),
 'Fb_badge_floor':('Fb',[[('Bb',1),('symB',1)]]),
 'R_edge_roll_rear':('R',[[('CoutA',1),('segK',0),('CinA',0),('segRR',1)]]),
 'R2_edge_roll_side':('R2',[[('CoutB',1),('segRF',1),('CinB',0),('segK',1)]]),
}
def endpts(n): P=C[n]; return P[0],P[-1]
def loop_pts(loop):
    out=[]
    for n,f in loop:
        P=C[n] if f else C[n][::-1]; out.append(P[:-1])
    return np.vstack(out)
def newell(P):
    n=np.zeros(3)
    for a,b in zip(P,np.roll(P,-1,0)): n+=np.cross(a,b)
    return n/2
# topology checks
for fname,(srf,loops) in FACES.items():
    for lp in loops:
        for (n1,f1),(n2,f2) in zip(lp,lp[1:]+lp[:1]):
            e1=endpts(n1)[1 if f1 else 0]; s2=endpts(n2)[0 if f2 else 1]
            gap=np.linalg.norm(e1-s2)
            if gap>1e-6: print('GAP %s: %s->%s %.4f'%(fname,n1,n2,gap))
nS=newell(loop_pts(FACES['S_skin'][1][0])); nH=newell(loop_pts(FACES['S_skin'][1][1]))
print('S outer newell',nS.round(0),' hole',nH.round(0))
FLIP = nS[1]<0
if FLIP:
    for k,(srf,loops) in FACES.items(): FACES[k]=(srf,[[(n,1-f) for n,f in lp[::-1]] for lp in loops])
    print('global loop flip applied')
def hf_surface(f): return stepio.hf_control_net(f),f.tx,f.tz,3,3
def ruled_natural_ok(R,first_edge_row,trav_sign):
    from scipy.interpolate import BSpline
    net=R['net']; tu=R['tu']; u=0.5*(tu[3]+tu[-4])
    top=BSpline(tu,net[:,0],3); bot=BSpline(tu,net[:,1],3)
    p0,p1=top(u),bot(u); du0,du1=top.derivative()(u),bot.derivative()(u)
    Pu=0.5*(du0+du1); Pv=p1-p0; n_nat=np.cross(Pu,Pv)
    row_p=p0 if first_edge_row==0 else p1; d=(du0 if first_edge_row==0 else du1)*trav_sign
    inward=0.5*(p0+p1)-row_p
    return np.dot(np.cross(n_nat,d),inward)>0
def write(path,name):
    w=stepio.W(); V={}
    def vert(p):
        k=tuple(np.round(p,6))
        if k not in V: V[k]=w.vertex(p)
        return V[k]
    E={}
    for n,mx in EDGES.items():
        ctrl,kn,dg=bs_curve(C[n],mx,d['corner_idx'].get(n))
        cid=w.bcurve(ctrl,kn,dg); a,b=endpts(n); E[n]=(w.edge(cid,vert(a),vert(b)),)
    faces=[]
    for fname,(srf,loops) in FACES.items():
        if srf in ('S','F','Fb'):
            P,tu,tv,ku,kv=hf_surface(d[srf])
            ny=newell(loop_pts(loops[0]))[1]; same=bool(ny<0)   # HF natural normal is -Y; outer loop CCW seen from +Y => outward +Y
        else:
            R=d[srf]; P,tu,tv,ku,kv=R['net'],R['tu'],R['tv'],3,1
            ref,row={'W':('T',0),'Wb':('Tb',0),'R':('CoutA',1),'R2':('CoutB',1),'L':('Or',1)}[srf]
            fl=[f for lp in loops for n,f in lp if n==ref][0]
            same=bool(ruled_natural_ok(R,row,1 if fl else -1))
        sid=w.bsurf(P,tu,tv,ku,kv)
        L=[[(E[n][0],bool(f)) for n,f in lp] for lp in loops]
        faces.append(w.face(sid,L,same)); print('face %-15s same_sense=%s loops=%d'%(fname,same,len(loops)))
    w.write(path,faces,name)
import os; D=os.environ.get('SC_SANDBOX','export/')  # SolidCraft MCP sandbox folder: files must be there to be imported
write(D+'hood_half_nurbs.stp','hood_half_nurbs')
pickle.dump(dict(EDGES=EDGES,FACES=FACES,FLIP=FLIP),open('work/topology.pkl','wb'))
