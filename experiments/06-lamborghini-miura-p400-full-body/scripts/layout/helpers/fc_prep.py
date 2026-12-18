# Front clam target preparation:
#  1. remove the pocket at each outer end of the mouth (back wall at y ~ -1963, the underside of the upper lip and the top of
#     the lower lip inside the mouth, faces turned inward): internal surfaces, not the outer skin; elsewhere along the mouth
#     the cleaning of experiment 02 had already removed them, so the mouth becomes one clean slot with a rounded end
#  2. peel the rolled edges (6 mm)
import numpy as np, trimesh, subprocess
m = trimesh.load('panels_clean/miura_p400_front_clam.obj', process=False, force='mesh'); m.merge_vertices()
c = m.triangles_center; n = m.face_normals; ax = np.abs(c[:, 0])
box = (ax > 578) & (ax < 712) & (c[:, 1] > -2001) & (c[:, 1] < -1950) & (c[:, 2] > 199) & (c[:, 2] < 290)
inward = n[:, 0] * np.sign(c[:, 0]) < 0.0
flat_tb = np.abs(n[:, 2]) > 0.7
back = (n[:, 1] < -0.9) & (c[:, 1] > -1972)
drop = box & (inward | flat_tb | back)
print('mouth pocket faces removed:', drop.sum(), 'area', m.area_faces[drop].sum().round(0), 'mm2')
m.update_faces(~drop); m.remove_unreferenced_vertices()
parts = m.split(only_watertight=False); print('pieces after:', [len(p.faces) for p in parts])
m = max(parts, key=lambda p: p.area); m.export('targets/front_clam_unpeeled.obj')
subprocess.run('python3 peel_edges.py targets/front_clam_unpeeled.obj targets/front_clam.obj 6', shell=True)
