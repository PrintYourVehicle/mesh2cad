from ffit import ffit
from shell import *
pickle.dump((tgt,rows),open('t.pkl','wb'))
import sys
pin={int(v):3. for v in bid[:8].ravel()};pin.update({int(v):.4 for v in bid[8:].ravel()});pin.update({v:20. for v in K4})
for v in eid[eid>=0]:pin[int(v)]=.3
P1=np.array(c.P)
f=ffit(c,tgt,skipfaces=botskip,sym=CX,iters=14,lam=float(sys.argv[1]),lam3=float(sys.argv[2]),hold=float(sys.argv[3]),lines=dict(seam=lp),pinw=pin)
pickle.dump((f,dict(gid=gid,bid=bid,wid=wid_,lid=lid,eid=eid,out=out,K4=K4,N=N,top=top,side=side,bot=bot,peri=peri)),open('skin.pkl','wb'))
print(quality(f)["min_corner_deg"]);dv=deviation(f,tgt);print(dv["mesh_to_surface"])
