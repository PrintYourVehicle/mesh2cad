# Boundary loops of the target mesh: the outline and the two vent openings (used to lay the grid and the lip rings)
import numpy as np, trimesh, networkx as nx
m = trimesh.load('target_quads_nobadge.obj', process=False)
E = m.edges_sorted; u, cnt = np.unique(E, axis=0, return_counts=True); b = u[cnt == 1]
G = nx.Graph(); G.add_edges_from(b.tolist())
loops = sorted([nx.cycle_basis(G.subgraph(c))[0] for c in nx.connected_components(G)], key=lambda l: -len(l))
np.save('outline.npy', m.vertices[loops[0]])
np.save('vent_L.npy', [m.vertices[l] for l in loops[1:] if m.vertices[l][:, 0].mean() < 0][0])
np.save('vent_R.npy', [m.vertices[l] for l in loops[1:] if m.vertices[l][:, 0].mean() > 0][0])
