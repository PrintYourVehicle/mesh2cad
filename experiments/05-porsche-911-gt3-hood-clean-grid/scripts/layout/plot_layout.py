import json, sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
c = json.load(open(sys.argv[1])); P = np.array(c['P']); cv = json.load(open('hood_curves.json'))
fig, ax = plt.subplots(1, 2, figsize=(24, 15), gridspec_kw=dict(width_ratios=[1, 1.3]))
crs = set(tuple(sorted(e)) for e in c['crease'])
for a, (xl, zl) in zip(ax, (((-720, 30), (690, 2170)), ((-480, -60), (1700, 2160)))):
    for i, x in enumerate(cv):
        r = np.array(x['raw']); a.plot(r[:, 0], r[:, 2], '-', color='0.7', lw=3)
    for q in c['F']:
        for t in range(4):
            e = tuple(sorted((q[t], q[(t + 1) % 4]))); s = P[list(e)]
            a.plot(s[:, 0], s[:, 2], '-', color='m' if e in crs else 'b', lw=2.2 if e in crs else 1)
    a.plot(P[:, 0], P[:, 2], 'k.', ms=6)
    a.set_xlim(*xl); a.set_ylim(*zl); a.set_aspect('equal'); a.grid(alpha=.3)
ax[0].set_title('cage, top view (left half): blue = cage edges, magenta = creased, grey = extracted design lines')
ax[1].set_title('vent and scoop, close up')
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=45)
