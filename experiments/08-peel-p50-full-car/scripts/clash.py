"""Overlap volume of every pair of parts (triangle solids, exact booleans)."""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import glob,json,manifold3d as M,itertools
def man(m):return M.Manifold(M.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32)))
def loadall():
    R={}
    for f in sorted(glob.glob(W+'/parts/*.stl')):
        n=os.path.basename(f)[:-4];m=trimesh.load(f);m.merge_vertices(digits_vertex=5)
        q=[man(c) for c in m.split(only_watertight=False)] if json.load(open(f[:-4]+'.json'))['bodies']>1 else [man(m)]
        q=[k for k in q if not k.is_empty()];R[n]=M.Manifold.batch_boolean(q,M.OpType.Add) if len(q)>1 else (q[0] if q else None)
        if R[n] is None:print('not a solid:',n)
    return R
if __name__=='__main__':
    R=loadall();B={n:np.array(r.bounding_box()) for n,r in R.items() if r is not None};out=[]
    for a,b in itertools.combinations(B,2):
        p,q=B[a],B[b]
        if (p[:3]<q[3:]).all() and (q[:3]<p[3:]).all():
            i=R[a]^R[b];v=i.volume()
            if v>30:
                th=2*v/i.surface_area()
                if th<.16:continue
                bb=np.array(i.bounding_box());out.append((v,a,b,round(th,2),np.round(bb[:3]).astype(int).tolist(),np.round(bb[3:]).astype(int).tolist()))
    for o in sorted(out,reverse=True):print('%9.0f mm3  %s  x  %s  t%.2f %s..%s'%o)
    json.dump([o[:3] for o in out],open(W+'/clash.json','w'))
