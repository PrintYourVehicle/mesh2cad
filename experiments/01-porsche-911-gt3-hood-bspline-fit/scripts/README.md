# Scripts: mesh → NURBS pipeline

These Python scripts turn `../input/POR_911GT3_hood.obj` (a 1:1 game mesh of a Porsche 911 GT3 hood) into trimmed, joined B-spline
surfaces, written as STEP and IGES. SolidCraft is then used to import, check, mirror and export.

## Setup

Python 3.10+ with `numpy scipy trimesh open3d matplotlib`.

The scripts use paths relative to a **project folder**, laid out like this:

```
project/
  POR_911GT3_hood.obj      <- copy ../input/POR_911GT3_hood.obj here
  work/                    <- copy every *.py and cfg_final.json from this folder here
  log_img/                 <- plots are written here (create it)
  export/                  <- STEP / IGES are written here (create it)
```

Run every command from `project/`.

The half-model STEP (`hood_half_nurbs.stp`) and the point clouds go to the folder named in the environment variable
`SC_SANDBOX` (default `export/`). The SolidCraft MCP server can only import files that sit in its sandbox folder,
`%TEMP%\solidcraft-mcp-<pid>-…\`, so point `SC_SANDBOX` there when you drive SolidCraft through MCP.

## Run everything

```
python work/run_pipeline.py
```

## What each script does (in pipeline order)

| Script | Purpose |
|---|---|
| `objload.py` | OBJ reader |
| `analyse.py` | welds vertices, checks topology, boundaries and symmetry; moves the mesh into SolidCraft coordinates; writes `work/hood_sc.ply` and the reference sample clouds |
| `analyse2.py`, `render.py` | mesh views and the sharp-edge plot |
| `slice.py`, `sections.py`, `zoom.py` | plane sections of the mesh (my own slicer; `trimesh.section` failed on this mesh) |
| `bsfit.py` | **core**: penalised least-squares B-spline height field `Y = f(X, Z)` with a mirror condition and a direction-dependent smoothing penalty |
| `fit_global.py`, `fit_fine.py`, `plot_res.py` | first global fits; their residual maps show where the features are |
| `test_region.py` | trial patch used to choose the method (Python fit vs SolidCraft loft) |
| `creases.py`, `chains.py`, `curves.py` | crease detection and feature-curve extraction → `work/raw_curves.pkl` |
| `build.py` (+ `build_helpers.py`) | **main build**: fits the skin, vent floor and badge floor; builds the curve network; builds the vent wall, lip, badge wall and edge roll strips → `work/model_half.pkl`. Settings come from `cfg_final.json` |
| `stepio.py` | STEP AP214 writer (B-spline surfaces, trimmed faces, shared edges, open shell) |
| `assemble.py` | face/loop topology → half-model STEP; also checks gaps and face orientation |
| `export_full.py` + `igesio.py` | mirrors the half and writes the full hood as STEP and IGES 5.3, with the centre-line edges shared |
| `tess.py`, `devmap.py`, `edgecheck.py`, `zoomdev.py` | exact tessellation of the result and deviation maps against the mesh (open3d ray casting) |
| `curv.py` | curvature (fairness) maps |
| `plot_layout.py`, `rollprof*.py` | patch-layout plot and edge-roll profile plots |
| `build_solid.py` | **printable solid**: inner face = B-spline fit to the true 3 mm inner envelope (balls of radius T on the outer skin), corrected on one side so the wall is never thinner than T; vertical walls at the outline and vent openings → `work/model_solid.pkl`. Argument: thickness in mm (default 3) |
| `export_solid.py` | closed solid (half + mirror) as STEP `MANIFOLD_SOLID_BREP` and IGES; checks that every edge is used once each way |
| `solid_diag.py`, `solid_sections.py`, `stl_check.py` | wall-thickness map, cross-section plots, STL watertightness and volume check |
| `sub3k.py` | writes a 3k-point subset cloud for the native SolidCraft deviation check |
| `diagnostics/` | one-off debugging scripts (edge-on-face distance, control nets folding back on themselves, …); not needed for a run |

`build_final.log` is the console output of the final build.

## SolidCraft part (MCP command names)

1. `file.insert_step` → `export/hood_full_nurbs_py.stp` (already the full, joined hood)
2. `pointcloud.insert` (vertex cloud) → `pointcloud.deviation` with tolerance 0.5. Keep native clouds ≤ 5k points.
3. `file.export_step` → the final STEP (`../output/porsche_911_gt3_hood_skin.stp`)
4. Solid: `file.insert_step` → `export/hood_solid_3mm_py.stp` (should import as a closed body), then `file.export_step` and
   `file.export_stl` (`chord: 0.02`) → `../output/porsche_911_gt3_hood_solid_3mm.stp` / `.stl`

See `AGENTS.md` for the lessons learned and the traps.
