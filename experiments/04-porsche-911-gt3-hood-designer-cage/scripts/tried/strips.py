# Quad strips (polychords): walk from a quad through opposite edges until a boundary or back to the start.
import numpy as np, collections
def key(a, b): return (a, b) if a < b else (b, a)
def edge_faces(F):
    m = collections.defaultdict(list)
    for i, f in enumerate(F):
        for k in range(4): m[key(f[k], f[(k + 1) % 4])].append(i)
    return m
def strips(F):
    """returns list of strips; each strip = list of (face, entry_side_index) and closed flag; rungs = edges crossed"""
    em = edge_faces(F); seen = set(); out = []
    for f0 in range(len(F)):
        for d in (0, 1):
            if (f0, d) in seen: continue
            # walk both ways from f0 crossing edges d and d+2
            def walk(f, side):
                path = []
                while True:
                    q = F[f]; e = key(q[side], q[(side + 1) % 4])
                    nb = [g for g in em[e] if g != f]
                    path.append(e)
                    if not nb: return path, False, None
                    g = nb[0]; r = F[g]
                    k = [i for i in range(4) if key(r[i], r[(i + 1) % 4]) == e][0]
                    opp = (k + 2) % 4
                    if (g, k % 2) in seen: return path, True, g
                    seen.add((g, k % 2)); f = g; side = opp
                    yield_ = None
            seen.add((f0, d))
            faces = [f0]
            # forward
            fw, fe, f = [], None, f0; side = d + 2
            fwd_faces = []
            closed = False
            while True:
                q = F[f]; e = key(q[side % 4], q[(side + 1) % 4]); fw.append(e)
                nb = [g for g in em[e] if g != f]
                if not nb: break
                g = nb[0]; r = F[g]; k = [i for i in range(4) if key(r[i], r[(i + 1) % 4]) == e][0]
                if g == f0: closed = True; break
                if (g, k % 2) in seen: break           # strip crosses itself
                seen.add((g, k % 2)); fwd_faces.append(g); f = g; side = k + 2
            bw = []; bwd_faces = []
            if not closed:
                f = f0; side = d
                while True:
                    q = F[f]; e = key(q[side % 4], q[(side + 1) % 4]); bw.append(e)
                    nb = [g for g in em[e] if g != f]
                    if not nb: break
                    g = nb[0]; r = F[g]; k = [i for i in range(4) if key(r[i], r[(i + 1) % 4]) == e][0]
                    if (g, k % 2) in seen: break
                    seen.add((g, k % 2)); bwd_faces.append(g); f = g; side = k + 2
            fs = bwd_faces[::-1] + [f0] + fwd_faces
            rungs = bw[::-1] + fw
            out.append(dict(faces=fs, rungs=rungs, closed=closed))
    return out
