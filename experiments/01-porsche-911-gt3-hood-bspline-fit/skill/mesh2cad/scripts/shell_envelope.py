"""mesh2cad / shell_envelope.py: the true inner boundary of a constant-thickness shell under an outer surface.

    g(p) = min_q [ h(q) - sqrt(T^2 - |p - q|^2) ]      (lower envelope of balls of radius T on the outer surface)

The result is evaluated on a regular grid in a local frame (e1, e2, up). Here `up` points out of the part (the material
lies below the outer surface). Unlike a plain offset this never folds at creases sharper than T: where a true offset would fold, it takes the
deeper sheet, so every point of the solid is at least T from the outside. Fit a height field to `g`, push it down
wherever it ends up above `g` (one-sided correction), and close the edges with walls: see the hood experiment's
build_solid.py and references/thickness.md.

    from shell_envelope import frame, inner_envelope
    F = frame(up)                                   # 3x3, rows e1, e2, up
    X, Y, g = inner_envelope(points @ F.T, T=3.0, h=0.5)
"""
import numpy as np

def frame(up):
    up = np.asarray(up, float); up /= np.linalg.norm(up)
    a = np.array([1., 0, 0]) if abs(up[0]) < 0.9 else np.array([0, 1., 0])
    e1 = a - up * (a @ up); e1 /= np.linalg.norm(e1); e2 = np.cross(up, e1)
    return np.stack([e1, e2, up])

def inner_envelope(L, T=3.0, h=0.5, pad=None):
    """L: (n,3) dense samples of the OUTER surface in the local frame (x, y, height). Sample spacing should be <= h.
    Returns grid coordinates X, Y (2D, ij-indexed) and g (inf where no surface point lies within T)."""
    pad = T + 2 * h if pad is None else pad
    x0, y0 = L[:, 0].min() - pad, L[:, 1].min() - pad
    nx = int((L[:, 0].max() + pad - x0) / h) + 1; ny = int((L[:, 1].max() + pad - y0) / h) + 1
    g = np.full(nx * ny, np.inf)
    ix = np.floor((L[:, 0] - x0) / h).astype(int); iy = np.floor((L[:, 1] - y0) / h).astype(int)
    r = int(np.ceil(T / h)) + 1
    for a in range(-r, r + 2):
        for b in range(-r, r + 2):
            gi, gk = ix + a, iy + b
            ok = (gi >= 0) & (gi < nx) & (gk >= 0) & (gk < ny)
            dx = x0 + gi[ok] * h - L[ok, 0]; dy = y0 + gk[ok] * h - L[ok, 1]; d2 = dx * dx + dy * dy; m = d2 < T * T
            np.minimum.at(g, gi[ok][m] * ny + gk[ok][m], L[ok, 2][m] - np.sqrt(T * T - d2[m]))
    X, Y = np.meshgrid(x0 + np.arange(nx) * h, y0 + np.arange(ny) * h, indexing='ij')
    return X, Y, g.reshape(nx, ny)

if __name__ == '__main__':   # self-test: plane z=0 with a sharp 90-degree concave step
    xs, ys = np.meshgrid(np.arange(0, 40, 0.25), np.arange(0, 10, 0.25), indexing='ij')
    z = np.where(xs < 20, 0.0, 5.0)
    wall = np.array([[20.0, y, zz] for y in np.arange(0, 10, 0.25) for zz in np.arange(0, 5, 0.25)])
    P = np.vstack([np.c_[xs.ravel(), ys.ravel(), z.ravel()], wall])
    X, Y, g = inner_envelope(P, T=3.0, h=0.25)
    j = np.argmin(abs(Y[0] - 5)); row = g[:, j]
    print('far from the step: g =', round(float(row[np.argmin(abs(X[:, 0] - 5))]), 3), '(expect -3)')
    print('1 mm past the step (x=21): g =', round(float(row[np.argmin(abs(X[:, 0] - 21))]), 3), '(expect -2.828: the foot of the wall is 1 mm away)')
    print('on the upper level (x=25): g =', round(float(row[np.argmin(abs(X[:, 0] - 25))]), 3), '(expect 2.0 = 5 - 3)')
