# Add density only where the fit needs it: split the quad strip through the worst face (a whole new edge loop,
# boundary to boundary, mirrored), refit, keep the better of the two strip directions, repeat.
import json, sys, os, numpy as np, collections
sys.path.insert(0, '.')
from strips import strips, key
import fit_cage
C = 0.206359
def split_strip(c, s):
    P = [list(p) for p in c['P']]; F = [list(q) for q in c['F']]
    cr = set(tuple(sorted(e)) for e in c['crease'])
    mid = {}
    def m(a, b):
        e = key(a, b)
        if e not in mid:
            mid[e] = len(P); P.append(list((np.array(P[a]) + np.array(P[b])) / 2))
            if e in cr: cr.discard(e); cr.add(key(a, mid[e])); cr.add(key(mid[e], b))
        return mid[e]
    rset = set(s['rungs'])
    newF = []
    sf = set(s['faces'])
    for i, q in enumerate(F):
        if i not in sf: newF.append(q); continue
        ks = [k for k in range(4) if key(q[k], q[(k + 1) % 4]) in rset]
        if len(ks) != 2 or (ks[1] - ks[0]) % 2: return None
        k = ks[0]; a, b, cc_, d = q[k], q[(k + 1) % 4], q[(k + 2) % 4], q[(k + 3) % 4]
        m1, m2 = m(a, b), m(cc_, d)
        newF += [[a, m1, m2, d], [m1, b, cc_, m2]]
    out = dict(c); out['P'] = P; out['F'] = newF; out['crease'] = [list(e) for e in sorted(cr)]
    out['_mid'] = dict(c.get('_mid', {})); out['_mid'].update({f'{e[0]},{e[1]}': v for e, v in mid.items()})
    return out
def finish_mir(c2, mv_old):
    # mirror map for new midpoints: mid(a,b) <-> mid(mir a, mir b)
    n = len(c2['P']); mir = list(mv_old) + [-1] * (n - len(mv_old))
    mids = {tuple(map(int, k.split(','))): v for k, v in c2.pop('_mid', {}).items()}
    for (a, b), v in mids.items():
        e = key(mir[a], mir[b]); mir[v] = mids.get(e, -1)
    if min(mir) < 0: return None
    c2['mir'] = mir; return c2
def mirror_split(c, s):
    mv = np.array(c['mir'])
    fs = set(frozenset(c['F'][f]) for f in s['faces']); mfs = set(frozenset(mv[c['F'][f]]) for f in s['faces'])
    c2 = split_strip(dict(c, _mid={}), s)
    if c2 is None: return None
    if fs != mfs:
        S2 = strips(c2['F']); ms_ = [t for t in S2 if set(frozenset(c2['F'][f]) for f in t['faces']) == mfs]
        if not ms_: return None
        c2 = split_strip(c2, ms_[0])
        if c2 is None: return None
    return finish_mir(c2, mv)
c = json.load(open(sys.argv[1])); OUT = sys.argv[2]; MAXQ = int(sys.argv[3]); GOAL = float(sys.argv[4])
c, X, Tri, ferr, st = fit_cage.fit(c, 12, verbose=False)
print('start', len(c['F']), 'quads', {k: round(v, 2) for k, v in st.items()}, flush=True)
hist = [(len(c['F']), st)]
while len(c['F']) < MAXQ and st['s2m_max'] > GOAL:
    S = strips(c['F'])
    worst = int(np.argmax(ferr))
    cands = [s for s in S if worst in s['faces'] and len(set(s['faces'])) == len(s['faces'])]
    best = None
    for s in cands:
        c2 = mirror_split(c, s)
        if c2 is None: continue
        r = fit_cage.fit(c2, 6, verbose=False)
        score = r[4]['s2m_max'] + r[4]['m2s_max'] + 2 * r[4]['s2m_p99']
        if best is None or score < best[0]: best = (score, r, len(s['faces']))
    if best is None:
        ferr[worst] = 0; continue
    c, X, Tri, ferr, st = best[1]
    hist.append((len(c['F']), st))
    print(f'split strip of {best[2]} quads -> {len(c["F"])} quads', {k: round(v, 2) for k, v in st.items()}, flush=True)
    json.dump(c, open(OUT, 'w')); np.savez(OUT.replace('.json', '.npz'), X=X, Tk=Tri, ferr=ferr)
c, X, Tri, ferr, st = fit_cage.fit(c, 12, verbose=False)
json.dump(c, open(OUT, 'w')); np.savez(OUT.replace('.json', '.npz'), X=X, Tk=Tri, ferr=ferr)
print('final', len(c['F']), 'quads', {k: round(v, 2) for k, v in st.items()})
json.dump(hist, open(OUT.replace('.json', '_hist.json'), 'w'))
