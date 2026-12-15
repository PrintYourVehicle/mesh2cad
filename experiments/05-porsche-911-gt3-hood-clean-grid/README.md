# Experiment 05: GT3 hood, a clean grid with no poles, and the "flip-flop" step done right

> [!NOTE]
> **Result: the cleanest layout and the first fully clean CAD solid.** The hood is a plain grid of **164 quads with no poles at all**.
> Every line runs edge to edge, and each vent is a set of cells cut out of the grid. Experiment 04 had 8 poles, every one of them on a crease.
> The vent corner the reviewer flagged in experiment 04 is now smooth. The step that reverses direction along the hood (the "flip-flop")
> is one continuous pair of lines. The fit is closer to the game mesh: 99% of points are within 0.81 mm (04: 1.21 mm).
> The 3 mm CAD solid passes OpenCASCADE's self-intersection check with **0 flagged faces** (04: 9).

![](images/01_cage_and_nurbs.png)

## Why this experiment

Experiment 04 got this feedback from a CAD reviewer:
- **"Looking pretty good. Whatever happened here caused issues."** This pointed at the front-outer corner of a vent, where the patch
  edges pinch and the lip crease kinks.
- **"The GT3 RS hood is deceptively difficult because of the flip-flop in the middle of the hood."**

Most modern supercar panels have a flip-flop like this one. On top of that, the experiment 04 layout was drawn badly in several places.
We list each mistake below, with the evidence.

## What was wrong in experiment 04

| # | Mistake | Evidence | Fix in 05 |
|---|---|---|---|
| 1 | **The vent's lip was an inset ring around a hole in the grid.** An inset puts a pole (a point with 5 edges) at every corner of the ring. Here all of them sat on the lip crease, and the crease turned 90° at each pole. | All 8 poles of the cage are on creases. The corner quad the reviewer circled has angles of 24° and 41°. The ring's width varied from 6 mm at the front to 68 mm at the rear, because the same ring had to be both the front lip wall and the scoop floor ramp ([image](images/07_layout_exp04_vs_exp05.png), [corners](images/04_vent_corners_exp04_vs_exp05.png)) | The vent is cut out of a plain grid. The lip, the walls and the flange are doubled grid lines, and the creased lip turns its corners at ordinary 4-edge points. **0 poles** |
| 2 | **Lines were squeezed instead of laid out.** Lines needed only near the scoop ran the full length of the hood, so they bunched together at the vent's outer end and at the rear outer corner. | [top-view grid of exp 04](../04-porsche-911-gt3-hood-designer-cage/images/07_grid_top_view.png): three lines converge at the vent end and at the rear corner | Every line is one of the hood's own design lines, continued edge to edge: the fender line becomes the outer wall top, and the rib becomes the inner wall |
| 3 | **Wall creases were pulled to the wrong curves.** The fit pulled each creased line onto an extracted feature curve, but the "wall top" lines were assigned to curves that are actually at the **bottom** of the wall. | Comparing heights: on the inner wall, curves 15/21 and 17 are both at the bottom, 2 mm apart, and the real top is curve 3. On the outer wall, curve 13 is the bottom. Experiment 04's inner wall comes out too round at z = 2000 ([sections](images/05_flip_flop_sections.png)) | Each crease is assigned to its curve by checking heights: top = curve 3 (the lip U), bottoms = 15/21 and 13 |
| 4 | **The rib's lower edge target was too high.** Between z 1437 and 1659, the foot line's target was the peak line shifted 2.5 mm sideways, so it kept the peak's height. | It sat 1.0 to 2.3 mm above the real foot | The target is dropped onto the mesh |
| 5 | **The two step lines stayed 3 to 5 mm apart through the flat middle** (no step there), which makes a narrow strip that bends the surface. | A false ridge along the step line between z 1660 and 1830 ([curvature map](images/06_flip_zone_curvature.png)). Our first try in 05 had it too | In the flat zone the two lines spread out to a normal cell width, on one support row |
| 6 | **The fit let points slide along their lines**, squeezing cells into slivers. | Quads down to 16° | A term that stops points sliding along their line, while they stay free to move toward the surface |

## The flip-flop, and how to handle it on any panel

Cross sections show what the reviewer meant ([image](images/05_flip_flop_sections.png)). There is a step at x ≈ ±150 mm that runs the
length of the hood:
- At the **rear**, the **outer** side is higher: a 7 mm step down to the centre panel (the rib).
- In the **middle** (z ≈ 1660 to 1830) there is **no step**.
- At the **front**, the **inner** side is higher, by up to 22 mm (the scoop's inner wall).

So the step reverses direction along its length.

How we handle it, and what we'd do on any panel with a feature like this:
1. **Find these features with sections, not just edge detection.** An edge detector finds the rib and the wall as two separate creases with a
   gap between them. Sections show that they are the same line with a step that changes sign.
2. **Model it as one continuous pair of lines from edge to edge.** One line is the step's top edge and one its bottom edge. Which line is higher swaps along the
   way, and the lines don't need to know that. Crease them only where the step exists.
3. **Where the step dies, let the crease fade instead of stopping dead.** Use a semi-sharp crease (sharpness 2: sharp for 2
   subdivision levels, then smooth) on the last segment. SolidCraft and Blender read this from `crease_edge` as value² × 10.
4. **In the flat zone, give the lines room.** Spread the pair to a normal cell width on one support row. A narrow strip in a smooth
   area makes a false ridge.
5. **Check the result with reflections and curvature, not only with distances.** The false ridge was within 1 mm of the mesh and was still clearly wrong.

## The layout rules we used

- **A plain grid, with doubled lines on character lines.** Each wall or step is two lines, one at its top edge and one at its bottom edge, both creased.
  Lines run boundary to boundary.
- **Openings are cells removed from the grid.** Each corner of an opening is then an ordinary point (3 faces, on the opening's edge),
  never a pole on a crease.
- **The row and the column through an opening's corner run straight on past it**, so the lines around the corner cross as a "#".
- **Space the edge points of a rounded opening by its corner radius.** A subdivision boundary rounds a corner by about 0.24 × the
  distance to the next point, so the next points belong about 1.7 × the radius from the corner. Here that is 20 mm at the inner front corner
  (r ≈ 12 mm) and 42 mm at the outer one (r ≈ 27 mm). With even spacing, the fitter pushed the corner points 10 to 17 mm into the lip.
- **Check every crease target by height** (top or bottom of the wall?) before fitting.
- **Hold the layout while fitting.** Points may move toward the surface freely, but not slide along their lines.

## Results

| | Exp 04 | **Exp 05** |
|---|---|---|
| Cage | 126 quads, **8 poles (all on creases)** | **164 quads, 0 poles**, 50 creases (4 semi-sharp) |
| Quads with a corner angle under 40° (fitted cage) | 28 (min 16°) | 18 (min 16°; mostly thin wall strips, where top-view angles are small by nature) |
| Surface → game mesh (p50 / p99 / max) | 0.14 / 1.21 / 2.47 mm | **0.10 / 0.81 / 1.89 mm** |
| Game mesh → surface (p99 / max) | 0.74 / 2.27 mm | **0.66 / 1.89 mm** |
| Our evaluator vs Blender's subdivision | 0.04 mm | 0.07 mm at Blender quality 6 (at the default quality 3, Blender approximates the 8 vent corners, up to 0.94 mm) |
| SolidCraft's Blender reader | accepted | accepted (sheet: 164 quads; 3 mm solid: 402 quads) |
| NURBS sheet | 126 faces, sewn, valid | **164 faces**, sewn at 0.01 mm, valid, 74 free edges = the 74 open edges of the cage, within 0.07 mm of the limit surface |
| 3 mm CAD solid | 322 faces, valid, **9 self-intersecting faces** | 402 faces, valid after STEP read-back, **0 self-intersecting faces**, Boolean half-split valid |
| CAD solid wall thickness (p1 / p5 / p50) | 2.50 / 2.75 / 2.95 mm; thinnest 0.79 mm (inner scoop wall) | 2.42 / 2.68 / 2.95 mm; thinnest 1.04 mm (rear end of the rib) |
| 3 mm print STL | 8 intersecting triangle pairs | 6 intersecting triangle pairs; watertight; outer surface exact; back depth median 2.96, max 3.27 mm |

![](images/04_vent_corners_exp04_vs_exp05.png)

Close-ups of the two front corners of a vent, experiment 04 (left pair) against 05 (right pair). Black lines are patch edges, magenta lines are creases; the "+ cage" panels add the control cage.
In 04, three patch edges meet at one point on the lip crease and the crease kinks. In 05 the crease runs smoothly round both corners.

More images: [top-view layout](images/02_layout_top_view.png), [deviation map](images/03_deviation.png),
[flip-flop sections](images/05_flip_flop_sections.png), [flip-zone curvature](images/06_flip_zone_curvature.png),
[layout 04 vs 05](images/07_layout_exp04_vs_exp05.png), [3 mm solid sections](images/08_3mm_solid_sections.png),
[flip-zone zebra](images/09_flip_zone_zebra.png).

## What worked

- **The plain grid.** It has no poles, the creases turn corners at ordinary points, and every vent corner is clean.
- **Reading the flip-flop with sections**, and treating the rib and the scoop's inner wall as one line pair.
- **Checking crease targets by height.** Two of experiment 04's targets were simply the wrong edges.
- **Holding the layout during the fit.** This was also what made the CAD solid clean. When the inner copy was fitted to the back side without it,
  points on the 6 mm front flange slid 20 to 25 mm and folded the inner skin (18 self-intersections). With the hold there were none.
- **Picking the right back-side target for thickening** ([`scripts/cad/back_skin.py`](scripts/cad/back_skin.py)). Two wrong targets
  first: one thinned the wall toward every opening (down to 1.6 mm), the other left holes along the rib (12 self-intersections).

## What has not worked (yet)

- **The "#" at the vent's front corners.** The wall and the 6 mm front flange each need two lines, so four lines pass within about 8 mm of the corner.
  The surface is smooth, but at the patch level it still reads as busy. Ending a pair of lines with two poles in a flat area would fix it;
  we haven't done that yet.
- **The doubled lines continue across areas that don't need them.** The flange rows cross the centre panel, which is why there are 164 quads rather than ~130.
  It's the price of a grid with no poles.
- **The vent's outer front corner is up to 1.9 mm rounder than the mesh.** One edge point can't follow a 27 mm round, and letting it move
  pushed it into the lip. We hold it and accept the error.
- **In the step zone, the fit is slightly further from the mesh than experiment 04's** (up to 1.06 mm against 0.61 mm at z = 1600). It's smoother
  there (no false ridge), but the game mesh's own facets are no longer followed as closely.
- **The rib's rear end is thin in the CAD solid** (down to 1.04 mm on the 7 mm step). The print STL is a full 3 mm there.
- **The grid is still laid out per part,** from this hood's feature curves. The rules above are general; doing it automatically is next.

## Use it in SolidCraft

- **Surface › Forms › Import Blender Forms** with [`output/GT3_hood_v5_SubD_cage.blend`](output/GT3_hood_v5_SubD_cage.blend). That gives the
  editable 164-quad cage with its creases, including the 4 semi-sharp ones.
- [`output/GT3_hood_v5_3mm_SubD_cage.blend`](output/GT3_hood_v5_3mm_SubD_cage.blend) is the closed 3 mm version as a Form.
- [`output/GT3_hood_v5_NURBS_surface.step`](output/GT3_hood_v5_NURBS_surface.step) is the 164-patch NURBS sheet.
- [`output/GT3_hood_v5_3mm_solid.step`](output/GT3_hood_v5_3mm_solid.step) is the 3 mm CAD solid.
- The print STL is published as a release download (`GT3_hood_v5_3mm_print.stl`, 37 MB).

## Pipeline (scripts)

```
scripts/
├── analysis/ curvature_map.py, sections.py, step_profiles.py, feature_zoom.py (how we found the flip-flop and the wall edges)
├── layout/   extract_outline.py (from exp 04) → build_cage.py (the grid from the design lines; vent cut out; creases with
│             targets and sharpness) → cage_quality.py (poles, poles on creases, corner angles), plot_layout.py
├── fit/      fit5.py (runs fit_cage.py with the right crease targets), fit_cage.py (+ hold term), fit_subd_cage.py (generic
│             fitter with the hold term), cc.py / ccpoly.py (Catmull-Clark with creases, semi-sharp creases, limit positions)
├── cad/      s3_nurbs.py (NURBS sheet), cage_to_blend.py, blendcmp.py (vs Blender), back_skin.py → cage_thicken.py →
│             cage_to_nurbs_step.py --solid (3 mm CAD solid), readback / bop_check / bop_where / bool_test / wall_thick (checks)
├── render/   render_corners.py (the close-ups), step_sections, zebra_flip, curvmap, devmap2, render_pair, mistakes_plot,
│             zr_render.py + zr.c (small software renderer: gcc -O3 -o zr zr.c -lm)
└── tried/    soften_inner.py (softening the inner skin's creases: no effect, or worse)
```

Run from a working folder that holds the two files in [`input/`](input/) plus the `fit/` scripts:
1. `extract_outline.py`
2. `FLIPROW=1 FLIPW=24 RIB_S=2 build_cage.py`, which writes `cage5_0.json`.
3. `TANW=3 python fit5.py cage5_0.json fit.json`. This reproduces p99 0.805 mm exactly.
4. `KN=5 CAGEJSON=fit.json STRIDE=2 SEWTOL=0.01 python s3_nurbs.py`
5. For the solid, thicken the limit surface with the print-ready-thickening skill. Then run `back_skin.py`, `cage_thicken.py fit.json thick.json --back back.obj --mirror-x 0.206359`, and `cage_to_nurbs_step.py thick.json solid.step --level 5 --stride 2 --sew 0.01 --solid`.

Numbers: [`qa/qa_exp05.json`](qa/qa_exp05.json).
