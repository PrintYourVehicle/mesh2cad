# Make the mirrored panels exactly symmetric again after snapping (average each vertex with its mirror twin).
import numpy as np
from scipy.spatial import cKDTree
for n in ['front_clam', 'cabin', 'rear_clam', 'tail_panel']:
    d = dict(np.load(f'cage_{n}.npz')); P = d['P0']
    M = P.copy(); M[:, 0] *= -1; dist, j = cKDTree(P).query(M)
    assert dist.max() < 5, (n, dist.max())
    Pm = P[j].copy(); Pm[:, 0] *= -1; P2 = 0.5 * (P + Pm); P2[np.abs(P[:, 0]) < 1e-9, 0] = 0.0
    d['P0'] = P2; np.savez(f'cage_{n}.npz', **d)
    M = P2.copy(); M[:, 0] *= -1; print(n, 'mirror error now %.2e mm (was %.2f)' % (cKDTree(P2).query(M)[0].max(), dist.max()))
