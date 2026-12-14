# Experiment 1: Porsche 911 GT3 hood (game mesh → NURBS → 3 mm printable solid)

> The wider write-up (what went wrong, the agent skill, the roadmap) is in [OVERVIEW.md](OVERVIEW.md).

> [!WARNING]
> **Result: failed.** The output looks right from a distance and stays close to the mesh, but it is **not clean or valid CAD**.
> An independent CAD review found inconsistent, wobbly edges and pinches around the vents, and SolidCraft's own geometry check fails
> the skin (54 failed tests) and the solid (95 failed tests). Read [Review findings](#review-findings) before using anything here.


**Input:** a 1:1 game mesh of the front hood. It has 3,200 triangles with a median edge of 39 mm; it is one open sheet with two vent openings, and is mirror-symmetric to 0.4 mm.
**Output:** editable CAD made of exact B-spline faces, plus a closed solid with a 3 mm wall for 1:1 printing.

## Results

| | |
|---|---|
| Outer skin | 16 B-spline faces (8 per half, mirrored), trimmed and joined; STEP + IGES. **Fails SolidCraft's geometry check (54 tests)** |
| Accuracy at the mesh vertices | **RMS 0.19 mm**, 96 % within 0.5 mm, max 1.1 mm (SolidCraft's own check agrees to 0.001 mm) |
| Accuracy over the whole mesh surface | **RMS 0.07 mm**, 99.7 % within 0.5 mm |
| Area vs mesh | −0.04 % |
| Printable solid | closed, 26 faces, wall min 2.99 / median 3.03 mm, volume 4.19 L. **Fails SolidCraft's geometry check (95 tests)** |
| STL | watertight, one body, 917,860 triangles |

The largest errors (≈ 1 mm) are on the narrow vent walls and lips, which the mesh describes with only one or two triangles each.

| Source mesh | Reconstructed NURBS |
|---|---|
| ![mesh](images/17a_source_mesh_render.png) | ![nurbs](images/17_final_nurbs_render.png) |

![deviation map](images/14_deviation_final_half.png)
![wall thickness](images/19_wall_thickness.png)
![cross sections](images/21_solid_cross_sections.png)

## Files

| Path | What |
|---|---|
| `input/POR_911GT3_hood.obj` | source game mesh (see the repo's NOTICE.md) |
| `output/porsche_911_gt3_hood_skin.stp` | outer skin, STEP AP214, exported by SolidCraft (**main CAD file**) |
| `output/porsche_911_gt3_hood_skin.igs` | outer skin, IGES 5.3 |
| `output/porsche_911_gt3_hood_skin_pywriter.stp` | outer skin exactly as our Python writer produced it |
| `output/porsche_911_gt3_hood_solid_3mm.stp` / `.igs` | closed 3 mm solid |
| `output/porsche_911_gt3_hood_solid_3mm.stl` | the solid for the slicer (chord 0.02 mm) |
| `solidcraft/porsche_gt3_hood.sc` | SolidCraft working file (reference mesh, outer skin, solid) |
| `experiment_log.md` | the full technical log: every stage, metric, failure and fix |
| `images/` | screenshots and plots from every stage |
| `scripts/` | the complete pipeline, with `README.md` (how to run it) and `AGENTS.md` (lessons for AI agents) |

## How it was done (short version)
1. **Analysed** the mesh: topology, symmetry, coarseness and features (character lines, NACA vents, badge pocket, edge roll).
2. **Trial region**: a Python least-squares B-spline fit beat SolidCraft's native "fit sections + loft" by 10–20×, so the fitting is done in Python.
3. **Curve network** from mesh creases, and a **patch layout** per half: skin, vent floor, wall and lip, badge wall and floor, edge roll.
4. **Fit** penalised least-squares B-spline height fields. The fit uses a zero-slope condition on the centre line (for a seamless mirror), vertex weighting,
   and direction-dependent smoothing along the character lines.
5. **B-rep**: shared edges, exact pcurves, oriented loops, written as STEP. Imported into SolidCraft and checked (all faces spline and exact).
6. **Iterated** on deviation maps and curvature (fairness) maps until both were clean.
7. **3 mm solid**: the inner face fitted to the rolling-ball envelope of the outer skin (never thinner than 3 mm, even under sharp creases),
   plus walls at the outline and vents, written as a closed `MANIFOLD_SOLID_BREP`.

See `experiment_log.md` for the details and `scripts/README.md` to reproduce it.

## Review findings

What we got wrong, found by an independent CAD reviewer and confirmed when we reopened `solidcraft/porsche_gt3_hood.sc`:

- **Inconsistent edges.** Patch boundaries were traced along the mesh's crease edges, so the trimmed edges zig-zag, most visibly around
  the vent openings, the vent lips and the outer edge.
- **Pinches and kinks** where the vent side walls meet the ramp and the opening. The mesh describes these corners with one or two thin
  triangles, and the surfaces copied them instead of modelling a real rounded edge.
- **SolidCraft's geometry check (SMLib) fails both bodies:** for the skin, edges lie up to 0.13 mm off their faces, with smoothness breaks across knots
  and kinked edge curves. Our own Python checker had reported 0 bad edges because it only checked our own data structure.
- **"RMS 0.19 mm" was the wrong measure of success.** It says how close the surfaces are to the mesh, not whether the CAD is clean.

The approach that we think can work instead, not yet proven, is to rebuild from design intent rather than from the triangles:
deliberate smooth feature curves, large surfaces fitted away from features, real fillets, and kernel-computed trims. We'll publish it once
it passes the kernel's check and a close review.

## Limits
- Accuracy relative to the *real car* is bounded by the game mesh (39 mm triangles). Better source data is the only way to beat that.
- 1.41 × 1.45 m is too big for any printer bed: the solid still has to be cut into printable tiles.
- The solid is a plain 3 mm shell; the real hood has an inner frame.
