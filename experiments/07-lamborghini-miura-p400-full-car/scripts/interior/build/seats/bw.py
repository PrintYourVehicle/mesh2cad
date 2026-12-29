from belt import *
for q in(belt,short,steel):print(q.name,quality(q),selfx(*limit(q)[:2]))
A=trimesh.util.concatenate([Bt,St])
import bpy;from mathutils.bvhtree import BVHTree
N=dict(belt=belt,short=short,tongue=tongue,buck=buck);TR={k:limit(q)[:2] for k,q in N.items()};BV={k:BVHTree.FromPolygons(x.tolist(),f.tolist()) for k,(x,f) in TR.items()}
for k in N:
    print(k,'self',selfx(*TR[k]))
    for m in N:
        if k<m:
            o=BV[k].overlap(BV[m])
            if o:p=TR[k][0][TR[k][1][[x for x,_ in o]]].mean(1);print('  hits',k,m,len(o),p.min(0).round(1),p.max(0).round(1))
w=Cage('w');w.add(belt);w.add(short);print(deviation(w,Bt),deviation(steel,St)['mesh_to_surface'])
zoom([belt,short,steel],A,'zb.png',[((.8,-.6,.5),(480,400,360),640),((-.4,-.8,.3),(400,185,138),130),((.2,-1,.2),(400,180,135),100),((.8,-.6,.7),(400,180,135),110),((-.6,-.6,.6),(190,165,160),160),((.7,-.7,.2),(210,150,155),130),((.2,-1,.1),(200,150,160),130)],size=(700,560))
