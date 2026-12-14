# Export each final quad panel (triangulated, normals pointing out of the car) as an STL in mm.
import numpy as np, trimesh, sys
sys.path.insert(0, '/home/claude/miura')
P_ = {'front_clam': 'front_clam', 'cabin': 'cabin', 'rear_clam': 'rear_clam', 'tail_panel': 'tail_panel',
      'door_L': 'door_L', 'door_R': 'door_L', 'sill_L': 'sill_covers', 'sill_R': 'sill_covers'}
for key, src in P_.items():
    d = np.load(f'/home/claude/miura/cage_{src}.npz'); P = d['P0'].copy(); Q = d['Q'].copy()
    skin = trimesh.load(f'/home/claude/miura/skin_{src}.obj', process=False)
    m = trimesh.Trimesh(P, np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), process=False)
    _, _, tid = trimesh.proximity.closest_point(skin, m.triangles_center[::7])
    if ((skin.face_normals[tid] * m.face_normals[::7]).sum(1) > 0).mean() < 0.5: Q = Q[:, ::-1]
    if key.endswith('_R'): P[:, 0] *= -1; Q = Q[:, ::-1]
    m = trimesh.Trimesh(P, np.vstack([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]), process=False)
    m.export(f'in_{key}.stl'); print(key, len(m.faces), 'tris, outward share', round(float(((m.vertex_normals * (m.vertices - m.vertices.mean(0))).sum(1) > 0).mean()), 2))
