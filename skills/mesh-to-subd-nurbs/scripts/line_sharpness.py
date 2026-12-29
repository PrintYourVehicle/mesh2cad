#!/usr/bin/env python3
"""How sharply does each character line fold, in the source mesh and in your surface? This is what shows a line that was smoothed away.

usage: line_sharpness.py lines.json source=mesh.obj new=panel.step [old=other.step ...] [--out r.json] [--png chart.png]

lines.json: {"name": [[x,y,z], ...], ...} polylines in mm, for example from feature_curves.py.
A surface may be several files joined with commas: new=front.step,door.step
For every 10 mm of a line it measures the angle between the surface normals 15-35 mm to one side and 15-35 mm to the other
(the largest value while the line may shift by up to 15 mm). The report gives the medians per stretch and flags stretches below 70 % of the first surface."""
import argparse, json, os, sys, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.ndimage import uniform_filter1d


def resample(P, step=10.):
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; k = np.r_[True, np.diff(s) > 1e-9]; P, s = P[k], s[k]
    q = np.linspace(0, s[-1], max(4, int(s[-1] / step) + 1)); return np.stack([np.interp(q, s, P[:, i]) for i in range(3)], -1), q


def fold(m, C, ref, reach=60.):
    t = np.gradient(C, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    n = uniform_filter1d(ref.face_normals[trimesh.proximity.closest_point(ref, C)[2]], min(15, len(C)), axis=0); n -= (n * t).sum(1)[:, None] * t; n /= np.linalg.norm(n, axis=1)[:, None]
    b = np.cross(t, n); of = np.arange(-50, 51, 2.5); O = (C[:, None] + of[None, :, None] * b[:, None] + reach * n[:, None]).reshape(-1, 3); D = np.repeat(-n, len(of), 0)
    loc, ri, ti = m.ray.intersects_location(O, D, multiple_hits=False); N = np.full((len(O), 3), np.nan); ok = np.linalg.norm(loc - O[ri], axis=1) < reach + 50
    N[ri[ok]] = m.face_normals[ti[ok]]; N = N.reshape(len(C), len(of), 3); best = np.full(len(C), np.nan)
    with np.errstate(invalid='ignore'):
        for c in np.arange(-15, 16, 2.5):
            na, nb = N[:, (of - c >= -35) & (of - c <= -15)].mean(1), N[:, (of - c >= 15) & (of - c <= 35)].mean(1)
            na /= np.linalg.norm(na, axis=1)[:, None]; nb /= np.linalg.norm(nb, axis=1)[:, None]
            best = np.fmax(best, np.degrees(np.arccos(np.clip((na * nb).sum(1), -1, 1))))
    return best


if __name__ == '__main__':
    import cadio
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('lines'); ap.add_argument('surfaces', nargs='+'); ap.add_argument('--out'); ap.add_argument('--png'); ap.add_argument('--stretch', type=float, default=150.); a = ap.parse_args()
    S = {}
    for s in a.surfaces: n, f = s.split('=', 1); S[n] = trimesh.util.concatenate([cadio.load(x) for x in f.split(',')])
    names = list(S); L = json.load(open(a.lines)); out = {}; w = max(1, int(a.stretch / 10))
    for ln, P in L.items():
        C, q = resample(P); r = {n: fold(S[n], C, S[names[-1]]) for n in names}; out[ln] = dict(mm=q.tolist(), points=C.round(2).tolist(), **{n: [None if x != x else round(float(x), 2) for x in v] for n, v in r.items()})
        print(f'\n{ln}: {q[-1]:.0f} mm\n   from mm   at (x, y, z)            ' + ''.join(f'{n:>12}' for n in names))
        for i in range(0, len(C), w):
            v = [np.nanmedian(r[n][i:i + w]) if np.isfinite(r[n][i:i + w]).any() else np.nan for n in names]
            print(f'   {q[i]:7.0f}   {str(C[i].round().astype(int).tolist()):24}' + ''.join(f'{x:11.1f}°' for x in v) + ('   <- too soft: ' + ', '.join(f'{n} {x / v[0] * 100:.0f} %' for n, x in zip(names[1:], v[1:]) if x < .7 * v[0]) if v[0] > 5 and any(x < .7 * v[0] for x in v[1:]) else ''))
    if a.out: json.dump(out, open(a.out, 'w'))
    if a.png:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        f, ax = plt.subplots(len(out), 1, figsize=(12, 3.2 * len(out)), squeeze=False)
        for x, (ln, r) in zip(ax[:, 0], out.items()):
            for n in names: x.plot(r['mm'], [np.nan if v is None else v for v in r[n]], label=n, lw=1.6)
            x.set_title(ln, loc='left'); x.set_ylabel('fold angle (°)'); x.set_ylim(0); x.grid(alpha=.3); x.legend(frameon=False)
        ax[-1, 0].set_xlabel('mm along the line'); f.tight_layout(); f.savefig(a.png, dpi=130)
