#!/usr/bin/env python3
"""Experiment 06 showcase: every fitted panel assembled into the whole car.
 - renders of the assembled limit surfaces (one colour per panel, cage lines optional) from several views
 - measured overall dimensions vs the published ones (length, width, height, wheelbase from the arch centres)
 - side and plan silhouettes of our surfaces drawn over the supplied blueprint, scaled by the published length
usage: showcase.py out_dir"""
import sys, os, json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
sys.path.insert(0, '/home/claude/skills/mesh-to-subd-nurbs/scripts'); sys.argv_ = sys.argv; sys.argv = ['x']
import fit_subd_cage as fsc
sys.argv = sys.argv_
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
O = '/home/claude/v9/out/'
PANELS = ['front_clam', 'cabin', 'rear_clam', 'tail_panel', 'door_left', 'door_right', 'sill_left', 'sill_right']
COL = {'front_clam': '#c8102e', 'cabin': '#d8572a', 'rear_clam': '#b5121b', 'tail_panel': '#8c1c13',
       'door_left': '#e0403a', 'door_right': '#e0403a', 'sill_left': '#5c5c5c', 'sill_right': '#5c5c5c'}

def limit(name, level=3):
    c = json.load(open(O + f'{name}_fit.json')); P = np.array(c['P'])
    T, Qk, Ck, fo = fsc.limit_operator(len(P), c['F'], c.get('crease', []), c.get('corners', []), level, fsc._cs(c))
    return np.asarray(T @ P), np.array(Qk), c

parts = {n: limit(n) for n in PANELS if os.path.exists(O + f'{n}_fit.json')}
missing = [n for n in PANELS if n not in parts]
allX = np.vstack([X for X, Q, c in parts.values()])

# ---------------------------------------------------------------- dimensions
lo, hi = allX.min(0), allX.max(0)
dims = dict(length=hi[1] - lo[1], width=hi[0] - lo[0], height=hi[2], ground_z=0.0)
def arch_centre(name, y0, y1, zmin):
    """Centre of a wheel arch: circle fitted in (y, z) to the panel's OUTLINE points along the arch (open edges of the
    limit surface, outer side x > 600, between y0 and y1, above zmin so the sill line is left out)."""
    X, Q, c = parts[name]
    E = np.sort(np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]), axis=1)
    u, cnt = np.unique(E, axis=0, return_counts=True); bv = np.unique(u[cnt == 1])
    A = X[bv]; A = A[(A[:, 0] > 600) & (A[:, 1] > y0) & (A[:, 1] < y1) & (A[:, 2] > zmin)][:, 1:]
    M = np.c_[2 * A[:, 0], 2 * A[:, 1], np.ones(len(A))]; b_ = (A ** 2).sum(1)
    cy, cz, k = np.linalg.lstsq(M, b_, rcond=None)[0]; r = np.sqrt(k + cy ** 2 + cz ** 2)
    return cy, cz, r
fr = arch_centre('front_clam', -1650, -760, 120)
rr = arch_centre('rear_clam', 880, 1720, 120) if 'rear_clam' in parts else (np.nan, np.nan, np.nan)
dims['front_arch'] = fr; dims['rear_arch'] = rr; dims['wheelbase'] = rr[0] - fr[0]
PUB = dict(length=4360, width=1760, height=1060, wheelbase=2500)
lines = ['| | ours (mm) | published (mm) | difference |', '|---|---|---|---|']
for k in ('length', 'width', 'height', 'wheelbase'):
    lines.append(f'| {k} | {dims[k]:.0f} | {PUB[k]} | {dims[k] - PUB[k]:+.0f} ({100 * (dims[k] - PUB[k]) / PUB[k]:+.1f} %) |')
open(OUT + '/dimensions.md', 'w').write('\n'.join(lines) + f"\n\nArch circles (y, z, r): front {np.round(fr, 0).tolist()}, rear {np.round(rr, 0).tolist()}.\n"
    "Length and width are of the body panels; height is the roof's top above the ground plane (z = 0) of the source model.\n"
    + (f"Panels missing from this assembly: {', '.join(missing)}.\n" if missing else ''))
print('\n'.join(lines))

# ---------------------------------------------------------------- shaded renders (painter's algorithm, flat shading)
LIGHT = np.array([-0.35, -0.45, 0.82]); LIGHT /= np.linalg.norm(LIGHT)
def render(ax, view, up=(0, 0, 1), title='', edges=False):
    v = np.asarray(view, float); v /= np.linalg.norm(v); up = np.asarray(up, float)
    r_ = np.cross(v, up); r_ /= np.linalg.norm(r_); u_ = np.cross(r_, v)
    polys, cols, depth = [], [], []
    for n, (X, Q, c) in parts.items():
        V = X[Q]; nrm = np.cross(V[:, 2] - V[:, 0], V[:, 3] - V[:, 1]); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
        front = (nrm @ v) < 0; nrm_v = np.where(front[:, None], nrm, -nrm)          # show both sides of the sheet
        sh = 0.35 + 0.65 * np.clip(nrm_v @ LIGHT, 0, 1) + 0.25 * np.clip(-(nrm_v @ v), 0, 1) ** 8
        base = np.array(matplotlib.colors.to_rgb(COL[n])); col = np.clip(base[None] * sh[:, None] + (1 - base[None]) * 0.25 * sh[:, None] ** 6, 0, 1)
        if not front.all(): col[~front] *= 0.55                                      # inside faces darker
        polys.append(np.stack([V @ r_, V @ u_], -1)); cols.append(col); depth.append(V.mean(1) @ v)
    P_ = np.concatenate(polys); C_ = np.concatenate(cols); D_ = np.concatenate(depth); o = np.argsort(-D_)
    ax.add_collection(PolyCollection(P_[o], facecolors=C_[o], edgecolors=C_[o], linewidths=0.15 if not edges else 0.3))
    ax.autoscale(); ax.set_aspect('equal'); ax.axis('off'); ax.set_title(title, fontsize=11)
VIEWS = [('three-quarter front', (0.55, 0.75, -0.38)), ('three-quarter rear', (0.6, -0.72, -0.35)), ('side (left)', (-1, 0, 0)),
         ('top (front up)', (0, 0, -1), (0, -1, 0)), ('front', (0, 1, 0)), ('rear', (0, -1, 0))]
fig, axs = plt.subplots(3, 2, figsize=(20, 19))
for ax, vw in zip(axs.ravel(), VIEWS):
    render(ax, vw[1], vw[2] if len(vw) > 2 else (0, 0, 1), vw[0])
fig.suptitle('Lamborghini Miura P400, all panels from SubD cages (limit surfaces)' + (f'  [missing: {", ".join(missing)}]' if missing else ''), fontsize=14)
plt.tight_layout(); plt.savefig(OUT + '/miura_assembled_views.png', dpi=55); plt.close()
fig, ax = plt.subplots(figsize=(16, 10)); render(ax, (0.55, 0.75, -0.38)); plt.tight_layout(); plt.savefig(OUT + '/miura_assembled_hero.png', dpi=80); plt.close()

# ---------------------------------------------------------------- blueprint overlays (side and plan)
from PIL import Image
BP = '/mnt/user-data/uploads/5b13847e-image.png'
if os.path.exists(BP):
    im = np.asarray(Image.open(BP).convert('L')).astype(float) / 255
    def extent(sub):                                   # extent of a drawing region: columns/rows with >= 2 dark pixels
        d_ = sub < 0.55; cs = np.where(d_.sum(0) >= 5)[0]; rs = np.where(d_.sum(1) >= 5)[0]
        return cs.min(), cs.max(), rs.min(), rs.max()
    # side view: upper-left drawing, plan view: lower-left drawing (regions found by looking at the image)
    side = im[0:178, 0:700]; plan = im[180:460, 0:700]
    sx0, sx1, sy0, sy1 = extent(side); px0, px1, py0, py1 = extent(plan)
    d_ = (side < 0.55).sum(1); sy1 = int(120 + np.argmax(d_[120:]))   # ground line = the darkest row under the tyres
    BPH = (sy1 - sy0) * PUB['length'] / (sx1 - sx0)                  # blueprint's own height at the published-length scale
    def overlay(img, ext, proj, fname, title, flipx=False):
        x0, x1, y0, y1 = ext; s = PUB['length'] / (x1 - x0)              # mm per pixel from the published length
        fig, ax = plt.subplots(figsize=(15, 15 * img.shape[0] / img.shape[1] + 1))
        ax.imshow(img, cmap='gray', extent=(0, img.shape[1] * s, img.shape[0] * s, 0), alpha=0.9)
        for n, (X, Q, c) in parts.items():
            a_, b_ = proj(X); V2 = np.stack([a_, b_], -1)[Q]
            ax.add_collection(PolyCollection(V2, facecolors=COL[n], edgecolors='none', alpha=0.10))
        ax.set_aspect('equal'); ax.set_title(title, fontsize=11); ax.set_xlabel('mm (blueprint scaled to the published 4,360 mm length)')
        plt.tight_layout(); plt.savefig(OUT + '/' + fname, dpi=70); plt.close()
    # side: blueprint front is on the right (nose at max px), ground at the drawing's lowest dark pixel (tyres)
    s_side = PUB['length'] / (sx1 - sx0)
    overlay(side, (sx0, sx1, sy0, sy1),
            lambda X: (sx1 * s_side - (X[:, 1] - lo[1]), sy1 * s_side - X[:, 2]),
            'blueprint_side_overlay.png', 'Side view: our panels (colour) over the blueprint (grey); front at right; ground = bottom of the tyres')
    s_plan = PUB['length'] / (px1 - px0); cy_ = (py0 + py1) / 2 * s_plan
    overlay(plan, (px0, px1, py0, py1),
            lambda X: (px1 * s_plan - (X[:, 1] - lo[1]), cy_ - X[:, 0]),
            'blueprint_plan_overlay.png', 'Plan view: our panels (colour) over the blueprint (grey); front at right')
    open(OUT + '/dimensions.md', 'a').write(f"\nThe side-view blueprint, scaled so its length is 4,360 mm, is {BPH:.0f} mm tall (its own proportions; the published height is 1,060 mm).\n")
json.dump({k: (np.asarray(v).tolist() if not isinstance(v, float) else v) for k, v in dims.items()}, open(OUT + '/dimensions.json', 'w'), indent=1)
print('missing:', missing)
