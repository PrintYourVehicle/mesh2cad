"""Shared helpers for the STEP tools in this folder: read a STEP or BREP file, and mesh it so that neighbouring faces share
their vertices. Welding goes by the CAD model's shared edges, never by distance (distance welding folds slivers over).
Written for cadquery-ocp 8.0.1.2."""
import numpy as np
from OCP.BRep import BRep_Builder, BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepTools import BRepTools
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE
from OCP.TopExp import TopExp, TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS, TopoDS_Shape

st = lambda c, n: getattr(c, n + '_s', None) or getattr(c, n)      # static methods carry an _s in some OCP builds


def read(path):
    if path.lower().endswith('.brep'):
        s = TopoDS_Shape(); st(BRepTools, 'Read')(s, path, BRep_Builder()); return s
    from OCP.STEPControl import STEPControl_Reader
    r = STEPControl_Reader()
    if 'RetDone' not in str(r.ReadFile(path)): raise SystemExit(f'cannot read {path}')
    r.TransferRoots(); return r.OneShape()


def faces(sh):
    e = TopExp_Explorer(sh, TopAbs_FACE); o = []
    while e.More(): o.append(st(TopoDS, 'Face')(e.Current())); e.Next()
    return o


def mesh(sh, deflection=.12, angle=.09, normals=False):
    """-> vertices, triangles, face index per triangle (and, with normals=True, the exact surface normal at each triangle corner). Open edges of the mesh are the open edges of the CAD model."""
    from OCP.collections import IndexedMap_TopoDS_Shape_TopTools_ShapeMapHasher as Map
    import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components
    BRepMesh_IncrementalMesh(sh, deflection, False, angle, True)
    edges = Map(); st(TopExp, 'MapShapes')(sh, TopAbs_EDGE, edges)
    V, T, K, NN, shared, o = [], [], [], [], {}, 0
    for i, f in enumerate(faces(sh)):
        l = TopLoc_Location(); t = st(BRep_Tool, 'Triangulation')(f, l)
        if t is None: print('warning: no mesh for face', i); continue
        tr = l.Transformation(); v = []
        for j in range(1, t.NbNodes() + 1): p = t.Node(j).Transformed(tr); v.append((p.X(), p.Y(), p.Z()))
        q = np.array([t.Triangle(j).Get() for j in range(1, t.NbTriangles() + 1)]) - 1
        if str(f.Orientation()).endswith('REVERSED'): q = q[:, ::-1]
        if normals:
            from OCP.BRepAdaptor import BRepAdaptor_Surface
            from OCP.gp import gp_Pnt, gp_Vec
            s = BRepAdaptor_Surface(f); nn = np.zeros((len(v), 3))
            for j in range(len(v)): w = t.UVNode(j + 1); p, a, b = gp_Pnt(), gp_Vec(), gp_Vec(); s.D1(w.X(), w.Y(), p, a, b); c = a.Crossed(b); nn[j] = (c.X(), c.Y(), c.Z())
            nn /= np.maximum(np.linalg.norm(nn, axis=1), 1e-12)[:, None]; NN.append((-nn if str(f.Orientation()).endswith('REVERSED') else nn)[q])
        e = TopExp_Explorer(f, TopAbs_EDGE)
        while e.More():
            E = st(TopoDS, 'Edge')(e.Current()); pg = st(BRep_Tool, 'PolygonOnTriangulation')(E, t, l)
            if pg is not None: shared.setdefault(edges.FindIndex(E), []).append(np.array([pg.Node(j) - 1 for j in range(1, pg.NbNodes() + 1)]) + o)
            e.Next()
        V.append(v); T.append(q + o); K.append(np.full(len(q), i)); o += len(v)
    I = []; J = []
    for L in shared.values():
        for x in L[1:]:
            assert len(x) == len(L[0]); I += L[0].tolist(); J += x.tolist()
    lab = connected_components(sp.coo_matrix((np.ones(len(I)), (I, J)), shape=(o, o)), directed=False)[1]
    V = np.vstack(V); c = np.bincount(lab); X = np.stack([np.bincount(lab, V[:, k]) / c for k in range(3)], -1); T = lab[np.vstack(T)]
    ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])
    return (X, T[ok], np.concatenate(K)[ok]) + ((np.vstack(NN)[ok],) if normals else ())


def load(path, **k):
    """any surface file -> trimesh: STEP / BREP, npz with X and Tri (as fit_subd_cage.py and fair_fit.py write), or a mesh file"""
    import trimesh
    p = path.lower()
    if p.endswith(('.step', '.stp', '.brep')): X, T, _ = mesh(read(path), **k); return trimesh.Trimesh(X, T, process=False)
    if p.endswith('.npz'): d = np.load(path); return trimesh.Trimesh(d['X'], d['Tri'] if 'Tri' in d else d['Tk'], process=False)
    return trimesh.load(path, process=False, force='mesh')
