import sys, numpy as np, trimesh, cv2, os
sys.path.insert(0, '/home/claude/v3'); from render import render, vnormals
d = np.load(sys.argv[1]); X, T = d['X'], d['Tk']; out = sys.argv[2]
m = trimesh.load(os.environ.get('TARGET', 'hood_skin.obj'), process=False)
Vf = m.vertices[m.faces].reshape(-1, 3); Ff = np.arange(len(Vf)).reshape(-1, 3); Nf = np.repeat(m.face_normals, 3, 0)
views = [('rib mid', (-60, 820, 1450), (-140, 680, 1560), 14), ('rib at vent', (-40, 700, 1760), (-120, 570, 1870), 14),
         ('vent L lip', (-200, 650, 1850), (-250, 480, 2030), 22), ('scoop side', (-650, 700, 1800), (-380, 480, 1960), 18)]
rows = []
for nm, eye, tg, fov in views:
    r = []
    for mode in (0, 1):
        a = render(Vf, Ff, Nf, '/tmp/a.png', 420, 300, eye, tg, fov=fov, mode=mode, stripes=40)
        b = render(X, T, vnormals(X, T), '/tmp/b.png', 420, 300, eye, tg, fov=fov, mode=mode, stripes=40)
        cv2.putText(a, 'game ' + nm, (6, 18), 0, 0.5, (20, 20, 200), 1); cv2.putText(b, 'SubD ' + nm, (6, 18), 0, 0.5, (20, 20, 200), 1)
        r += [a, b]
    rows.append(np.hstack(r))
cv2.imwrite(out, np.vstack(rows))
