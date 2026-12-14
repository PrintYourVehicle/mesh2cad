import sys, numpy as np, trimesh, json, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = np.load(sys.argv[1]); S = trimesh.Trimesh(d['X'], d['Tk'], process=False); m = trimesh.load(__import__('os').environ.get('TARGET','hood_skin.obj'), process=False)
c = json.load(open(sys.argv[1].replace('fit_', 'cage_').replace('.npz', '.json'))); P = np.array(c['P'])
V0 = np.array(json.load(open('quads_match.json'))['P'])
cuts = json.loads(sys.argv[3])
fig, ax = plt.subplots(1, len(cuts), figsize=(7 * len(cuts), 6))
for a, (z, xl, yl) in zip(np.atleast_1d(ax), cuts):
    for mm, col, w in [(m, 'k', 3), (S, 'r', 1.2)]:
        s = mm.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is None: continue
        for e in s.entities: Q = s.vertices[e.points]; a.plot(Q[:, 0], Q[:, 1], col, lw=w)
    sel = np.abs(P[:, 2] - z) < 12; a.plot(P[sel, 0], P[sel, 1], 'b.', ms=6)
    sel = np.abs(V0[:, 2] - z) < 12; a.plot(V0[sel, 0], V0[sel, 1], 'gx', ms=6)
    a.set_xlim(*xl); a.set_ylim(*yl); a.set_aspect('equal'); a.set_title(f'z={z}: black mesh, red SubD, blue cage pts, green mesh verts')
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=60)
