import numpy as np, trimesh, json, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d = np.load(sys.argv[1]); S = trimesh.Trimesh(d['X'], d['Tk'], process=False); t = trimesh.load('target_quads_nobadge.obj', process=False)
c = json.load(open(sys.argv[1].replace('.npz', '.json'))); P = np.array(c['P'])
cuts = json.loads(sys.argv[3])
fig, ax = plt.subplots(1, len(cuts), figsize=(8 * len(cuts), 6))
for a, (z, xl, yl) in zip(np.atleast_1d(ax), cuts):
    for m, col, w in [(t, 'k', 3), (S, 'r', 1.2)]:
        s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is None: continue
        for e in s.entities: Q = s.vertices[e.points]; a.plot(Q[:, 0], Q[:, 1], col, lw=w)
    a.set_xlim(*xl); a.set_ylim(*yl); a.set_aspect('equal'); a.set_title(f'z={z}'); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=60)
