from loc import *
import glob,bpy
from mathutils.bvhtree import BVHTree
col=dict(stack_panel=(.45,.4,.36),stack_lower_roll=(.5,.44,.38),gauge_bezels=(.75,.75,.78),gauge_dials=(.15,.15,.17),gauge_half_covers=(.35,.35,.38),gauge_needles=(.95,.9,.85),stack_switches=(.85,.85,.88),stack_switch_lamps=(.3,.75,.4),stack_clock_knob=(.85,.85,.88),stack_screws=(.7,.7,.72));M={}
for k in col:
    D=f'/root/work/parts/stack/{k}/';s=glob.glob(D+'*_solid.json');d=json.load(open(s[0] if s else D+k+'.json'));X,T,*_=limit(d,3);M[k]=(X,T,col[k])
ks=list(M);tr={k:BVHTree.FromPolygons(M[k][0].tolist(),M[k][1].tolist()) for k in ks}
for i,a in enumerate(ks):
    for b in ks[i+1:]:
        o=tr[a].overlap(tr[b])
        if o:p=M[a][0][M[a][1][[x for x,_ in o]]].mean(1);q=L(p);print(a,'x',b,len(o),'local min',q.min(0),'max',q.max(0))
al=list(M.values());c=(0,-320,460)
ras.tile([[ras.render(al,v,(900,900),crop=(c,340),angle=30) for v in ((0,1,.02),tuple(N+.7*EX+.6*UP),(1,.1,.1))]]).save('asm.png')
ras.tile([[ras.render(al,v,(900,700),crop=(W(p)[0],w),angle=30) for v,p,w in ((tuple(A0),(-73,290,-15),75) if 0 else ((0,1,-.06),(-73,290,-15),75),((.4,1,.2),(-2,370,-15),80),(tuple(N+.5*EX-.5*UP),(-90,205,0),70))]]).save('asm2.png')
