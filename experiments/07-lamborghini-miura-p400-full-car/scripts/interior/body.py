import sys;sys.path.insert(0,'/root/work/tk')
from asm import *
import bpy
from mathutils.bvhtree import BVHTree
B='../../../../06-lamborghini-miura-p400-full-body/output'      # change to your clone
body={}
for n in('front_clam','cabin','rear_clam','tail_panel','door_left','door_right','sill_left','sill_right'):
    f=[q for q in glob.glob(f'{B}/{n}/*3mm*cage*.json')][0];X,T,*_=limit(json.load(open(f)),2);body[n]=(X,T)
pickle.dump(body,open('cache/body.pkl','wb'))
tr={n:BVHTree.FromPolygons(X.tolist(),T.tolist()) for n,(X,T) in body.items()}
for p in parts():
    # use the 3 mm (solid) cage where there is one
    D=f'{ROOT}/parts/{p["group"]}/{p["key"]}';s=[f for f in glob.glob(f'{D}/*solid.json')];X,T,*_=limit(json.load(open(s[0])),2) if s else(p['X'],p['T'],0)
    t=BVHTree.FromPolygons(X.tolist(),T.tolist());r=[]
    for n,b in tr.items():
        o=t.overlap(b)
        if o:
            c=X[T[[a for a,_ in o]]].reshape(-1,3);r.append((n,len(o),c.min(0).round().astype(int).tolist(),c.max(0).round().astype(int).tolist()))
    if r:print(p['group'],p['key'],r)
