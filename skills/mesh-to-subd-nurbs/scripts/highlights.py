#!/usr/bin/env python3
"""Numbers for zebra quality, for one or more surfaces on the same test lines.

usage: highlights.py a=surface.step b=other.step --line x,z=350 --line z,x=250,-1900:-650 [--out r.json]

--line AXIS,FIXED=VALUE[,FROM:TO]   rays come in from +AXIS (use -z etc. for the other side); FIXED=VALUE is the height or offset of the line;
                                    the line runs along the remaining axis, FROM:TO limits it.
A surface may be several files joined with commas. Along each line it takes how fast the surface normal turns (degrees per mm, what a curvature comb shows) and reports
bumps per metre and variation per metre. Lower is calmer. Edges and openings (normal jumping more than 3 degrees in 5 mm) and 20 mm round them are left out,
in every surface at once, so the numbers compare like with like. A faceted mesh always scores badly: compare CAD surfaces or finely subdivided cages. Do NOT compare a surface with a blurred copy of itself: that punishes real shape."""
import argparse, json, os, sys, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks


def load(files):
    """-> mesh and the normal at every triangle corner: exact for CAD files. Normals averaged from a CAD file's display mesh would add bumps that are not there."""
    import cadio
    M, C = [], []
    for f in files:
        if f.lower().endswith(('.step', '.stp', '.brep')): X, T, _, c = cadio.mesh(cadio.read(f), normals=True); m = trimesh.Trimesh(X, T, process=False)
        else: m = cadio.load(f); c = m.vertex_normals[m.faces]
        M.append(m); C.append(c)
    m = trimesh.util.concatenate(M) if len(M) > 1 else M[0]; m.metadata['corner_normals'] = np.vstack(C); return m


def sample(m, axis, sign, fixed, value, lo, hi, step=5.):
    run = 3 - axis - fixed; s = np.arange(lo, hi, step); O = np.zeros((len(s), 3)); O[:, run] = s; O[:, fixed] = value; O[:, axis] = sign * (abs(m.bounds).max() + 500); D = np.zeros_like(O); D[:, axis] = -sign
    loc, ri, ti = m.ray.intersects_location(O, D, multiple_hits=False); b = trimesh.triangles.points_to_barycentric(m.triangles[ti], loc); n = np.einsum('ij,ijk->ik', b, m.metadata['corner_normals'][ti])
    P = np.full((len(s), 3), np.nan); N = P.copy(); P[ri] = loc; N[ri] = n / np.linalg.norm(n, axis=1)[:, None]; return P, N * np.sign(N[:, axis:axis + 1]) * sign, run


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('surfaces', nargs='+'); ap.add_argument('--line', action='append', required=True); ap.add_argument('--out'); a = ap.parse_args()
    S = {}
    for s in a.surfaces: n, f = s.split('=', 1); S[n] = load(f.split(','))
    R = {}; tot = {n: [0, 0., 0.] for n in S}
    for spec in a.line:
        p = spec.split(','); sg = -1 if p[0][0] == '-' else 1; ax = 'xyz'.index(p[0][-1]); fx, val = p[1].split('='); fx = 'xyz'.index(fx); run = 3 - ax - fx
        lo, hi = map(float, p[2].split(':')) if len(p) > 2 else (min(m.bounds[0][run] for m in S.values()), max(m.bounds[1][run] for m in S.values()))
        Q = {n: sample(m, ax, sg, fx, float(val), lo, hi) for n, m in S.items()}; ok = np.all([np.isfinite(q[1][:, 0]) for q in Q.values()], 0); p0 = next(iter(Q.values()))[0]
        for P, N, _ in Q.values():
            with np.errstate(invalid='ignore'): ok &= ~(np.linalg.norm(P - p0, axis=1) > 15)
            j = np.degrees(np.linalg.norm(np.diff(N, axis=0), axis=1))
            for i in np.where(~(j < 3))[0]: ok[max(i - 4, 0):i + 5] = False
        r = {n: [0, 0., 0.] for n in S}
        for s in np.split(np.arange(len(ok)), np.where(np.diff(ok.astype(int)))[0] + 1):
            if not ok[s[0]] or len(s) < 30: continue
            for n, (P, N, _) in Q.items():
                th = np.degrees(np.unwrap(np.arctan2(N[s, run], np.abs(N[s, ax])))); k = np.gradient(gaussian_filter1d(th, 2), 5.)[3:-3]
                r[n][0] += len(find_peaks(k, prominence=.004)[0]) + len(find_peaks(-k, prominence=.004)[0]); r[n][1] += np.abs(np.diff(k)).sum(); r[n][2] += len(s) * .005
        R[spec] = {n: dict(metres=round(v[2], 2), bumps=int(v[0]), variation=round(float(v[1]), 3)) for n, v in r.items()}; print(spec, R[spec])
        for n in S: tot[n] = [x + y for x, y in zip(tot[n], r[n])]
    R['all'] = {n: dict(metres=round(v[2], 2), bumps_per_m=round(v[0] / v[2], 2), variation_per_m=round(v[1] / v[2], 3)) if v[2] else 'no usable stretch' for n, v in tot.items()}; print('all', R['all'])
    if a.out: json.dump(R, open(a.out, 'w'), indent=1)
