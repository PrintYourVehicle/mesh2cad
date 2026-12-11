"""Closed printable solid: exact outer skin (16 faces) + inner offset face + rim/vent walls, half + mirror.
Writes STEP (MANIFOLD_SOLID_BREP) and IGES (trimmed surfaces).  Usage: python work/export_solid.py export"""
import numpy as np, pickle, sys; sys.path.insert(0,'work')
import stepio, igesio
from build_helpers import piecewise_curve
from scipy.interpolate import BSpline
d=pickle.load(open('work/model_half.pkl','rb')); topo=pickle.load(open('work/topology.pkl','rb'))
s=pickle.load(open('work/model_solid.pkl','rb'))
C=dict(d['curves']); C.update(s['curves']); CI=dict(d['corner_idx']); CI.update(s['corner_idx'])
SURF={'S':d['S'],'F':d['F'],'Fb':d['Fb'],'G':s['G']}
RULED={k:d[k] for k in ['W','L','Wb','R','R2']}; RULED.update(s['walls'])
FACES=dict(topo['FACES'])
SYM={'symF','symR','symB','seg23','seg14','segRF','segRR','symG','segWR','segWF'}
M=np.array([-1,1,1.])
def ends(n,f): P=C[n]; return (P[0],P[-1]) if f else (P[-1],P[0])
def chain(first,names):
    """loop starting with edge `first`=(name,flag); orient the other edges by matching end points"""
    lp=[first]; cur=ends(*first)[1]; rest=list(names)
    while rest:
        best=None
        for n in rest:
            for f in (1,0):
                gap=np.linalg.norm(ends(n,f)[0]-cur)
                if best is None or gap<best[0]: best=(gap,n,f)
        gap,n,f=best; assert gap<1e-6,'loop gap %.4f at %s'%(gap,n)
        lp.append((n,f)); cur=ends(n,f)[1]; rest.remove(n)
    assert np.linalg.norm(cur-ends(*first)[0])<1e-6,'loop does not close'
    return lp
def flag_in(face,n): return [f for lp in FACES[face][1] for m,f in lp if m==n][0]
# new faces: every shared edge is used in the opposite direction to its neighbour face
FACES['RW_rim_rear']=('RWa',[chain(('CoutA',1-flag_in('R_edge_roll_rear','CoutA')),['segKG','CoutGA','segWR'])])
FACES['RW_rim_side']=('RWb',[chain(('CoutB',1-flag_in('R2_edge_roll_side','CoutB')),['segWF','CoutGB','segKG'])])
FACES['VW_vent_front']=('VWf',[chain(('Of',1-flag_in('W_vent_wall','Of')),['segO2','OfG','segO1'])])
FACES['VW_vent_rear']=('VWr',[chain(('Or',1-flag_in('L_vent_lip','Or')),['segO1','OrG','segO2'])])
FACES['G_inner']=('G',[chain(('CoutGA',1-flag_in('RW_rim_rear','CoutGA')),['CoutGB','symG']),
                       chain(('OfG',1-flag_in('VW_vent_front','OfG')),['OrG'])])
# edge-use check (each non-symmetry edge exactly once in each direction)
use={}
for fn,(sr,loops) in FACES.items():
    for lp in loops:
        for n,f in lp: use.setdefault(n,[]).append(f)
bad=[(n,u) for n,u in use.items() if n not in SYM and sorted(u)!=[0,1]]
print('edges not used once each way (should only be none):',bad)
def newell(P):
    n=np.zeros(3)
    for a,b in zip(P,np.roll(P,-1,0)): n+=np.cross(a,b)
    return n/2
def loop_pts(lp): return np.vstack([(C[n] if f else C[n][::-1])[:-1] for n,f in lp])
def ruled_ok(R,row,sign):
    net=R['net']; tu=R['tu']; u=0.5*(tu[3]+tu[-4]); top=BSpline(tu,net[:,0],3); bot=BSpline(tu,net[:,1],3)
    p0,p1=top(u),bot(u); du0,du1=top.derivative()(u),bot.derivative()(u)
    n_nat=np.cross(0.5*(du0+du1),p1-p0); rp=p0 if row==0 else p1; dd=(du0 if row==0 else du1)*sign
    return np.dot(np.cross(n_nat,dd),0.5*(p0+p1)-rp)>0
SS={'L_vent_lip':False,'S_skin':False,'F_vent_floor':False,'W_vent_wall':True,'Wb_badge_wall':True,'Fb_badge_floor':False,'R_edge_roll_rear':True,'R2_edge_roll_side':True}
SS['G_inner']=bool(newell(loop_pts(FACES['G_inner'][1][0]))[1]<0)
for fn,ref in [('RW_rim_rear','CoutA'),('RW_rim_side','CoutB'),('VW_vent_front','Of'),('VW_vent_rear','Or')]:
    SS[fn]=bool(ruled_ok(RULED[FACES[fn][0]],0,1 if flag_in(fn,ref) else -1))
print('same_sense:',{k:SS[k] for k in ['G_inner','RW_rim_rear','RW_rim_side','VW_vent_front','VW_vent_rear']})
def edge_geo(n,mir=False):
    P=C[n]
    if len(P)>4: ctrl,kn,dg=piecewise_curve(P,CI.get(n) or [],0.5)
    else: ctrl,kn,dg=np.array([P[0],P[-1]]),np.array([0,0,1,1.]),1
    return (ctrl*M if mir else ctrl),kn,dg
HFS=('S','F','Fb','G')
def surf_geo(srf,mir=False):
    if srf in HFS: f=SURF[srf]; P=stepio.hf_control_net(f); tu,tv,ku,kv=f.tx,f.tz,3,3
    else: R=RULED[srf]; P,tu,tv,ku,kv=R['net'],R['tu'],R['tv'],3,1
    return (P*M if mir else P),tu,tv,ku,kv
def write_step(path,name):
    w=stepio.W(); V={}; E={}
    def vert(p):
        k=tuple(np.round(p,6)+0.0)
        if k not in V: V[k]=w.vertex(p)
        return V[k]
    def edge(n,mir):
        key=(n,False) if n in SYM else (n,mir)
        if key not in E:
            ctrl,kn,dg=edge_geo(n,key[1]); a,b=C[n][0],C[n][-1]
            if key[1]: a,b=a*M,b*M
            E[key]=w.edge(w.bcurve(ctrl,kn,dg),vert(a),vert(b))
        return E[key]
    faces=[]
    for mir in (False,True):
        for fn,(srf,loops) in FACES.items():
            P,tu,tv,ku,kv=surf_geo(srf,mir); sid=w.bsurf(P,tu,tv,ku,kv)
            L=[]
            for lp in loops:
                it=[(edge(n,mir),bool(f)) for n,f in lp]
                if mir: it=[(e,not f) for e,f in it[::-1]]
                L.append(it)
            faces.append(w.face(sid,L,SS[fn]^mir))
    w.write(path,faces,name,solid=True); print('STEP',path,len(faces),'faces')
def write_iges(path,name):
    g=igesio.IGES()
    for mir in (False,True):
        for fn,(srf,loops) in FACES.items():
            P,tu,tv,ku,kv=surf_geo(srf,mir); sde=g.surface(P,tu,tv,ku,kv); hf=srf in HFS; bl=[]
            for lp in loops:
                mc=[];pc=[]
                for n,f in lp:
                    ctrl,kn,dg=edge_geo(n,mir)
                    if not f: ctrl=ctrl[::-1]; kn=(kn[-1]+kn[0])-kn[::-1]
                    mc.append(g.curve(ctrl,kn,dg))
                    if hf:
                        c0,_,_=edge_geo(n,False); c0=c0 if f else c0[::-1]
                        pc.append(g.curve(np.c_[c0[:,0],c0[:,2]],kn,dg,planar=True))
                bl.append(g.cos(sde,g.composite(mc),g.composite(pc) if hf else 0))
            g.trimmed(sde,bl[0],bl[1:])
    g.write(path,name); print('IGES',path)
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else 'export'; T=s['T']; tag='%gmm'%T
    write_step(out+'/hood_solid_%s_py.stp'%tag,'porsche_911_gt3_hood_solid_%s'%tag)
    write_iges(out+'/porsche_911_gt3_hood_solid_%s.igs'%tag,'porsche_911_gt3_hood_solid_%s'%tag)
