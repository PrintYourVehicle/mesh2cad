import panel as pn,sys
from dk import *
def run(sol,Cx,pas,fb):
    pn.FB=fb;pn.LV[327.5]=(pn.LV[327.5][0],(Cx,-614.6),pn.LV[327.5][2]);c,_=pn.build(pas);s=thicken(c,sol);X,T,*_=limit(s,4)
    import bpy;from mathutils.bvhtree import BVHTree
    t=BVHTree.FromPolygons(X.tolist(),T.tolist());P=[(a,b) for a,b in t.overlap(t) if a<b and not set(T[a])&set(T[b])];q=np.array([X[T[a]].mean(0) for a,b in P]).reshape(-1,3)
    print(sol,Cx,pas,len(P),[ (k,n) for k,n in __import__('collections').Counter(map(tuple,(q/20).round().astype(int)*20)).most_common(5)],flush=True)
for a in((3,730,0,1.6),(3,730,1,1.6),(2,730,0,1.6),(2,730,1,1.6),(2,730,0,2.2),(2,730,1,2.2)):run(*a)
