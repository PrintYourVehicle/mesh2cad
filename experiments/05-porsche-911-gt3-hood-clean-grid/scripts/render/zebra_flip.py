import sys, numpy as np, cv2, trimesh
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); from zr_render import render
m = trimesh.load('target_quads_nobadge.obj', process=False, force='mesh')
rows = []
views = [((-330, 900, 1480), (-130, 640, 1700), 26), ((60, 860, 1500), (-130, 640, 1720), 24)]
for eye, tg, fov in views:
    r = []
    import os
    for nm, f in [('game mesh', None)] + [tuple(x.split('=')) for x in os.environ['FITS'].split(',')]:
        if f is None: X, T = m.vertices, m.faces
        else: d = np.load(f); X, T = d['X'], d['Tk']
        N = trimesh.Trimesh(X, T, process=False).vertex_normals
        img = render(X, T, N, '/tmp/z.png', 460, 360, eye, tg, fov=fov, mode=1, stripes=60).copy()
        cv2.putText(img, nm + ' (zebra)', (8, 20), 0, 0.55, (0, 0, 200), 1, cv2.LINE_AA); r.append(img)
    rows.append(np.hstack(r))
cv2.imwrite(sys.argv[1], np.vstack(rows))
