# feature chains of a (non-disk) mesh, like layout.Panel but without the flat map. chains.py mesh.obj sharp_deg minlen
import sys, collections, numpy as np, trimesh
def chains(m, sharp):
    V = m.vertices; ang = np.degrees(m.face_adjacency_angles); ed = m.face_adjacency_edges
    eang = {tuple(sorted(e)): a for e, a in zip(ed, ang)}; ecv = {tuple(sorted(e)): c for e, c in zip(ed, m.face_adjacency_convex)}
    sel = ed[ang > sharp]; adj = collections.defaultdict(list)
    for a, b in sel: adj[a].append(b); adj[b].append(a)
    seen = set(); out = []
    def walk(s, n0):
        ch = [s, n0]; seen.add(tuple(sorted((s, n0))))
        while len(adj[ch[-1]]) == 2:
            nx = [q for q in adj[ch[-1]] if tuple(sorted((ch[-1], q))) not in seen]
            if not nx: break
            seen.add(tuple(sorted((ch[-1], nx[0])))); ch.append(nx[0])
        return ch
    for s in [v for v in adj if len(adj[v]) != 2] + list(adj):
        for n0 in adj[s]:
            if tuple(sorted((s, n0))) not in seen: out.append(np.array(walk(s, n0)))
    info = []
    for i, ch in enumerate(out):
        es = [tuple(sorted((x, y))) for x, y in zip(ch[:-1], ch[1:])]
        a = np.array([eang[e] for e in es]); L = np.linalg.norm(np.diff(V[ch], axis=0), axis=1).sum()
        info.append(dict(i=i, n=len(ch), length=round(float(L)), mean_deg=round(float(a.mean()), 1), convex=round(float(np.mean([ecv[e] for e in es])), 2),
                         start=V[ch[0]].round(0).tolist(), end=V[ch[-1]].round(0).tolist()))
    return out, info
if __name__ == '__main__':
    m = trimesh.load(sys.argv[1], process=False, force='mesh'); m.merge_vertices()
    ch, info = chains(m, float(sys.argv[2]))
    for d in info:
        if d['length'] >= float(sys.argv[3]): print(d)
