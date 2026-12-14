import sys, numpy as np, trimesh, cv2
sys.path.insert(0, '/home/claude/v3'); from render import render, vnormals
d = np.load(sys.argv[1]); X, T = d['X'], d['Tk']; out = sys.argv[2]
m = trimesh.load(__import__('os').environ.get('TARGET','hood_skin.obj'), process=False)
Vf = m.vertices[m.faces].reshape(-1, 3); Ff = np.arange(len(Vf)).reshape(-1, 3); Nf = np.repeat(m.face_normals, 3, 0)
views = [('whole', (0, 2300, 3300), (0, 560, 1430), 32), ('vent', (700, 1050, 2650), (250, 470, 2030), 20),
         ('ribs', (-500, 1300, 2600), (0, 520, 1750), 22), ('vent L top', (-250, 1400, 1700), (-250, 480, 2000), 18)]
rows = []
for mode in (1, 0):
    for nm, eye, tg, fov in views:
        a = render(Vf, Ff, Nf, '/tmp/a.png', 560, 360, eye, tg, fov=fov, mode=mode, stripes=28)
        b = render(X, T, vnormals(X, T), '/tmp/b.png', 560, 360, eye, tg, fov=fov, mode=mode, stripes=28)
        cv2.putText(a, 'game mesh ' + nm, (8, 22), 0, 0.6, (20, 20, 200), 2); cv2.putText(b, 'SubD fit ' + nm, (8, 22), 0, 0.6, (20, 20, 200), 2)
        rows.append(np.hstack([a, b]))
cv2.imwrite(out, np.vstack(rows))
