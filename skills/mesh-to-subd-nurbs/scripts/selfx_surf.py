#!/usr/bin/env python3
"""Self-intersections of a fitted limit surface (fit_limit.npz), clustered by place.  usage: selfx_surf.py fit_limit.npz"""
import sys, bpy, numpy as np, collections
from mathutils.bvhtree import BVHTree
d = np.load(sys.argv[1]); X, T = d['X'], d['Tri']
t = BVHTree.FromPolygons(X.tolist(), T.tolist())
pr = [(a, b) for a, b in t.overlap(t) if not set(T[a]) & set(T[b])]
print('self-intersecting triangle pairs:', len(pr))
if pr:
    c = X[T[[a for a, b in pr]]].mean(1); K = collections.Counter(map(tuple, np.round(c / 40).astype(int)))
    for k, n in K.most_common(8): print('  ', np.array(k) * 40, n)
