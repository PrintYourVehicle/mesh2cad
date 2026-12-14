# Last resort for the few spots where the source's own paper-thin fins make quads cross: delete those quads
# (and their mirror twins), then delete any quad left hanging by one corner, so the panel stays manifold.
import sys, json, numpy as np, bpy
from collections import Counter
exec(open('/home/claude/miura/fix_local.py').read().split("rep = {}")[0])
rep = {}
for n in sys.argv[1:]:
    d = dict(np.load(f'cage_{n}.npz')); P = d['P0']; Q = d['Q'].copy(); sym = n in ('front_clam', 'cabin', 'rear_clam', 'tail_panel')
    n0 = len(Q); bq0 = crossing_quads(P, Q)
    for rnd in range(4):
        bq = crossing_quads(P, Q)
        if not len(bq): break
        kill = np.zeros(len(Q), bool); kill[bq] = True
        if sym:
            mir = d['mirror']; key = {tuple(sorted(q)): i for i, q in enumerate(Q)}
            for i in bq:
                j = key.get(tuple(sorted(mir[Q[i]])))
                if j is not None: kill[j] = True
        Q = Q[~kill]
        for _ in range(5):   # pinch vertices: a vertex whose quads form more than one fan -> drop the smaller fan
            ec = Counter(tuple(sorted((q[k], q[(k + 1) % 4]))) for q in Q for k in range(4))
            bdeg = Counter(v for e, c in ec.items() if c == 1 for v in e)
            pinch = [v for v, c in bdeg.items() if c > 2]
            if not pinch: break
            drop = np.zeros(len(Q), bool)
            for v in pinch:
                fs = np.where((Q == v).any(1))[0]
                if len(fs) <= 2: drop[fs] = True
            if not drop.any(): break
            Q = Q[~drop]
    used = np.unique(Q); r = -np.ones(len(P), int); r[used] = np.arange(len(used))
    d['P0'] = P[used]; d['Q'] = r[Q]
    if 'mirror' in d:
        m = d['mirror'][used]; d['mirror'] = r[m]; assert (d['mirror'] >= 0).all(), 'mirror map broken'
    if 'smooth_bnd' in d: d['smooth_bnd'] = r[d['smooth_bnd']][r[d['smooth_bnd']] >= 0]
    bq1 = crossing_quads(d['P0'], d['Q'])
    ec = Counter(tuple(sorted((q[k], q[(k + 1) % 4]))) for q in d['Q'] for k in range(4))
    rep[n] = dict(crossing_before=len(bq0), crossing_after=len(bq1), quads_removed=int(n0 - len(d['Q'])), nonmanifold=int(sum(c > 2 for c in ec.values())))
    print(n, rep[n], flush=True); np.savez(f'cage_{n}.npz', **d)
json.dump(rep, open('qa_cutcross.json', 'w'), indent=1)
