"""
STL surface -> thickened solid: core algorithm

Method (one-sided modes):
  * Design surface : the input STL triangles are used as-is (coordinates are never changed)
  * Back surface   : generated with Marching Cubes from a signed distance field (SDF)
  * Edge walls     : generated perpendicular to the design surface, using a field that
                     excludes every point whose closest point lies on an open boundary
  * Stitching      : the SDF mesh is clipped at depth `tau` from the design surface, and each
                     boundary loop of the design surface is joined to its clipped loop with
                     a strip of triangles

The solid is defined as "the set of points whose closest point is in the interior of the
design surface, lying on its back side within distance t". As a result, material that would
poke through another part of the design surface is trimmed automatically (local thinning),
and the edge walls are perpendicular to the design surface.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

import numpy as np
import igl
import pyvista as pv
import trimesh
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, grey_dilation, grey_erosion
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


class ThickenError(Exception):
    pass


MODE_BACK = "back"    # thicken opposite to the normals
MODE_FRONT = "front"  # thicken along the normals
MODE_BOTH = "both"    # split to both sides (the design surface is not preserved)

QUALITY_DIVISOR = {"standard": 16.0, "high": 32.0}
SMOOTH_SIGMA_VOX = 1.0   # strength of distance-field smoothing (in voxels)
OPEN_START_VOX = 3.0     # depth from the design surface (in voxels) where the opening starts
OPEN_RADIUS_VOX = 2      # opening radius used to remove sub-voxel knife edges (in voxels)
QUALITY_LIMIT = {"standard": 40e6, "high": 120e6}
DECIMATE = 0.0   # fraction of back-side triangles to remove after clipping (added for large parts)   # rough upper limit of evaluated voxels


@dataclass
class SurfaceInfo:
    mesh: trimesh.Trimesh
    n_faces_in: int
    removed_degenerate: int
    removed_duplicate: int
    removed_fragments: int
    filled_tiny_holes: int
    boundary_loops: int
    winding_consistent: bool
    nonmanifold_edges: int
    extents: np.ndarray
    area: float

    def summary(self) -> str:
        e = self.extents
        lines = [
            f"Triangles: {len(self.mesh.faces):,} (loaded {self.n_faces_in:,})",
            f"Size: {e[0]:.1f} x {e[1]:.1f} x {e[2]:.1f} mm",
            f"Surface area: {self.area:,.0f} mm²",
            f"Open boundary loops: {self.boundary_loops}",
            f"Normals: {'consistent' if self.winding_consistent else 'inconsistent (fixed automatically)'}",
        ]
        fixes = []
        if self.removed_degenerate:
            fixes.append(f"{self.removed_degenerate} zero-area triangle(s) removed")
        if self.removed_duplicate:
            fixes.append(f"{self.removed_duplicate} duplicate triangle(s) removed")
        if self.removed_fragments:
            fixes.append(f"{self.removed_fragments} tiny floating fragment(s) removed")
        if self.filled_tiny_holes:
            fixes.append(f"{self.filled_tiny_holes} tiny hole(s) filled")
        if fixes:
            lines.append("Auto-fixed: " + ", ".join(fixes))
        if self.nonmanifold_edges:
            lines.append(f"Note: {self.nonmanifold_edges} non-manifold edge(s)")
        return "\n".join(lines)


@dataclass
class ThickenResult:
    mesh: trimesh.Trimesh
    voxel: float
    watertight: bool
    volume: float
    warnings: list = field(default_factory=list)
    log: list = field(default_factory=list)
    design_face_count: int = 0


# ----------------------------------------------------------------------------
# Loading and cleaning the input
# ----------------------------------------------------------------------------
def load_surface(path: str) -> SurfaceInfo:
    raw = trimesh.load(path, force="mesh", process=False)
    if not isinstance(raw, trimesh.Trimesh) or len(raw.faces) == 0:
        raise ThickenError("Could not read any triangles from the STL file.")
    n_in = len(raw.faces)

    m = trimesh.Trimesh(raw.vertices.copy(), raw.faces.copy(), process=False)
    m.merge_vertices(digits_vertex=6)

    # Zero-area triangles / triangles with repeated vertices
    F = m.faces
    degen = (F[:, 0] == F[:, 1]) | (F[:, 1] == F[:, 2]) | (F[:, 0] == F[:, 2])
    tri = m.vertices[F]
    area2 = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    scale = max(float(np.max(m.extents)), 1e-9)
    degen |= area2 < (1e-10 * scale) ** 2
    n_degen = int(degen.sum())
    m.update_faces(~degen)

    # Duplicate triangles
    key = np.sort(m.faces, axis=1)
    _, first = np.unique(key, axis=0, return_index=True)
    keep = np.zeros(len(m.faces), bool)
    keep[first] = True
    n_dup = int((~keep).sum())
    m.update_faces(keep)
    m.remove_unreferenced_vertices()

    # Tiny floating fragments (components that are negligible in face count and area)
    labels = _face_components(m)
    n_comp = labels.max() + 1
    comp_area = np.bincount(labels, weights=m.area_faces, minlength=n_comp)
    comp_cnt = np.bincount(labels, minlength=n_comp)
    total = comp_area.sum()
    small = (comp_cnt <= 20) & (comp_area < 1e-3 * total)
    n_frag = int(small.sum())
    if n_frag:
        m.update_faces(~small[labels])
        m.remove_unreferenced_vertices()

    winding_ok = bool(m.is_winding_consistent)
    if not winding_ok:
        # fix_winding makes the winding consistent but may pick the OPPOSITE global orientation, which then thickens
        # the part outward. Keep the side the input's normals voted for (area-weighted).
        n_before = m.face_normals.copy(); a_ = m.area_faces.copy()
        trimesh.repair.fix_winding(m)
        if float((a_ * (m.face_normals * n_before).sum(1)).sum()) < 0:
            m.invert()

    edges = np.sort(m.edges, axis=1)
    _, cnt = np.unique(edges, axis=0, return_counts=True)
    n_nonmani = int((cnt > 2).sum())

    # Fill tiny holes (perimeter < 0.5 mm, e.g. left over from removing zero-area triangles)
    loops = _boundary_loops(m.faces, m.vertices)
    n_tiny = 0
    add = []
    for lp in loops:
        P = m.vertices[lp]
        per = np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1).sum()
        if per < 0.5 and len(lp) >= 3:
            # triangulate against the direction of the directed boundary
            for i in range(1, len(lp) - 1):
                add.append((lp[0], lp[i + 1], lp[i]))
            n_tiny += 1
    if add:
        m = trimesh.Trimesh(m.vertices, np.vstack([m.faces, np.array(add)]), process=False)
        loops = _boundary_loops(m.faces, m.vertices)

    return SurfaceInfo(
        mesh=m, n_faces_in=n_in, removed_degenerate=n_degen, removed_duplicate=n_dup,
        removed_fragments=n_frag, filled_tiny_holes=n_tiny, boundary_loops=len(loops),
        winding_consistent=winding_ok, nonmanifold_edges=n_nonmani,
        extents=m.extents.copy(), area=float(m.area),
    )


def _face_components(m: trimesh.Trimesh) -> np.ndarray:
    adj = m.face_adjacency
    n = len(m.faces)
    if len(adj) == 0:
        return np.arange(n)
    g = coo_matrix((np.ones(len(adj)), (adj[:, 0], adj[:, 1])), shape=(n, n))
    _, labels = connected_components(g, directed=False)
    return labels


def _directed_boundary_edges(faces: np.ndarray) -> np.ndarray:
    """Boundary edges (u -> v), oriented as in the winding of their face."""
    e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    es = np.sort(e, axis=1)
    _, inv, cnt = np.unique(es, axis=0, return_inverse=True, return_counts=True)
    return e[cnt[inv.ravel()] == 1]


def _boundary_loops(faces: np.ndarray, verts: np.ndarray | None = None) -> list[np.ndarray]:
    """Walk the boundary edges and split them into directed loops (vertex index arrays)."""
    be = _directed_boundary_edges(faces)
    if len(be) == 0:
        return []
    nxt: dict[int, list[int]] = {}
    for u, v in be:
        nxt.setdefault(int(u), []).append(int(v))
    used = set()
    loops = []
    for u0, v0 in be:
        if (int(u0), int(v0)) in used:
            continue
        loop = [int(u0)]
        u, v = int(u0), int(v0)
        used.add((u, v))
        guard = 0
        while v != loop[0]:
            loop.append(v)
            cands = [w for w in nxt.get(v, []) if (v, w) not in used]
            if not cands:
                break
            if len(cands) > 1 and verts is not None:
                # non-manifold vertex: continue in the direction closest to the previous one
                d0 = verts[v] - verts[u]
                cands.sort(key=lambda w: -np.dot(d0, verts[w] - verts[v]))
            u, v = v, cands[0]
            used.add((u, v))
            guard += 1
            if guard > len(be) + 5:
                break
        loops.append(np.array(loop, dtype=np.int64))
    return loops


# ----------------------------------------------------------------------------
# Choosing the voxel size
# ----------------------------------------------------------------------------
def choose_voxel(info: SurfaceInfo, thickness: float, quality: str = "standard",
                 voxel_override: float | None = None) -> tuple[float, list[str]]:
    warns = []
    if voxel_override and voxel_override > 0:
        v = float(voxel_override)
    else:
        v = thickness / QUALITY_DIVISOR.get(quality, 16.0)
        limit = QUALITY_LIMIT.get(quality, 40e6)
        est = info.area * (thickness + 8 * v) / v ** 3
        if est > limit:
            v2 = (info.area * thickness / limit) ** (1.0 / 3.0)
            # grow a little to account for the (t + 8v) band
            while info.area * (thickness + 8 * v2) / v2 ** 3 > limit:
                v2 *= 1.05
            warns.append(
                f"The model is large relative to the thickness, so the voxel size was coarsened "
                f"from {v:.2f} mm to {v2:.2f} mm. (Back surface and edge walls become less "
                "accurate. The design surface is not affected.)")
            v = v2
    if v > thickness / 3.0:
        warns.append(
            f"The voxel size {v:.2f} mm is too coarse for a thickness of {thickness:.2f} mm. "
            "The result may be inaccurate.")
    return v, warns


# ----------------------------------------------------------------------------
# Distance to the open boundary
# ----------------------------------------------------------------------------
class _BoundaryDistance:
    """Exact distance to the boundary polylines (libigl segment AABB, multithreaded)."""

    def __init__(self, verts: np.ndarray, faces: np.ndarray):
        be = _directed_boundary_edges(faces)
        self.has = len(be) > 0
        if not self.has:
            return
        used = np.unique(be)
        remap = -np.ones(len(verts), np.int64)
        remap[used] = np.arange(len(used))
        self.V = np.ascontiguousarray(verts[used], dtype=np.float64)
        self.E = np.ascontiguousarray(remap[be], dtype=np.int64)

    def query(self, P: np.ndarray) -> np.ndarray:
        if not self.has or len(P) == 0:
            return np.full(len(P), np.inf)
        d2, _, _ = igl.point_mesh_squared_distance(np.ascontiguousarray(P, dtype=np.float64),
                                                   self.V, self.E)
        return np.sqrt(d2)


# ----------------------------------------------------------------------------
# Main routine
# ----------------------------------------------------------------------------
def thicken(info: SurfaceInfo, thickness: float, mode: str = MODE_BACK,
            quality: str = "standard", voxel_override: float | None = None,
            progress=None, cancel=None) -> ThickenResult:
    t0 = time.time()
    log: list[str] = []

    def prog(frac, msg):
        if progress:
            progress(float(frac), msg)
        if cancel and cancel():
            raise ThickenError("Cancelled.")

    if thickness <= 0:
        raise ThickenError("The thickness must be a positive value.")

    m = info.mesh
    V = np.ascontiguousarray(m.vertices, dtype=np.float64)
    Fd = np.ascontiguousarray(m.faces, dtype=np.int64)

    v, warns = choose_voxel(info, thickness, quality, voxel_override)
    log.append(f"Voxel size: {v:.3f} mm")

    # --- sign convention: s > 0 is the "front" (the side that is NOT thickened) ---
    sign = 1.0 if mode in (MODE_BACK, MODE_BOTH) else -1.0
    design_faces = Fd if mode != MODE_FRONT else Fd[:, ::-1].copy()

    # --- grid ---
    pad = thickness + 4 * v
    lo = V.min(0) - pad
    hi = V.max(0) + pad
    dims = np.ceil((hi - lo) / v).astype(int) + 1
    BS = 96  # cells per block
    nblk = np.ceil((dims - 1) / BS).astype(int)
    log.append(f"Grid: {dims[0]} x {dims[1]} x {dims[2]} ({nblk.prod()} blocks)")

    band = thickness + 3 * v if mode != MODE_BOTH else thickness / 2 + 3 * v
    bdist = _BoundaryDistance(V, Fd)
    face_n = m.face_normals

    # Active blocks (distance from the block center to the surface)
    bi = np.stack(np.meshgrid(*[np.arange(n) for n in nblk], indexing="ij"), -1).reshape(-1, 3)
    centers = lo + (bi * BS + BS / 2.0) * v
    half_diag = math.sqrt(3) * BS * v / 2
    dc, _, _ = igl.point_mesh_squared_distance(centers, V, Fd)
    active = bi[np.sqrt(dc) <= half_diag + band]
    log.append(f"Active blocks: {len(active)} / {len(bi)}")
    if len(active) == 0:
        raise ThickenError("Nothing to compute.")

    prog(0.02, "Computing distance field...")
    all_pts, all_tris = [], []
    voff = 0
    BIG = 1e6
    # Anti-aliasing of the distance field. Linear parts of the field (flat walls and back
    # surfaces) are left untouched; only jagged artifacts from sub-voxel features are removed.
    #   1) opening (radius OPEN_RADIUS_VOX): removes knife edges thinner than the grid
    #   2) Gaussian smoothing: evens out remaining voxel steps
    #   Both operations preserve linear (planar) distance fields exactly.
    sig = SMOOTH_SIGMA_VOX
    rop = OPEN_RADIUS_VOX
    Hs = int(math.ceil(3 * sig)) if sig > 0 else 0
    H = Hs + 2 * rop                                  # block halo
    CLAMP = (3 * sig + 2 * rop + 2) * v
    if rop > 0:
        rr = np.arange(-rop, rop + 1)
        bz, by, bx = np.meshgrid(rr, rr, rr, indexing="ij")
        ball = (bx * bx + by * by + bz * bz) <= rop * rop + 1e-9
    for n_done, (ix, iy, iz) in enumerate(active):
        i0 = np.array([ix, iy, iz]) * BS
        i1 = np.minimum(i0 + BS, dims - 1)
        nd = i1 - i0 + 1
        org = lo + i0 * v
        ndh = nd + 2 * H
        orgh = org - H * v
        gx = orgh[0] + np.arange(ndh[0]) * v
        gy = orgh[1] + np.arange(ndh[1]) * v
        gz = orgh[2] + np.arange(ndh[2]) * v
        # VTK point order (x varies fastest)
        Z, Y, X = np.meshgrid(gz, gy, gx, indexing="ij")
        P = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])

        Fv = np.full(len(P), BIG)
        Dv = np.full(len(P), BIG)   # distance from the design surface

        # Speed-up: coarse test per 8x8x8-point cell; cells far from the surface are skipped
        CS = 8
        cdims = (ndh + CS - 1) // CS
        ck, cj, ci = np.meshgrid(np.arange(cdims[2]), np.arange(cdims[1]), np.arange(cdims[0]),
                                 indexing="ij")
        ccen = orgh + (np.column_stack([ci.ravel(), cj.ravel(), ck.ravel()]) * CS + (CS - 1) / 2.0) * v
        cd2, _, _ = igl.point_mesh_squared_distance(ccen, V, Fd)
        cnear = np.sqrt(cd2) <= band * 1.4 + math.sqrt(3) * CS / 2.0 * v
        pk = (np.arange(ndh[2]) // CS)[:, None, None]
        pj = (np.arange(ndh[1]) // CS)[None, :, None]
        pi = (np.arange(ndh[0]) // CS)[None, None, :]
        near = cnear.reshape(cdims[2], cdims[1], cdims[0])[pk, pj, pi].ravel()

        valid = np.zeros(len(P), bool)
        S = np.zeros(len(P))
        I = -np.ones(len(P), np.int64)
        C = np.zeros((len(P), 3))
        if near.any():
            Sn, In, Cn, _ = igl.signed_distance(
                P[near], V, Fd, sign_type=igl.SIGNED_DISTANCE_TYPE_PSEUDONORMAL,
                upper_bound=band * 1.5)
            S[near], I[near], C[near] = Sn, In, Cn
            valid[near] = (In >= 0) & (np.abs(Sn) < band * 1.4)
        if valid.any():
            Pv, Sv, Iv, Cv = P[valid], S[valid] * sign, I[valid], C[valid]
            Dv[valid] = np.abs(Sv)
            dB = bdist.query(Cv)
            on_b = dB < 1e-7 * max(1.0, float(np.max(info.extents)))
            # Inside: estimate the lateral distance to the wall from the distance dX to the
            # boundary polyline and the distance d to the surface. For a planar surface,
            # sqrt(dX² - d²) is exactly the distance to the wall (the plane along the normal).
            # It goes to 0 continuously where the closest point switches between interior and
            # boundary, which avoids staircase artifacts.
            dX = bdist.query(Pv)
            d = np.abs(Sv)
            L = -np.sqrt(np.maximum(dX * dX - d * d, 0.0))
            if on_b.any():
                d = Pv[on_b] - Cv[on_b]
                n = face_n[Iv[on_b]]
                tang = d - np.einsum("ij,ij->i", d, n)[:, None] * n
                L[on_b] = np.linalg.norm(tang, axis=1) + 1e-9
            if mode == MODE_BOTH:
                Fv[valid] = np.maximum(np.abs(Sv) - thickness / 2.0, L)
            else:
                Fv[valid] = np.maximum(np.maximum(Sv, -Sv - thickness), L)

        if H > 0:
            Fg = np.clip(Fv, -CLAMP, CLAMP).reshape(ndh[2], ndh[1], ndh[0])
            if rop > 0:
                Fo = grey_dilation(Fg, footprint=ball, mode="nearest")
                Fo = grey_erosion(Fo, footprint=ball, mode="nearest")
                # keep legitimately thin parts near the design surface; apply the opening
                # only deeper inside (knife edges)
                w = np.clip((Dv.reshape(Fg.shape) - OPEN_START_VOX * v) / (2.0 * v), 0.0, 1.0)
                Fg = (1.0 - w) * Fg + w * Fo
            if sig > 0:
                Fg = gaussian_filter(Fg, sigma=sig, mode="nearest", truncate=Hs / sig)
            Fv = Fg[H:H + nd[2], H:H + nd[1], H:H + nd[0]].ravel()

        if (Fv < 0).any() and (Fv > 0).any():
            grid = pv.ImageData(dimensions=tuple(int(x) for x in nd), spacing=(v, v, v),
                                origin=tuple(org))
            grid.point_data["f"] = Fv
            iso = grid.contour([0.0], scalars="f", method="flying_edges")
            if iso.n_points > 0:
                iso = iso.triangulate()
                tris = iso.faces.reshape(-1, 4)[:, 1:]
                all_pts.append(np.asarray(iso.points, dtype=np.float64))
                all_tris.append(tris + voff)
                voff += iso.n_points
        prog(0.02 + 0.68 * (n_done + 1) / len(active),
             f"Computing distance field... ({n_done + 1}/{len(active)})")

    if not all_pts:
        raise ThickenError("Could not generate the thickened shape.")
    MP = np.concatenate(all_pts)
    MF = np.concatenate(all_tris).astype(np.int64)

    prog(0.72, "Merging meshes...")
    MP, MF = _weld(MP, MF, tol=v * 1e-4)
    log.append(f"SDF mesh: {len(MF):,} triangles")

    # --- orient outward (decided on back-surface triangles) ---
    MF = _orient_outward(MP, MF, V, Fd)

    if mode == MODE_BOTH:
        out = trimesh.Trimesh(MP, MF, process=False)
        out = _drop_small_shells(out, log)
        return _finish(out, v, warns, log, t0, 0, prog)

    # --- clip away the part near the design surface ---
    prog(0.78, "Stitching to the design surface...")
    q, _, _ = igl.point_mesh_squared_distance(MP, V, Fd)
    q = np.sqrt(q)
    d_loops = _boundary_loops(design_faces, V)

    # Clip depth tau: if clipped loops merge in thin areas, retry with a shallower depth
    attempt = None
    for k_tau in (2.0, 1.5, 1.0):
        tau = min(k_tau * v, thickness / 4.0)
        CP, CF = _clip_mesh(MP, MF, q, tau)
        CP, CF = _weld(CP, CF, tol=v * 1e-5)
        if len(CF) == 0:
            continue
        back = trimesh.Trimesh(CP, CF, process=False)
        back = _drop_small_shells(back, [])
        CP, CF = np.asarray(back.vertices), np.asarray(back.faces)
        if DECIMATE > 0:   # thin out the generated back side only; boundary and topology are kept
            pm = pv.PolyData(CP, np.hstack([np.full((len(CF), 1), 3), CF]).ravel())
            pm = pm.decimate_pro(DECIMATE, preserve_topology=True, boundary_vertex_deletion=False, feature_angle=30.0, splitting=False)
            CP = np.asarray(pm.points, dtype=np.float64); CF = pm.faces.reshape(-1, 4)[:, 1:].astype(np.int64)
            CP, CF = _weld(CP, CF, tol=v * 1e-5)
        c_loops = _boundary_loops(CF, CP)
        matched, fracs = _match_loops(V, d_loops, CP, c_loops, return_frac=True)
        ok = all(any(m_ == di and f_ > 0.9 for m_, f_ in zip(matched, fracs))
                 for di in range(len(d_loops)))
        attempt = (tau, CP, CF, c_loops, matched)
        if ok:
            break
        log.append(f"Edge loops merged at clip depth {tau:.2f} mm; retrying")
    if attempt is None:
        raise ThickenError("Could not generate the back surface (the thickness may be too small).")
    tau, CP, CF, c_loops, matched = attempt
    log.append(f"Clip depth: {tau:.2f} mm")
    log.append(f"Design boundary loops: {len(d_loops)} / clipped loops: {len(c_loops)}")

    nV = len(V)
    strips = []
    extra_caps = []
    for ci, di in enumerate(matched):
        if di < 0:
            extra_caps.append(ci)
    used_d = {}
    for ci, di in enumerate(matched):
        if di >= 0:
            used_d.setdefault(di, []).append(ci)
    for di, loop in enumerate(d_loops):
        cis = used_d.get(di, [])
        if len(cis) == 0:
            raise ThickenError(
                f"Could not create the edge wall for boundary loop {di + 1}. "
                "Use a finer voxel size (High quality) or review the thickness.")
        if len(cis) > 1:
            # several candidates: use the longest one and cap the others separately
            cis.sort(key=lambda c: -len(c_loops[c]))
            extra_caps.extend(cis[1:])
            warns.append(f"The edge wall of boundary loop {di + 1} was split and has been repaired.")
        strip = _zip_loops(V, loop, CP, c_loops[cis[0]])
        strips.append(_strip_index(strip, nV))

    caps = []
    for ci in extra_caps:
        caps.append(_fan_cap(c_loops[ci]) + nV)
    if extra_caps:
        warns.append(f"{len(extra_caps)} clipped opening(s) not touching the design surface were "
                     "capped flat (probably locally very thin material).")

    allP = np.vstack([V, CP])
    parts = [design_faces, CF + nV] + strips + caps
    allF = np.vstack(parts)
    out = trimesh.Trimesh(allP, allF, process=False)
    return _finish(out, v, warns, log, t0, len(design_faces), prog)


def _strip_index(strip: np.ndarray, nV: int) -> np.ndarray:
    """Indices in a strip: >= 0 is a design-surface vertex, negative is -(clipped vertex + 1)."""
    out = strip.copy()
    neg = strip < 0
    out[neg] = (-strip[neg] - 1) + nV
    return out


def _stl_safe(out: trimesh.Trimesh, n_design: int):
    """
    STL stores coordinates as float32. Apply the same rounding in advance and remove triangles
    that collapse or cancel each other because of it, so the saved file is still watertight.
    """
    P = np.asarray(out.vertices, dtype=np.float32).astype(np.float64)
    F = np.asarray(out.faces, dtype=np.int64)
    is_design = np.zeros(len(F), bool)
    is_design[:n_design] = True
    _, idx, inv = np.unique(P, axis=0, return_index=True, return_inverse=True)
    F = inv.ravel()[F]
    P = P[idx]
    removed = 0
    for _ in range(5):
        ok = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])
        key = np.sort(F, axis=1)
        _, inv2, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
        dup = cnt[inv2.ravel()] > 1
        # faces sharing the same three vertices cancel each other out: remove both
        keep = ok & ~dup
        if keep.all():
            break
        removed += int((~keep).sum())
        F, is_design = F[keep], is_design[keep]
    m = trimesh.Trimesh(P, F, process=False)
    m.remove_unreferenced_vertices()
    return m, int(is_design.sum()), removed


def _finish(out, v, warns, log, t0, n_design, prog):
    prog(0.92, "Validating result...")
    out.remove_unreferenced_vertices()
    out, n_design2, removed = _stl_safe(out, n_design)
    if removed:
        log.append(f"Removed {removed} tiny triangle(s) that collapse at STL precision (float32)")
    if n_design2 != n_design:
        warns.append("Some design-surface triangles collapsed at STL precision and were removed.")
    n_design = n_design2
    wt = bool(out.is_watertight)
    wc = bool(out.is_winding_consistent)
    vol = float(out.volume) if wt else float("nan")
    if wt and vol < 0:
        out.invert()
        vol = -vol
    if not wt:
        warns.append("The output mesh is not fully closed (check it before 3D printing).")
    if not wc:
        warns.append("The output mesh has inconsistent face orientation.")
    log.append(f"Output: {len(out.faces):,} triangles / watertight: {'OK' if wt else 'NG'}"
               + (f" / volume: {vol / 1000:,.1f} cm³" if wt else ""))
    log.append(f"Elapsed: {time.time() - t0:.1f} s")
    prog(1.0, "Done")
    return ThickenResult(mesh=out, voxel=v, watertight=wt, volume=vol, warnings=warns,
                         log=log, design_face_count=n_design)


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def _weld(P, F, tol):
    key = np.round(P / tol).astype(np.int64)
    _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    P2 = P[idx]
    F2 = inv[F]
    ok = (F2[:, 0] != F2[:, 1]) & (F2[:, 1] != F2[:, 2]) & (F2[:, 0] != F2[:, 2])
    F2 = F2[ok]
    # remove duplicate faces
    _, first = np.unique(np.sort(F2, axis=1), axis=0, return_index=True)
    F2 = F2[np.sort(first)]
    used = np.unique(F2)
    remap = -np.ones(len(P2), np.int64)
    remap[used] = np.arange(len(used))
    return P2[used], remap[F2]


def _orient_outward(MP, MF, V, Fd):
    tri = MP[MF]
    cen = tri.mean(1)
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    # decide using triangles far from the design surface (the back surface)
    d2, _, C = igl.point_mesh_squared_distance(cen, V, Fd)
    far = d2 > np.percentile(d2, 70)
    away = cen[far] - C[far]
    score = np.einsum("ij,ij->i", nrm[far], away)
    if np.sum(score > 0) < np.sum(score < 0):
        MF = MF[:, ::-1].copy()
    return MF


def _clip_mesh(P, F, q, tau):
    """Keep only the part where the scalar q >= tau (cut exactly by linear interpolation)."""
    inside = q[F] >= tau
    cnt = inside.sum(1)
    keepF = [F[cnt == 3]]
    newP = []
    edge_ids: dict[tuple[int, int], int] = {}
    base = len(P)

    def ev(a, b):
        k = (a, b) if a < b else (b, a)
        if k in edge_ids:
            return edge_ids[k]
        ta = (tau - q[a]) / (q[b] - q[a])
        newP.append(P[a] + ta * (P[b] - P[a]))
        edge_ids[k] = base + len(newP) - 1
        return edge_ids[k]

    out = []
    for f, ins in zip(F[(cnt == 1) | (cnt == 2)], inside[(cnt == 1) | (cnt == 2)]):
        # rotate while keeping the winding, to normalize the pattern
        k = int(ins.sum())
        if k == 1:
            r = int(np.argmax(ins))
            a, b, c = f[r], f[(r + 1) % 3], f[(r + 2) % 3]
            out.append((a, ev(a, b), ev(a, c)))
        else:
            r = int(np.argmin(ins))
            a, b, c = f[r], f[(r + 1) % 3], f[(r + 2) % 3]  # a is outside
            ab, ac = ev(a, b), ev(a, c)
            out.append((ab, b, c))
            out.append((ab, c, ac))
    if out:
        keepF.append(np.array(out, dtype=np.int64))
    P2 = np.vstack([P, np.array(newP)]) if newP else P
    F2 = np.vstack(keepF) if keepF else np.zeros((0, 3), np.int64)
    used = np.unique(F2)
    remap = -np.ones(len(P2), np.int64)
    remap[used] = np.arange(len(used))
    return P2[used], remap[F2]


def _drop_small_shells(m: trimesh.Trimesh, log):
    labels = _face_components(m)
    n = labels.max() + 1
    if n <= 1:
        return m
    cnt = np.bincount(labels, minlength=n)
    keep = cnt >= max(50, 0.002 * len(m.faces))
    if keep.all():
        return m
    dropped = int((~keep).sum())
    log.append(f"Removed {dropped} tiny isolated piece(s)")
    m2 = m.copy()
    m2.update_faces(keep[labels])
    m2.remove_unreferenced_vertices()
    return m2


def _match_loops(V, d_loops, CP, c_loops, return_frac=False):
    """Clipped loop -> index of the closest design boundary loop (-1 if too far)."""
    if not d_loops:
        return ([-1] * len(c_loops), [0.0] * len(c_loops)) if return_frac else [-1] * len(c_loops)
    seg_pts, seg_id = [], []
    for i, lp in enumerate(d_loops):
        a = V[lp]
        b = V[np.roll(lp, -1)]
        for s in np.linspace(0, 1, 5, endpoint=False):
            seg_pts.append(a + s * (b - a))
            seg_id.append(np.full(len(lp), i))
    tree = cKDTree(np.concatenate(seg_pts))
    ids = np.concatenate(seg_id)
    res, fr = [], []
    for cl in c_loops:
        d, j = tree.query(CP[cl])
        lab = np.bincount(ids[j], minlength=len(d_loops))
        best = int(np.argmax(lab))
        frac = lab[best] / len(cl)
        res.append(best if frac > 0.5 else -1)
        fr.append(frac)
    return (res, fr) if return_frac else res


def _project_param(V, loop, pts):
    """Project pts onto the closed directed polyline `loop` and return arc-length parameters."""
    A = V[loop]
    B = V[np.roll(loop, -1)]
    seg = B - A
    L = np.linalg.norm(seg, axis=1)
    cum = np.concatenate([[0.0], np.cumsum(L)])
    total = cum[-1]
    # narrow down candidate segments with a KD-tree
    nsub = 8
    sp = np.concatenate([A + (k / nsub) * seg for k in range(nsub)])
    sid = np.tile(np.arange(len(A)), nsub)
    tree = cKDTree(sp)
    k = min(12, len(sp))
    _, idx = tree.query(pts, k=k)
    if k == 1:
        idx = idx[:, None]
    best_d = np.full(len(pts), np.inf)
    best_u = np.zeros(len(pts))
    for j in range(idx.shape[1]):
        s = sid[idx[:, j]]
        a = A[s]
        ab = seg[s]
        den = np.einsum("ij,ij->i", ab, ab)
        den[den == 0] = 1
        tt = np.clip(np.einsum("ij,ij->i", pts - a, ab) / den, 0, 1)
        d = np.linalg.norm(pts - (a + tt[:, None] * ab), axis=1)
        better = d < best_d
        best_d[better] = d[better]
        best_u[better] = cum[s[better]] + tt[better] * L[s[better]]
    return best_u, cum[:-1], total


def _zip_loops(V, dloop, CP, cloop):
    """
    Join a directed design boundary loop and a directed clipped loop with a strip of triangles.
    Returned indices: design vertices are >= 0, clipped vertices are -(idx + 1).
    """
    uc, ua, total = _project_param(V, dloop, CP[cloop])
    # with correct orientation, the clipped loop runs opposite to the design loop
    du = np.diff(np.concatenate([uc, uc[:1]]))
    du = (du + total / 2) % total - total / 2
    if np.sum(du) > 0:
        # unexpected orientation: accept it anyway and flip
        cloop = cloop[::-1]
        uc = uc[::-1]
        flipped = True
    else:
        flipped = False
    # reverse so that it runs in the same direction as the design loop
    c = cloop[::-1]
    u = uc[::-1]
    # start at the point closest to u = 0
    centered = (u + total / 2) % total - total / 2
    s0 = int(np.argmin(np.abs(centered)))
    c = np.roll(c, -s0)
    u = np.roll(u, -s0)
    u = u.copy()
    u[0] = (u[0] + total / 2) % total - total / 2
    for i in range(1, len(u)):
        while u[i] < u[i - 1] - total / 2:
            u[i] += total
        while u[i] > u[i - 1] + total / 2:
            u[i] -= total
    # make monotonic (small backward steps snap to the previous value)
    u = np.maximum.accumulate(u)

    n, m = len(dloop), len(c)
    ua_ext = np.concatenate([ua, [total]])
    u_ext = np.concatenate([u, [u[0] + total]])
    tris = []
    i = k = 0
    while i < n or k < m:
        ai, ai1 = dloop[i % n], dloop[(i + 1) % n]
        ck, ck1 = c[k % m], c[(k + 1) % m]
        if k >= m or (i < n and ua_ext[i + 1] <= u_ext[k + 1]):
            tris.append((ai1, ai, -(ck + 1)))
            i += 1
        else:
            tris.append((-(ck + 1), -(ck1 + 1), ai))
            k += 1
    tris = np.array(tris, dtype=np.int64)
    if flipped:
        tris = tris[:, ::-1]
    return tris


def _fan_cap(loop):
    """Cap a clipped loop with a simple triangle fan (repair only)."""
    tris = []
    for i in range(1, len(loop) - 1):
        tris.append((loop[0], loop[i + 1], loop[i]))
    return np.array(tris, dtype=np.int64).reshape(-1, 3)


def save_stl(mesh: trimesh.Trimesh, path: str):
    mesh.export(path, file_type="stl")
