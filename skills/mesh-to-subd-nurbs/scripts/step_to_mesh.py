#!/usr/bin/env python3
"""STEP / BREP sheet -> clean surface STL, ready for print-ready-thickening's thicken.py.

usage: step_to_mesh.py panel.step out.stl [--half-x 0] [--deflection 0.12]

Neighbouring faces are welded by the CAD model's shared edges, tiny edges are collapsed and zero-height triangles are flipped. --half-x C keeps only the
side x > C of a symmetric panel (thicken one half, mirror the solid). It stops with exit code 1 if the mesh has edges shared by 3+ triangles or
inconsistent winding. If it prints more loops than the panel has openings plus one, run open_edges.py and repair the CAD first: thickening will not."""
import argparse, os, sys, numpy as np, trimesh, networkx as nx
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadio


def info(m):
    e = np.sort(m.edges, 1); u, k = np.unique(e, axis=0, return_counts=True); g = nx.Graph(u[k == 1].tolist()); X = m.vertices
    return dict(triangles=len(m.faces), edges_shared_by_3_or_more=int((k > 2).sum()), winding_ok=bool(m.is_winding_consistent), folded_edges=int((m.face_adjacency_angles > 2.6).sum()),
                loops_mm=sorted((round(sum(float(np.linalg.norm(X[a] - X[c])) for a, c in g.subgraph(q).edges)) for q in nx.connected_components(g)), reverse=True))


def collapse(m,L=.05):
    """collapse edges shorter than L where the result stays a manifold (link condition); an edge of the open rim only onto the rim"""
    F=[list(f) for f in m.faces.tolist()];X=m.vertices.copy();vf={}
    for i,f in enumerate(F):
        for v in f: vf.setdefault(v,set()).add(i)
    dead=set()
    nb=lambda v:{w for i in vf[v] for w in F[i]}-{v}
    ef=lambda a,b:vf[a]&vf[b]
    rim=lambda v:any(len(ef(v,w))==1 for w in nb(v))
    E=m.edges_unique[m.edges_unique_length<L];n=0
    for a,b in E[np.argsort(m.edges_unique_length[m.edges_unique_length<L])].tolist():
        if a not in vf or b not in vf or not ef(a,b): continue
        s=ef(a,b);common=nb(a)&nb(b);opp={w for i in s for w in F[i]}-{a,b}
        if common!=opp or len(s)>2: continue
        ra,rb=rim(a),rim(b)
        if ra and rb and len(s)==2: continue
        if ra and not rb: a,b=b,a       # move a onto b
        ok=1
        for i in vf[a]-s:
            f=F[i];p=X[f];q=X[[b if v==a else v for v in f]];n0=np.cross(p[1]-p[0],p[2]-p[0]);n1=np.cross(q[1]-q[0],q[2]-q[0])
            if np.linalg.norm(n0)>1e-3 and n0@n1<.2*np.linalg.norm(n0)*np.linalg.norm(n1): ok=0;break
        if not ok: continue
        for i in s:
            for v in F[i]: vf[v].discard(i)
            dead.add(i)
        for i in list(vf[a]): F[i]=[b if v==a else v for v in F[i]];vf[b].add(i)
        del vf[a];n+=1
    q=trimesh.Trimesh(X,[f for i,f in enumerate(F) if i not in dead],process=False);q.remove_unreferenced_vertices();return q
def needles(m,h=2e-3):
    """a triangle with (almost) no height is removed by swapping its longest edge with the triangle on the other side"""
    F=m.faces.copy();X=np.asarray(m.vertices);n=0
    for _ in range(6):
        t=X[F];e=np.stack([np.linalg.norm(t[:,1]-t[:,2],axis=1),np.linalg.norm(t[:,2]-t[:,0],axis=1),np.linalg.norm(t[:,0]-t[:,1],axis=1)],1);A=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);bad=np.where(A/e.max(1)<h)[0]
        ed={}
        for i,f in enumerate(F):
            for k in range(3): ed.setdefault(tuple(sorted((int(f[k]),int(f[k-1])))),[]).append(i)
        done=set();c=0
        for i in bad:
            if i in done: continue
            k=int(e[i].argmax());a,b,o=int(F[i][k-2]),int(F[i][k-1]),int(F[i][k]);q=[j for j in ed[tuple(sorted((a,b)))] if j!=i]
            if len(q)!=1 or i in done or q[0] in done: continue
            j=q[0];p=[int(v) for v in F[j] if v not in(a,b)][0]
            if p==o or tuple(sorted((o,p))) in ed: continue
            F[i]=[o,a,p];F[j]=[o,p,b];done|={i,j};c+=1
        n+=c
        if not c: break
    return trimesh.Trimesh(X,F,process=False)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('cad'); ap.add_argument('out'); ap.add_argument('--half-x', type=float); ap.add_argument('--deflection', type=float, default=.12); a = ap.parse_args()
    X, T, _ = cadio.mesh(cadio.read(a.cad), a.deflection); m = trimesh.Trimesh(X, T, process=False); m.remove_unreferenced_vertices(); m = collapse(m, .02)
    if a.half_x is not None:
        X = m.vertices.copy(); X[np.abs(X[:, 0] - a.half_x) < .02, 0] = a.half_x; m = trimesh.intersections.slice_mesh_plane(trimesh.Trimesh(X, m.faces, process=False), [1, 0, 0], [a.half_x, 0, 0], cap=False); m.merge_vertices(digits_vertex=3)
        m.update_faces(m.nondegenerate_faces(height=1e-7) & m.unique_faces()); m.remove_unreferenced_vertices()
    for L in (.05, .1, .15): m = collapse(m, L)
    m = needles(m); m = trimesh.util.concatenate([x for x in m.split(only_watertight=False) if x.area > 1]); r = info(m); m.export(a.out); print(a.out, r)
    sys.exit(r['edges_shared_by_3_or_more'] > 0 or not r['winding_ok'])
