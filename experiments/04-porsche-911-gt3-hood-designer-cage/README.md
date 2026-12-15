# Experiment 04: GT3 hood, a low-count "designer" cage (126 quads → 126 NURBS patches)

> [!NOTE]
> **Result: the cleanest so far, and the first usable CAD solid.** The hood is now **126 big NURBS patches** whose edges run from
> boundary to boundary along the hood's real design lines. Experiment 03 had 1,217 small patches whose edges wandered and ended at random.
> Thickening the *cage* (not the surface) gives a closed 3 mm **SubD solid**: 322 B-spline faces, valid, and it survives a
> Boolean split. OpenCASCADE's checker still flags 9 faces where the rib meets the rear edge; everywhere else the wall is clean.
> The printable STL is clean too.

> [!WARNING]
> **Superseded by [experiment 05](../05-porsche-911-gt3-hood-clean-grid/).** A reviewer found a pinched vent corner here. Experiment 05
> lists six layout mistakes in this experiment: poles on the lip crease, squeezed lines, crease targets on the wrong edges, a rib target that
> was too high, a false ridge in the flat zone, and points sliding during the fit.

![](images/01_cage_and_nurbs.png)

## Why this experiment

Feedback from a CAD reviewer on experiment 03's NURBS export:
- The conversion looked rough: patch edges ending at random points, and many small patches. Both cause trouble when you thicken.
- Ideally the patch layout is simple: a plain grid, with a doubled line where there is a character line.
- The quad cage doesn't need to be high-res. Lower is better for converting to a Form or NURBS surface, with high res only where it's needed.

So the goal was **fewer, bigger patches, laid out like a designer would**.

## What was different this time

Experiment 03 kept the game model's own topology, so it kept its flaws: poles, diamonds, and lines that stop halfway. This time
the cage is **drawn from the design**:

1. **First we tried simplifying the recovered cage** by removing whole quad strips (polychord collapse, `scripts/tried/`). It stalled at
   516 quads, and the result was still full of poles ([image](images/06_tried_strip_collapse.png)). Dropped.
2. **Instead: a structured grid along the design lines** ([top view](images/07_grid_top_view.png)), with lines placed as follows:
   - **Front-to-back lines:** the centre line; one line between the centre and the rib; the rib as two lines, its **ridge** (peak) and its **foot** (the bottom
     of its steep face toward the centre), which continue forward as the **top and bottom of the scoop's inner wall**; two lines across the
     vent; the scoop's **outer wall top and bottom**, continuing back as the soft line along the fender edge; and the outline.
   - **Side-to-side lines:** the rear outline, three blended lines (one ends exactly where the rib ends), the **scoop front**, the **vent rear and front edges**,
     and the front outline.
3. **Vents are holes cut out of the grid.** Each is closed by one ring of quads that is the lip: its outer loop sits on the lip-top
   line and its inner loop on the real vent edge. The ring corners are the only irregular vertices (valence 5, 8 in total).
4. **Creases come with a target line.** Each creased line knows which extracted feature curve it belongs to: ridge, foot, wall top,
   wall bottom, outer wall top or bottom, or lip. The fit pulls it onto that curve only. With an untagged "nearest sharp line"
   target, both rib lines were pulled onto the same curve and the rib disappeared.
5. **The cage is fitted**, unlike in experiment 03. A coarse cage cannot just reuse mesh vertices, so `fit/fit_cage.py` runs 12 rounds of closest-point fitting:
   - point-to-plane distances in both directions (surface → mesh and mesh → surface);
   - the surface boundary pulled onto the mesh outline;
   - creased lines pulled onto their tagged curves;
   - the rear corners pinned;
   - a little fairness;
   - exact left/right symmetry after every round.

## Results

| | Experiment 03 | **Experiment 04** |
|---|---|---|
| Cage / NURBS patches | 1,217 / 1,217 | **126 / 126** |
| Patch edges | follow the game mesh's triangles, many end mid-surface | **boundary to boundary along design lines** |
| Surface → mesh (median / p99 / max) | 0.06 / 0.44 / 1.2 mm | 0.14 / 1.21 / 2.47 mm |
| Mesh → surface (p99 / max) | 0.41 / 0.96 mm | 0.74 / 2.27 mm |
| STEP surface size | 20 MB | **5.2 MB** |
| 3 mm print STL: intersecting triangle pairs | 694 | **8** |
| 3 mm CAD solid | offset surfaces self-intersect at lips and ribs | **closed SubD solid, 322 B-spline faces, 9 flagged faces** |

- The **SubD cage** ([`output/GT3_hood_v4_SubD_cage.blend`](output/GT3_hood_v4_SubD_cage.blend)) is accepted by SolidCraft's reader as one Form (126 quads,
  34 edge creases, 2 corner vertices). Blender's subdivision of it matches our evaluator to within 0.04 mm.
- The **NURBS sheet** ([`output/GT3_hood_v4_NURBS_surface.step`](output/GT3_hood_v4_NURBS_surface.step)) is 126 bicubic B-spline faces, each interpolating a 17 × 17 grid
  of exact limit points. They are sewn at 0.01 mm, and the only free edges are the outline and the vents (70 cage edges). It stays within 0.07 mm of the exact SubD surface.
- **3 mm CAD solid** ([`output/GT3_hood_v4_3mm_SubD_cage.blend`](output/GT3_hood_v4_3mm_SubD_cage.blend) as a Form; [`output/GT3_hood_v4_3mm_solid.step`](output/GT3_hood_v4_3mm_solid.step) as a STEP solid).
  It is made by **thickening the cage**, like SolidCraft's Form › Thicken with sharp rims (`scripts/cad/thick_cage.py`):
  - copy the 126-quad cage and fit the copy to the back side of the SDF solid (an exact 3 mm offset);
  - flip the copy and join the two skins with one ring of rim quads, all rim edges sharp;
  - the result is a closed cage of 322 quads.

  As NURBS it becomes one closed shell of **322 B-spline faces → a valid solid**, 3,861 cm³, wall median 2.93 mm (p5 2.62, thickest 4.9 mm at
  corners). It reads back valid from STEP and **survives a Boolean split in half**. OpenCASCADE's self-interference check flags **9
  faces**, all where the rib reaches the rear edge. The sections ([image](images/08_3mm_solid_sections.png)) show two clean skins there.
  Offsetting the *surface* instead was much worse: 111 flagged faces (our B-spline offset) or 72 faces plus invalid after read-back
  (OpenCASCADE's simple offset), and OpenCASCADE's trimmed offset crashed again.
- **3 mm print STL** (release file `GT3_hood_v4_3mm_print.stl`, 37 MB): SDF thickening, closed, outer surface exact, back depth median 2.96 / max 3.39 mm, only 8 intersecting
  triangle pairs.

The surface lies a little further from the mesh than in 03 (median 0.14 vs 0.06 mm), because 126 patches can't follow every facet of the game
mesh. That is the point: those facets are game-mesh noise, not design. Look at the deviation map ([image](images/03_deviation.png)): the
larger errors (1.5–2.5 mm) sit at the rear inner corner of each vent, where the scoop wall, the vent edge and the floor meet in a tight
corner.

| Deviation map | Rib and wall sections (black = mesh, red = new surface) |
|---|---|
| ![](images/03_deviation.png) | ![](images/04_rib_and_wall_sections.png) |

![](images/08_3mm_solid_sections.png)

## What worked

- **Laying the cage on the design lines,** not on the mesh's topology. The patch layout is now what a designer would draw.
- **Two lines per step or ridge, each tied to its own curve.** The rib is a ridge with a steep face toward the centre, so its two
  lines are the peak and the foot. The scoop walls are steps, so their two lines are the top and the bottom.
- **A grid line ending where a feature ends.** One side-to-side line passes through the end of the rib, so the rib's crease stops at a vertex.
- **Holes as removed grid cells, closed with one lip ring.** This keeps the grid regular; the only poles are at the ring corners.
- **Pinning the corners.** Without it the fit slid the rear corners 50 mm along the outline.
- **Fewer, cleaner patches thicken better.** The SDF print solid went from 694 intersecting triangle pairs to 8.
- **Thicken the cage, not the surface.** Fitting a copy of the coarse cage to the exact 3 mm back side and stitching the rims gives a closed
  SubD solid. Its inner skin is as smooth as the outer one, so it doesn't fold at creases the way offset surfaces do (9 flagged faces vs 72–111).

## What has not worked (yet)

- **A fully clean CAD solid:** 9 faces are still flagged where the rib meets the rear edge. Making the inner skin crease-free made it
  worse; giving the rib's inner points one shared offset only went from 9 to 7. Next: shape the inner cage at the rib end by hand, or
  let the rib fade out before the edge.
- **Adaptive refinement didn't pay.** Adding whole edge loops where the error was largest (`scripts/tried/refine.py`) took the cage from 126 to 304 quads
  but only moved p99 from 1.40 to 1.27 mm. The remaining error is at vent corners, where another loop doesn't help.
- **The grid is hand-designed for this part.** The lines were placed from this hood's feature curves. Doing that automatically for any
  panel is the next step.
- **Small artefacts:** a slight twist where the rib crease ends, and the rear inner vent corners (up to 2.5 mm off).

## Use it in SolidCraft

1. Surface › Forms › **Import Blender Forms**, and pick `output/GT3_hood_v4_SubD_cage.blend`. You can edit 160 points instead of 1,314.
2. Finish the Form, then try **Surface Thicken**, or use the Form editor's **Thicken** (sharp rims), which is the same idea as our solid.
   Or import `output/GT3_hood_v4_3mm_SubD_cage.blend` directly: it is the already-thickened, closed cage.
3. Or open `output/GT3_hood_v4_NURBS_surface.step` directly as a surface body.

## Pipeline (scripts)

```
scripts/
├── layout/   extract_outline.py → build_grid.py (design lines in top view, grid crossings)
│             → build_cage.py (mirror, vent holes, lip rings, lift onto the hood) → set_creases.py (creases + target-line tags)
├── fit/      fit_cage.py (closest-point SubD fitting), cc.py / ccpoly.py (Catmull-Clark with creases, limit positions)
├── cad/      s3_nurbs.py (126 B-spline faces, sewn), s5_blend.py (SolidCraft/Blender cage), s7_solid.py (B-spline 3 mm solid),
│             thick_cage.py + mk_solid.py (closed 3 mm SubD solid), s4_thick.py / s4b_join.py (OpenCASCADE thickens),
│             readback.py / depth_check.py / bop_check.py / bop_where.py / bool_test.py (checks)
├── render/   cage-and-patches renders, deviation map, sections, zebra close-ups
└── tried/    strips.py + collapse.py (strip collapse), refine.py (adaptive loop insertion)
```

Run order: `extract_outline.py`, `build_grid.py`, `build_cage.py`, `set_creases.py cage_grid0.json cage_grid.json`,
`fit_cage.py cage_grid.json fit_gt.json`, then `KN=5 CAGEJSON=fit_gt.json STRIDE=2 python s3_nurbs.py`,
`python s5_blend.py fit_gt.json cage.blend`. The fit's target is [`input/target_quads_nobadge.obj`](input/target_quads_nobadge.obj): the game hood with its fake edge thickness removed and the badge recess filled.
The feature curves are in [`input/hood_curves.json`](input/hood_curves.json), from experiment 03's curve extractor.
Some paths are hard-coded to our scratch workspace.

Numbers: [`qa/qa_exp04.json`](qa/qa_exp04.json).
