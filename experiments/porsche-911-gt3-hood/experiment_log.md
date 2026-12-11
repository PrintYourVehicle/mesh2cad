# Experiment log: game mesh to editable NURBS CAD (Porsche 911 GT3 hood)

**Goal.** Turn a 1:1 game mesh of a Porsche 911 GT3 front hood (`POR_911GT3_hood.obj`) into editable CAD made of
B-spline/NURBS surfaces. The CAD should be trimmed and joined, follow the mesh closely, and keep the
character lines. It must not just wrap the triangles as faces ("mesh to solid").

**Result.** A joined outer skin of **16 exact B-spline faces** (8 per half, mirrored about X = 0), exported as STEP AP214 and IGES 5.3.
It is also built as a **closed, 3D-printable solid with a 3 mm wall** grown inward: 26 B-spline faces, and the outer skin is unchanged (§10).

| Check | Result |
|---|---|
| Deviation at the mesh vertices (827 on the half; SolidCraft `pointcloud.deviation`) | **RMS 0.191 mm**, 95.9% < 0.5 mm, 99.9% < 1 mm, max 1.10 mm |
| Deviation over the dense mesh surface (109,900 samples, includes the mesh's own facet error) | **RMS 0.073 mm**, 94.0% < 0.1 mm, 99.7% < 0.5 mm |
| Native SolidCraft check (3,000 dense samples) | RMS 0.054 mm, max 0.58 mm |
| Face types (SolidCraft `body_topology`) | all 16 `surface_type: spline`, `exact: true`. No triangles or planar facets |
| Bounding box vs mesh | X ±704.749 (same), Y −173.245 … 172.88 (mesh −173.245 … 173.245), Z 0 … 1447.97 (mesh 1447.95) |
| Total area: CAD vs mesh | 1,338,130 mm² vs 1,338,614 mm² (−0.04%) |
| Topology | 1 shell, 16 faces, 39 edges, 24 vertices; open by design (outline and the two vent openings) |

Deliverables (folder `export/`):

| File | What it is |
|---|---|
| `porsche_911_gt3_hood_nurbs_solidcraft.step` | full hood, re-exported natively by SolidCraft after import and checks (**use this one**) |
| `hood_full_nurbs_py.stp` | the same model as written directly by the Python pipeline (AP214, OPEN_SHELL, shared edges) |
| `porsche_911_gt3_hood_nurbs.igs` | IGES 5.3 (entities 128 / 126 / 102 / 142 / 144). Tested by re-importing into SolidCraft: all 16 faces load |
| `porsche_911_gt3_hood_solid_3mm_solidcraft.step` | **closed 3 mm solid** (STEP), re-exported by SolidCraft |
| `porsche_911_gt3_hood_solid_3mm.stl` | the solid as a watertight STL for printing (917,860 triangles, chord 0.02 mm) |
| `porsche_911_gt3_hood_solid_3mm.igs` / `hood_solid_3mm_py.stp` | the solid as IGES, and the STEP as written by Python |
| `porsche_gt3_hood.sc` | SolidCraft design: the reference mesh and the outer skin `Hood_outer_skin_NURBS` (both hidden), the solid `Hood_solid_3mm`, and the vertex point cloud used for checking |

---

## 0. Tools and environment

* **SolidCraft v0.60.1**, driven through its MCP server (port 27878). Import, checks, mirror, export, renders.
* **Python 3** with numpy, scipy, trimesh, open3d and matplotlib. Analysis, fitting, and the STEP/IGES writers (`work/*.py`).
* The SolidCraft MCP only reads and writes files in its sandbox temp folder
  (`%TEMP%\solidcraft-mcp-<pid>-…`). Write STEP and point-cloud files there, then copy the results back to the project.

### Native SolidCraft capability survey (step 1 of the brief)

| Need | Native command | Verdict |
|---|---|---|
| Mesh sections | `mesh.section_stack` | works |
| Fit a curve to a section | `sketch.fit_curves_to_section` (lines and arcs), `sketch.spline.fit_tolerance` | works for single curves |
| Surfaces through sections | `surface.loft`, `surface.boundary`, `surface.patch` | works, but there is no least-squares fit of a surface to a cloud |
| Trim, join, mirror, thicken | `surface.trim`, `surface.stitch`, `solid.mirror`, `surface.thicken` | stitch is strict (see §8) |
| Accuracy check | `pointcloud.insert` + `pointcloud.deviation` | works; **slow on large clouds** (110k points blocked the app for more than an hour). Keep clouds ≤ 5k points |
| Import / export | `file.insert_step` (STEP, IGES, 3dm), `file.export_step` | no IGES *export*, so IGES is written by Python |

**Key limitation:** SolidCraft cannot fit a surface to a point cloud (surface fitting). Lofting fitted
section curves (§3) was 10–20× less accurate than a direct least-squares surface fit. So the surfaces are fitted in Python,
written as STEP, and brought into SolidCraft as native B-spline geometry.

---

## 1. Initial state and mesh analysis

![initial viewport](images/00_initial_viewport.png)

`work/analyse.py`, `work/analyse2.py`, `work/render.py`:

* 1,696 vertices after welding, 3,200 triangles, one open sheet (Euler −1, no non-manifold edges).
* 3 boundary loops: the outline (126 vertices) and the two vent openings (34 vertices each).
* **Coarse**: median edge length 39 mm. The flat facets differ from the true curved panel by about 0.06–0.2 mm on gentle areas.
* **Symmetric about X = 0** to 0.4 mm max (mean 0.001 mm). This allows building one half and mirroring it, as the user suggested.
* **Coordinate system kept.** SolidCraft places the OBJ with a pure translation `[-0.206, -598.194, -704.575]`. All work uses
  SolidCraft coordinates: X = width, Y = height (outward), Z = length (0 = windscreen edge, 1448 = nose).

![mesh views](images/01_mesh_views.png)
![sharp edges](images/02_sharp_edges.png)
![SolidCraft top view](images/03_mesh_topview_solidcraft.png)

### Features found
| Feature | Where | Size |
|---|---|---|
| Character line (raised step) | X ≈ 157 at Z 300 → X ≈ 131 at Z 950 | 3–5 mm step |
| NACA-style vent scoop (×2) | X 111–460, Z 1040–1400 | recess up to about 25 mm deep, rolled lips at the opening |
| Badge pocket | X 0–27, Z 1319–1387 | constant 6.13 mm deep |
| Edge roll (turned-down rim) | around the whole outline | 3–3.5 mm turn-down, crease 0.3–2.5 mm in from the edge |

## 2. Sections

`work/slice.py` (my own plane slicer; `trimesh.section` returned nothing on this mesh), `work/sections.py`, `work/zoom.py`.

![raw sections](images/04_raw_sections.png)
![feature zoom sections](images/07_feature_zoom_sections.png)

A first global smooth fit, and its residual, show where the features sit (dark areas = the fit cannot follow, so a feature is there):

![feature residual](images/05_feature_map_residual.png)
![fine residual](images/06_fine_fit_residual.png)

## 3. Trial region (method choice)

Test patch X 0–400, Z 330–900 (`work/test_region.py`):

| Method | Error at mesh vertices (RMS / max) | Dense samples (RMS / max) |
|---|---|---|
| Python least-squares B-spline surface → STEP | **0.20 / 0.82 mm** | **0.14 / 2.0 mm** |
| Native: 20 fitted sections + `surface.loft` | 0.37 / 1.85 mm | 3.36 / 38 mm (section ends not trimmed consistently) |

![test region in SolidCraft](images/08_test_region_solidcraft.png)

**Decision:** fit the surfaces in Python. Use SolidCraft for import, checks, mirror, export and renders.

## 4. Fitting method

* The main panels are **height fields** `Y = f(X, Z)`: tensor-product cubic B-splines, fitted by penalised least squares
  (a P-spline: data term plus a second-difference smoothness penalty). Code: `work/bsfit.py`.
  * Control points sit at the Greville abscissae, so the surface parameters are exactly u = X and v = Z. Trim curves drawn in the XZ plane are
    therefore exact parameter-space curves (pcurves), and SolidCraft accepts the trimming.
  * **Mirror condition**: control rows 0 and 1 are tied together, so ∂f/∂X = 0 on X = 0. After mirroring, the skin is smooth (C2) across the
    centre line, with no crease.
* **Walls and lips** (vent walls, badge wall, edge roll) are **ruled or 3-row B-spline strips** between feature curves.
  The vent wall has an extra "knee" row taken from mesh slices perpendicular to the wall.
* **Feature curves** come from crease detection on the mesh (dihedral angle > 15°) plus shortest paths on the crease graph
  (`work/creases.py`, `work/curves.py`).

![crease map](images/09_crease_map.png)

### Patch layout (per half; mirrored → 16 faces)
| Face | Type | Bounded by |
|---|---|---|
| `S_skin` | height field, 77 × 103 control net (denser knots over the character line) | roll crease, centre line, badge, vent hole |
| `F_vent_floor` | height field | vent top crease (closing line), floor creases, opening lip |
| `W_vent_wall` | 3-row strip (top crease → knee → floor crease), C0 at corners | |
| `L_vent_lip` | ruled strip at the opening's rear edge | |
| `Wb_badge_wall`, `Fb_badge_floor` | ruled; floor = skin offset by −6.13 mm | |
| `R_edge_roll_rear`, `R2_edge_roll_side` | ruled from the roll crease to the mesh outline (the outline is interpolated through its vertices) | split at the sharp rear corner |

![curve network and patch layout](images/10_curve_network_patch_layout.png)

**Continuity:**
* C2 inside each face, and across the mirror plane.
* The face-to-face seams are the real creases of the part, so they are G0 on purpose (vent edges, badge edges, roll crease).
* The vent floor meets the skin along the vent's top crease with |F − S| ≤ 0.009 mm.
* Shared edges are written once and used in opposite directions by the two faces, so the result is one joined shell, not loose faces.

## 5. Validation and refinement loop

Deviation is checked two ways:
* in Python with open3d ray casting against my own exact tessellation of the trimmed faces (`work/tess.py`, `work/devmap.py`);
* in SolidCraft with `pointcloud.deviation` on the 827 half-mesh vertices.

The two agree to within 0.001 mm.

| Iteration | What changed | Vertices RMS / max | Dense RMS |
|---|---|---|---|
| v0 | first full import | 0.455 / 2.15 mm | – |
| v1 | | 0.317 / 1.77 | 0.138 |
| v2 | outline interpolated through its vertices; opening lip; detected roll crease | 0.173 / 1.04 | 0.062 |
| final | fairness tuning (§6), roll split at the corner, no folding nets | **0.191 / 1.10** | **0.073** |

![deviation v1](images/11_deviation_v1.png)
![edge roll profiles](images/12_edge_roll_profiles.png)
![deviation v2](images/13_deviation_v2.png)

**Final map.** The faint triangle pattern across the panel is the mesh's own facet error: the CAD is smoother than the
triangles. The darker lines are the wall and lip strips, which the mesh describes with only 1–2 triangles.

![final deviation](images/14_deviation_final_half.png)
![vent zoom](images/15_deviation_vent_zoom.png)

## 6. Fairness (making it look like a real panel, not a smoothed mesh)

Matching the vertices too tightly copies the facets into the surface as ripples, and the character line comes out as a row of blotches.
Three measures fixed this. The measure of fairness is a curvature map plus a "ripple" number: the RMS of the high-pass-filtered
mean curvature away from the character line.

1. **Vertex weighting**: true vertices weighted 30× over interpolated facet samples.
2. **Directional penalty band** along the character line. Inside a Gaussian band (28 mm) around the detected crease,
   bending *across* the line (∂²/∂X²) costs 500× less, so the step stays crisp. Bending *along* the line (∂²/∂Z²) costs **10× more**,
   so the crease runs straight and smooth instead of following the zig-zag of the coarse triangles.
3. Smoothing **λ = 2 across the panel, halved within 40 mm of the outline**, so the edge roll still follows the data.

| Setting | Skin vertex residual RMS / max | Ripple (1/m) |
|---|---|---|
| tight fit (λ 0.005) | 0.101 / 0.62 | 1.13 |
| final | 0.131 / 0.83 (the max sits on the mesh's zig-zag crease) | 0.43 |

![curvature before](images/16a_curvature_fairness_before.png)
![curvature after](images/16b_curvature_fairness_after.png)

## 7. Final model in SolidCraft

Source mesh (left image) vs reconstructed NURBS (right image), same camera:

![source mesh](images/17a_source_mesh_render.png)
![final NURBS](images/17_final_nurbs_render.png)
![vent close-up](images/18_final_vent_closeup.png)

## 8. Problems hit and how they were solved (read this before repeating the process)

| Problem | Fix |
|---|---|
| STEP import: "knot multiplicities do not match" | the boundary-curve knot vectors were swapped (u/v) |
| "pcurves failed: edge lies 1.4 mm off the face" | make curves piecewise C0 at their corners (repeated knots); include the original vertices in the interpolation; write each shared edge once |
| A hole loop had the same winding as the outer loop | reverse the inner loops; flip all loops so the skin's outer loop runs counter-clockwise seen from +Y |
| Wall control net "doubles back on itself" (SMLib) | reset bad knee points to the chord midpoint; end the lip slightly before the opening corner; split the edge roll at the sharp rear corner |
| IGES: "bad B-spline surface size" | the edge-roll strips had more than 4,000 control points; lowered the density to ~1 point per 1.2 mm |
| `pointcloud.deviation` with 110k points froze the app | the app had to be stopped from code. Use ≤ 5k points natively and do the dense checks in Python |
| `surface.stitch` of the mirrored halves refused (gaps of 0.001–0.05 mm against a tolerance of about 0.001 mm) | write the full model (half + mirror, centre-line edges shared) as one shell from Python (`work/export_full.py`) and import that |
| `surface.thicken` refused (2 mm, then 1.5 mm) | the character-line crease has a radius of about 1.6 mm and the vent lip about 0.57 mm, so a true offset folds. Built the inner face in Python instead (§10) |

## 9. Known limits and next steps

* **The data is the limit.** At about 39 mm between vertices, anything smaller than a few millimetres (exact lip radii, roll radius, badge wall
  draft) is implied by 1–2 triangles. The CAD follows the mesh to ±0.2 mm on panels and to about 1 mm on those small strips.
  Real-car accuracy below that needs a scan or OEM data.
* **Printing 1:1.** The solid is 1.41 m × 1.45 m × 0.35 m and weighs about 5.2 kg in PLA. It has to be cut into printable tiles with
  alignment and joining features, sized to the printer's build volume. Not done yet.
* The real 992 GT3 hood is CFRP: a thin skin plus a separate inner frame. This solid is a constant 3 mm shell with no inner frame or ribs.
* Native SolidCraft `surface.stitch` could not join the two halves (strict SMLib tolerance). The Python-joined shell is used instead.

## 10. Printable solid (3 mm wall, grown inward)

Goal: print the hood 1:1. That needs a closed solid, and the outer skin must stay exactly as reconstructed.

**Why not `surface.thicken`?** An inward offset of 3 mm folds over itself wherever the outer surface has a concave radius smaller than 3 mm
(vent lip about 0.57 mm, character line about 1.6 mm). SolidCraft refuses it, correctly.

**What was done instead** (`work/build_solid.py`, `work/export_solid.py`):
1. Sample the exact outer skin densely: 2.5M points, mirrored across X = 0 near the centre.
2. Compute the **true inner boundary of a 3 mm shell**: the lower envelope of balls of radius 3 mm centred on the outer surface,
   `g(x,z) = min_q [ q_y − √(9 − |p−q|²) ]`, on a 0.5 mm grid. This is exact wherever the outer surface is smooth. Where a true offset would fold,
   the envelope takes the deeper of the two sheets, so no point of the solid is ever closer than 3 mm to the outside.
3. Fit a cubic B-spline height field `G` to the envelope, with the same knots as the skin and the same mirror condition. A one-sided correction
   pushes `G` down wherever it came out above the envelope, so the wall is **never thinner than 3 mm**.
4. Close the solid with vertical ruled walls: from the outline down to `G` (split at the rear corner, like the edge roll), and from each vent
   opening down to `G`. The inner face is trimmed by the same curves projected onto `G`. Because `G` is a height field, those trim curves are exact
   parameter-space curves.
5. Write half + mirror as one `CLOSED_SHELL` / `MANIFOLD_SOLID_BREP`. Every edge is used exactly once in each direction, which the script checks.

| Check | Result |
|---|---|
| SolidCraft import | **closed solid**, 26 faces (16 outer, unchanged + 2 inner + 8 walls); edge gaps ≤ 0.2 mm (healed on import); no repair needed |
| Volume | 4,191,782 mm³ (B-rep) / 4,192,328 mm³ (STL) |
| Wall thickness (inner face → outer skin, 2 mm grid) | **min 2.99 mm**, median 3.03 mm, 99th percentile 4.8 mm, max 9.4 mm (only at the sharp creases and vent corners) |
| STL | watertight, consistent winding, 1 body, genus 2 (the two vents), 917,860 triangles |
| IGES round trip | imports back into SolidCraft as a closed solid with the same volume |
| Mass in PLA (1.24 g/cm³) | about 5.2 kg |

![wall thickness](images/19_wall_thickness.png)
![cross sections](images/21_solid_cross_sections.png)
![solid underside](images/20_solid_underside.png)

## 11. How to reproduce

```
python work/run_pipeline.py     # analyse → creases/curves → fit + curve network (cfg_final.json) → STEP/IGES → deviation plots
                                # → build_solid.py 3.0 → export_solid.py → solid_diag.py (3 mm solid + thickness map)
```
then in SolidCraft (MCP or UI):
1. Copy `export/hood_full_nurbs_py.stp` and `work/ref_half_vertices.xyz` into the MCP sandbox folder.
2. `file.insert_step` the STEP, then rename the body.
3. Run `pointcloud.insert` on the vertices, then `pointcloud.deviation` with tolerance 0.5.
4. Run `file.export_step` on the body.
5. For the solid: `file.insert_step` `export/hood_solid_3mm_py.stp` (it should come in as a closed body), then `file.export_step` and
   `file.export_stl` with `chord: 0.02`.

Main settings (`work/cfg_final.json`):
`lamS 2, vw 30, x-knot band 95–190 mm at 3 mm, band_w 28, band_pen 0.002, band_dir, band_zboost 10, edge_pen 0.5 (40 mm), roll_excl 3`.
