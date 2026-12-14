# Experiment 03: GT3 hood again, quad cage → SubD → NURBS (+ feature curves, + 3 mm)

> [!NOTE]
> **Result: the best so far, but still not finished CAD.** The hood is now a smooth, sewn **NURBS surface** (1,217 B-spline faces)
> that follows the game mesh closely. It is also a **SubD cage** that SolidCraft's Forms workspace accepts. What still fails:
> a clean CAD **solid**. The 3 mm STEP solid is closed and valid, but its inner surface crosses itself where the vent lips curl and at the
> rib steps. The printable STL is clean apart from a few small spots.

| Game mesh → quad cage (red = creased character lines) |
|---|
| ![](images/01_cage_layout.png) |

| Reflection (zebra) test: game mesh vs SubD surface | NURBS patch layout |
|---|---|
| ![](images/02_zebra_game_vs_subd.png) | ![](images/03_nurbs_patches.png) |

## What was different this time

Experiments 01 and 02 both tried to **lay new patches or quads over** the game mesh: fitted B-spline patches (01), automatic
quad remeshing (02, and earlier tries on this hood). Both fought the mesh's coarse triangles and produced wobbly edges, folds or
direction-blind quads.

This time we **recovered the model's own quads**, following a suggestion from a CAD reviewer: the game mesh was modelled in quads and then
split into triangles, and every quad still shows as two triangles sharing a diagonal (the "bisect" line). Deleting those diagonals gives
back the original edge flow: the rings round the vent lips, the rib lines and the scoop. A **low** number of quads matters, because the
quad cage then becomes a SubD surface, and SubD turns into NURBS one patch per quad. This is the same route as quad mesh → Form → NURBS in
Fusion or Rhino, and SolidCraft has it too (Surface › Forms › **Import Blender Forms**).

Two other new pieces came out of the same discussion:
- **Feature-curve extraction** (`scripts/curves/extract_curves.py`): character lines found from the bend angle between faces, exported as
  STEP B-spline curves. Building surfaces is easier once these curves exist.
- **SDF thickening** (from experiment 02), used here both for the printable STL and to set the wall thickness of the CAD solid.

## Pipeline

All scripts are in [`scripts/`](scripts/). They were run in a scratch workspace, so some paths are hard-coded: point them at your own folders.

**1. Untessellate** (`cage/s1_match.py`). Every interior edge between two triangles is a candidate diagonal. It is scored by how much the
pair looks like one quad cut along that edge: the edge is the longest of both triangles, the pair is flat, the corners are near
square, and the quad is convex. Then a **maximum-weight matching** pairs the triangles. Result: **1,233 quads + 92 triangles** from 2,558
triangles. Blender's greedy *Tris to Quads* (`cage/s1_quads.py`) left noticeably more triangles in the wrong places.

**2. Remove the badge recess** (`cage/s1b_badge.py`). The emblem pocket is undercut, which folds any surface built through it. Its walls
and floor are deleted, and the opening is closed with a symmetric 8 × 8 quad grid fill.

**3. Creases** (`cage/s1c_creases.py`). Edges on the sharp lines found by the curve extractor get crease = 1. So do the top and bottom of
each rib step; creasing every edge inside the step strip did not help. The outline's real corners get a vertex crease. Result: 214 creased edges, 6 corners.

**4. All quads** (`cage/s1d_quadify.py`). SolidCraft's Forms import only accepts an **all-quad** cage. Each leftover triangle is "walked"
through the quad strip toward a partner: the triangle plus the next quad form a pentagon, which is split again so the triangle moves one
face on. When two triangles meet, they join into a quad. This is done on the left half and mirrored; the last odd triangle meets its mirror
twin on the centre line. Creased edges are never crossed. Result: **1,217 quads, 0 triangles, exactly symmetric.**

**5. Evaluate the SubD surface** (`cage/cc.py`, `cage/ccpoly.py`, `cage/s2_fit.py` with `NOFIT=1`). This is our own Catmull-Clark
evaluator, with creases, smooth boundaries, vertex corners and limit positions. It matches Blender's subdivision of the same cage to within
0.15 mm.

**6. Blender file for SolidCraft** (`cad/s5_blend.py`): the cage as one mesh object, with a Subdivision modifier (Catmull-Clark,
boundary smooth = All, creases on), `crease_edge` and `crease_vert` attributes, and the scene in millimetres. Checked with
[`tools/blendcheck`](tools/blendcheck/), a standalone copy of SolidCraft's own `.blend` reader.

**7. NURBS** (`cad/s3_nurbs.py`). For each cage quad, a 9 × 9 grid of exact limit points is interpolated by a bicubic B-spline face with
uniform parameters. Neighbours share their boundary points, so their edges coincide exactly. The faces are sewn into one sheet.

**8. 3 mm solid** (`cad/s7_solid.py`). The outer faces are the sheet. The inner faces are the same grids moved along the surface normal by
the wall thickness that the SDF solid measures there (smoothed, never more than 3 mm). Ruled walls close the open edges. Everything is B-spline,
with no offset surfaces.

**9. Curves** (`cad/s6_curves_step.py`). SolidCraft's STEP import reads solids and surfaces but **not loose curves** (a curves-only
file shows "no solid"). So the character lines are also written as 1 mm tube solids next to the surface.

## Results

| Output | Numbers |
|---|---|
| SubD cage ([`output/GT3_hood_SubD_cage.blend`](output/GT3_hood_SubD_cage.blend)) | 1,217 quads, 1,314 points, 214 creased edges, 6 corner vertices; accepted by SolidCraft's reader as one Form |
| SubD surface vs game mesh | surface → mesh: median 0.06, p95 0.28, p99 0.44, **max 1.2 mm**; mesh → surface: max 0.96 mm; no self-intersections ([`qa/`](qa/)) |
| NURBS surface ([`output/GT3_hood_NURBS_surface.step`](output/GT3_hood_NURBS_surface.step)) | 1,217 B-spline faces, one sewn sheet (tolerance 0.01 mm, the only free edges are the outline and the vents), valid; vs mesh: median 0.06, p99 0.45, max 1.2 mm; vs the exact SubD surface: p99 0.03, max 0.32 mm |
| Feature curves ([`output/GT3_hood_curves_wires_only.step`](output/GT3_hood_curves_wires_only.step)) | 27 B-spline curves (outline, vent openings, lip edges, ribs); within 1.3 mm of the surface. The tube version (24 tubes + surface) is in the release files |
| 3 mm CAD solid (release files) | 1 solid, 2,630 B-spline faces, closed and valid in OpenCASCADE, 3,869 cm³. **Inner surface self-intersects** at the vent lips and rib steps |
| 3 mm print STL (release files) | closed, outer surface exact, back depth median 2.96 / max 3.23 mm, 3,880 cm³; 694 intersecting triangle pairs in a few small spots at the front edge and the scoop sides |

The badge recess is gone (filled smooth). The surface is a smooth version of the game mesh, so detail smaller than the game's triangles
(30–40 mm) can't come back.

![](images/04_feature_curves_hood.png)

The curve extractor run on the Miura front clam from experiment 02 (soft lines are switched off there; on its coarser mesh they were
facet noise):

![](images/05_feature_curves_miura_front_clam.png)

## What worked

- **Untessellating instead of remeshing.** The recovered quads already follow the design. Global matching beat greedy pairing.
- **Not fitting.** The cage points are the mesh's own vertices. Every attempt to move them so the surface hugs the mesh more closely
  (least squares, shrink compensation) made ripples and folds at the thin rib steps. The unfitted surface was the cleanest by far.
- **Crease lines from the curve extractor**, not from a plain angle threshold, which left a tooth wherever a single edge got creased on its own.
- **Uniform parameters for the B-spline interpolation.** With chord-length parameters, neighbouring faces did not meet (gaps up to 0.15 mm);
  with uniform ones they meet exactly.
- **Checking with SolidCraft's own reader code.** It caught the all-quad requirement before anyone had to try the file.

## What has not worked (yet)

- **A clean CAD solid.** OpenCASCADE's "simple" thicken makes offset surfaces that OpenCASCADE itself then fails to read back. Its trimmed
  ("join") thicken crashed. Our B-spline solid is closed, but its inner surface self-intersects where the surface curls tighter than 3 mm.
  SolidCraft's own Surface Thicken on the imported Form or surface is worth trying next.
- **Tiny defects in the SubD surface:** a small swirl at one end of each vent lip; slightly skewed patch lines where triangles were walked;
  0.16 % of surface points face the wrong way near the front edge (the section there still matches the mesh).
- **The curve extractor on coarse meshes:** soft lines (3–6° bends) turn into facet noise on low-poly parts such as the Miura.
- **Earlier tries on this hood, before this experiment:** automatic quad remeshing at several densities (dents where creases end, too dense, quads
  not aligned with the part), and a hand-laid cage of 194 quads (too coarse: its surface lost the details).

## Use it in SolidCraft

1. Surface › Forms › **Import Blender Forms**, and pick `output/GT3_hood_SubD_cage.blend`. You get one Form you can edit.
2. Finish the Form to get CAD surfaces, then try **Surface Thicken** for a solid.
3. Or open `output/GT3_hood_NURBS_surface.step` directly as a surface body.

## Files

```
03-porsche-911-gt3-hood-subd-to-nurbs/
├── README.md
├── input/hood_skin_clean.obj       the game hood after removing its fake edge thickness, mm
├── output/
│   ├── GT3_hood_SubD_cage.blend    SolidCraft-ready SubD cage
│   ├── GT3_hood_SubD_cage.json     same cage: points, quads, creases, corners
│   ├── GT3_hood_NURBS_surface.step NURBS sheet, 1,217 faces
│   └── GT3_hood_curves_wires_only.step
├── qa/                             surface and print-solid checks
├── images/
├── scripts/
│   ├── cage/    untessellate, badge fill, creases, all-quad walk, SubD evaluator
│   ├── cad/     NURBS sheet, .blend export, curves STEP, 3 mm solid (+ the failed OCC thickens)
│   ├── curves/  feature-curve extractor and renderer
│   ├── checks/  deviation, folds, self-intersection, STEP read-back
│   └── render/  zebra and close-up renders (render.py drives zr.c: gcc -O3 -o zr zr.c -lm)
└── tools/blendcheck/                SolidCraft's .blend reader as a standalone checker (Rust)
```

Requirements: Python 3.11+, `numpy scipy trimesh networkx matplotlib opencv-python`, Blender's `bpy` module, `cadquery-ocp` (OCP), and
Rust/cargo for `blendcheck`.
