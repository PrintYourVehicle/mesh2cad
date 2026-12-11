import numpy as np, trimesh
def chain(segs, tol=1e-4):
    """order plane-intersection segments into polylines"""
    segs=[s for s in segs]
    if not segs: return []
    from collections import defaultdict
    key=lambda p: tuple(np.round(p/ tol*0).astype(int)) # placeholder
    pts=np.vstack(segs).reshape(-1,3)
    q=np.round(pts,4); uniq,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.reshape(-1,2)
    adj=defaultdict(list)
    for i,(a,b) in enumerate(inv): adj[a].append(b); adj[b].append(a)
    seen=set(); lines=[]
    starts=[k for k,v in adj.items() if len(v)==1]+list(adj.keys())
    for s in starts:
        if s in seen: continue
        L=[s]; seen.add(s); cur=s
        while True:
            nx=[n for n in adj[cur] if n not in seen]
            if not nx: break
            cur=nx[0]; seen.add(cur); L.append(cur)
        if len(L)>1: lines.append(uniq[L])
    return lines
def section(m, normal, origin):
    segs=trimesh.intersections.mesh_plane(m, normal, origin)
    return chain(list(segs))
