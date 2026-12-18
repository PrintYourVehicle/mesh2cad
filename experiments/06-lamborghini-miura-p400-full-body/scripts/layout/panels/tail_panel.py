# Tail panel (half, mirrored about x = 0). Rolled edges (fake sheet thickness) peeled first. Profile front -> rear: plate, concave VALLEY (y ~ 2070),
# convex TOP EDGE (y ~ 2185, ~135 deg over ~6 mm), return flange folding down/back to its end.
# Columns (front -> rear): front edge, two plain lines, valley, top edge, flange end. Rows (outer -> centre): outer edge, two plain lines, centre line.
import sys; sys.path.insert(0, '/home/claude/v9')
from layout import Panel
p = Panel('tail_panel', '/home/claude/v9/targets/tail_panel.obj', sharp_deg=8)   # rolled edges peeled (peel_edges.py, 6 mm)
X = {}                                  # 3D anchor per (row, column): rows o (outer edge), s (side curl), m (middle), c (centre)
X['o', 'fe'] = (540, 1678, 649); X['o', 'fv'] = (513, 2071, 528); X['o', 'te'] = (515, 2169, 553); X['o', 'fl'] = (509, 2147, 514)
X['c', 'fe'] = (0, 1677, 668);   X['c', 'fv'] = (0, 2079, 536);   X['c', 'te'] = (0, 2185, 565);   X['c', 'fl'] = (0, 2163, 523)
cols = ['fe', 'p1', 'p2', 'fv', 'te', 'fl']; rows = ['o', 'm1', 'm2', 'c']
# nodes on the two boundary rows
for r in ('o', 'c'):
    for k in ('fe', 'fv', 'te', 'fl'): p.node(f'{r}_{k}', xyz=X[r, k], snap='bnd', corner=(r == 'o' and k in ('fe', 'fl', 'te')))   # te: the top edge ends in a sharp tip
import numpy as np
def lerp_uv(a, b, t): return (1 - t) * p.nodes[a]['uv'] + t * p.nodes[b]['uv']
for r in ('o', 'c'):
    p.node(f'{r}_p1', uv=lerp_uv(f'{r}_fe', f'{r}_fv', 0.40), snap='bnd')
    p.node(f'{r}_p2', uv=lerp_uv(f'{r}_fe', f'{r}_fv', 0.72), snap='bnd')
# inner rows: side curl (~25 mm in from the outer edge) and middle, as fractions between outer and centre nodes
for k in cols:
    p.node(f'm1_{k}', uv=lerp_uv(f'o_{k}', f'c_{k}', 0.33))
    p.node(f'm2_{k}', uv=lerp_uv(f'o_{k}', f'c_{k}', 0.67))
creases = {'fv': ('valley', 3.0), 'te': ('top_edge', 3.0)}
for k in cols:                      # column edges (across the panel)
    for a, b in zip(rows[:-1], rows[1:]):
        cr = creases.get(k)
        sh = cr[1] if cr else 10
        p.edge(f'{a}_{k}', f'{b}_{k}', 1, crease=cr[0] if cr else None, sharp=sh)
for r in rows:                      # row edges (along the panel)
    for a, b in zip(cols[:-1], cols[1:]):
        p.edge(f'{r}_{a}', f'{r}_{b}', 1, path='bnd' if r in ('o', 'c') else 'line')
for i in range(len(rows) - 1):
    for j in range(len(cols) - 1):
        p.patch(f'{rows[i]}_{cols[j]}', f'{rows[i]}_{cols[j+1]}', f'{rows[i+1]}_{cols[j+1]}', f'{rows[i+1]}_{cols[j]}')
p.build(); c = p.write('/home/claude/v9/out/tail_panel_cage0.json', '/home/claude/v9/out/tail_panel_lines.json', mirror=True, name='Miura P400 tail panel')
print('cage', len(c['P']), 'points', len(c['F']), 'quads', len(c['crease']), 'creases', 'corners', len(c['corners']))
p.plot('/home/claude/v9/out/tail_panel_layout.png')
