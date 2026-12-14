"""Write the FULL hood (half + mirror) as trimmed NURBS: STEP (sewn open shell) and IGES (144 trimmed surfaces)."""
import numpy as np, pickle, sys; sys.path.insert(0,'work')
import stepio, igesio
from build_helpers import piecewise_curve
d=pickle.load(open('work/model_half.pkl','rb')); C=d['curves']; topo=pickle.load(open('work/topology.pkl','rb'))
FACES=topo['FACES']; EDGES=topo['EDGES']
SYM={'symF','symR','symB','seg23','seg14','segRF','segRR'}
M=np.array([-1,1,1.])
def edge_geo(n,mir=False):
    P=C[n]
    if len(P)>4: ctrl,kn,dg=piecewise_curve(P,d['corner_idx'].get(n) or [],0.5)
    else: ctrl,kn,dg=np.array([P[0],P[-1]]),np.array([0,0,1,1.]),1
    return (ctrl*M if mir else ctrl),kn,dg
def surf_geo(srf,mir=False):
    if srf in ('S','F','Fb'):
        f=d[srf]; P=stepio.hf_control_net(f); tu,tv,ku,kv=f.tx,f.tz,3,3
    else:
        R=d[srf]; P,tu,tv,ku,kv=R['net'],R['tu'],R['tv'],3,1
    return (P*M if mir else P),tu,tv,ku,kv
def same_sense(fname):  # recompute as in assemble (stored by re-deriving from loops)
    return SS[fname]
SS={'L_vent_lip':False,'S_skin':False,'F_vent_floor':False,'W_vent_wall':True,'Wb_badge_wall':True,'Fb_badge_floor':False,'R_edge_roll_rear':True,'R2_edge_roll_side':True}
# ---------------- STEP ----------------
def write_step(path):
    w=stepio.W(); V={}; E={}
    def vert(p):
        k=tuple(np.round(p,6)+0.0)
        if k not in V: V[k]=w.vertex(p)
        return V[k]
    def edge(n,mir):
        key=(n,False) if n in SYM else (n,mir)
        if key not in E:
            ctrl,kn,dg=edge_geo(n,key[1]); cid=w.bcurve(ctrl,kn,dg)
            a,b=C[n][0],C[n][-1]
            if key[1]: a,b=a*M,b*M
            E[key]=w.edge(cid,vert(a),vert(b))
        return E[key]
    faces=[]
    for mir in (False,True):
        for fname,(srf,loops) in FACES.items():
            P,tu,tv,ku,kv=surf_geo(srf,mir); sid=w.bsurf(P,tu,tv,ku,kv)
            L=[]
            for lp in loops:
                items=[(edge(n,mir),bool(f)) for n,f in lp]
                if mir: items=[(e,not f) for e,f in items[::-1]]
                L.append(items)
            faces.append(w.face(sid,L,SS[fname]^mir))
    w.write(path,faces,'porsche_911_gt3_hood_nurbs')
# ---------------- IGES ----------------
def write_iges(path):
    g=igesio.IGES()
    for mir in (False,True):
        for fname,(srf,loops) in FACES.items():
            P,tu,tv,ku,kv=surf_geo(srf,mir); sde=g.surface(P,tu,tv,ku,kv)
            hf=srf in ('S','F','Fb')
            bl=[]
            for lp in loops:
                mc=[];pc=[]
                for n,f in lp:
                    ctrl,kn,dg=edge_geo(n,mir)
                    if not f: ctrl=ctrl[::-1]; kn=(kn[-1]+kn[0])-kn[::-1]
                    mc.append(g.curve(ctrl,kn,dg))
                    if hf:
                        c0,_,_=edge_geo(n,False); c0=c0 if f else c0[::-1]
                        pc.append(g.curve(np.c_[c0[:,0],c0[:,2]],kn,dg,planar=True))
                cm=g.composite(mc); cp=g.composite(pc) if hf else 0
                bl.append(g.cos(sde,cm,cp))
            g.trimmed(sde,bl[0],bl[1:])
    g.write(path,'porsche_911_gt3_hood_nurbs')
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else 'export'
    write_step(out+'/hood_full_nurbs_py.stp'); write_iges(out+'/porsche_911_gt3_hood_nurbs.igs'); print('written')
