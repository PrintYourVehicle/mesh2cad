---
name: mesh2cad
description: Reverse-engineer a vehicle game mesh (hood, fender, door, bumper, roof, mirror, wheel …; OBJ/STL/PLY) into editable CAD. The result is trimmed, joined B-spline/NURBS surfaces that follow the mesh and keep the character lines, plus an optional closed solid with a wall thickness for 1:1 3D printing. It uses Python fitting scripts and the SolidCraft MCP for import, checks, mirroring and STEP/STL export. Use it when the user wants to turn a car or vehicle mesh or game model into CAD, NURBS, STEP or IGES, or a printable solid. Don't use it for a plain mesh repair or a remesh.
---

# mesh2cad: vehicle game mesh → NURBS CAD → printable solid

> **Status: experimental, and its worked example failed review.** The hood example looks right from a distance but has wobbly
> trimmed edges and pinches at the vents, and SolidCraft's geometry check fails it. When you use this skill: (1) say up front that the
> result is experimental; (2) run SolidCraft's own body check and zoom in on every opening, lip and corner before calling anything
> done; (3) never report success from your own checker's numbers alone; (4) don't trace patch edges along mesh crease polylines.
> Make them deliberate smooth curves instead; (5) if the part is already a closed, thick mesh (e.g. a wing), consider printing the
> cleaned mesh instead.

Worked example (read it once): `experiments/01-porsche-911-gt3-hood-bspline-fit/` in this repo. That run turned a 3,200-triangle hood into 16 exact
B-spline faces, at RMS 0.19 mm against the mesh vertices, and into a closed 3 mm solid. The scripts there are the full, part-specific
pipeline. The scripts in `scripts/` here are the reusable parts.

## Ground rules
- **Never claim NURBS if the result is faceted.** After import, check `body_topology`: every face must be `surface_type: spline`,
  `exact: true`, and the STEP must have no `TRIANGULATED`, `FACETED` or `POLY_LOOP` entities.
- **The mesh is the limit of accuracy.** A game mesh with 20–40 mm triangles defines nothing smaller than that. Fit **fair** surfaces
  through the **vertices**; don't chase the facets. Say so in the report.
- **Keep the coordinate system.** Note any translation the CAD importer applies, and apply that same translation to the reference data.
- **Report numbers, not adjectives:** RMS, p99 and max deviation at the vertices; wall thickness min and median; closed or not; face types.
- Keep the user's private details out of anything you publish.

## Requirements
- Python 3.10+ with `numpy scipy trimesh networkx open3d matplotlib`.
- The SolidCraft app with its MCP server (`solidcraft --control 27878 <design.sc>`). See `references/solidcraft.md` before your first
  call: the sandbox folder, slow commands and import checks all have traps.

## Workflow (one part at a time)
1. **Analyse.** Run `python scripts/analyse_mesh.py PART.obj [--pair OPPOSITE_PART.obj]`. It reports scale and coarseness, boundary loops,
   creases, symmetry and the best height-field direction, and recommends a strategy:
   `SPLIT_AND_MIRROR` | `BUILD_ONE_SIDE` | `WHOLE`. Decide with `references/part-playbook.md`.
2. **Find the features.** Slice the mesh into sections (`scripts/slice.py`), map the creases (dihedral angle above 15–20°), and fit a quick global height field
   and plot its residual: whatever it can't follow is a feature (character line, recess, vent, badge, flange, edge roll).
3. **Plan the patches** (sketch them!). Use one large **height-field** patch per smooth region, in a local frame `(e1, e2, up)` with `up` = the mean
   normal. Use **ruled or 3-row strips** for walls, lips and edge rolls between feature curves. Patch edges go *on* real creases, so
   they are G0 on purpose. Anything that is not a single-valued graph over its plane must become separate patches.
4. **Trial region first.** Fit a small representative patch, export it, import it, and measure. Only then scale up.
5. **Fit** (`scripts/bsfit.py`, details in `references/surfacing.md`): penalised least squares (P-spline), vertices weighted about 30× over
   facet samples, a dense knot band over character lines, and directional smoothing (relax it *across* the line, stiffen it *along* the line).
   For SPLIT_AND_MIRROR, tie the first two control rows (`sym=True`) so the slope is zero across the centre line and the mirror is seamless.
6. **Build the B-rep and export STEP** (`scripts/stepio.py`, rules in `references/surfacing.md`): shared edges written once, loops
   oriented, same_sense computed, exact pcurves (height fields are parametrised by their own plane coordinates).
7. **Import and validate in SolidCraft**: `file.insert_step`, check the warnings, `body_topology` (spline/exact), `measure` (bbox, area),
   and `pointcloud.deviation` with a **≤ 5k point** cloud. Do the dense checks in Python (`scripts/deviation.py`). Look at a curvature
   map for ripples. Iterate on the worst region. Targets are in `references/validation.md`.
8. **Mirror** (if the strategy says so): either write the half and its mirror as one shell with shared centre-line edges (most robust;
   SolidCraft's `surface.stitch` is very strict), or use `solid.mirror` for a whole paired part (left door → right door).
9. **Thickness / printable solid** (`references/thickness.md`, `scripts/shell_envelope.py`): keep the outer skin exact and grow the wall
   inward. Build the inner face from the rolling-ball envelope (never thinner than T), then close the edges with walls and write a
   `MANIFOLD_SOLID_BREP`. SolidCraft's `surface.thicken` refuses whenever a crease radius is smaller than T, which is normal on car panels.
10. **Export and report**: native `file.export_step` and `file.export_stl` (chord 0.02 mm), IGES from `scripts/igesio.py`, round-trip
    imports, screenshots at each stage, and a short experiment log (see the example's `experiment_log.md`).

## Part playbook (summary; details and frames in references/part-playbook.md)
| Part | Strategy | Height-field "up" | Notes |
|---|---|---|---|
| Hood, roof, trunk lid, rear deck, front/rear bumper centre, windscreen frame | SPLIT_AND_MIRROR | out of the panel (≈ +Y or +Z) | the example; tie the slope to zero on the centre line |
| Fender, door, quarter panel, side skirt, mirror cap, headlight/taillight lens, side vent | BUILD_ONE_SIDE, then mirror the finished part to the other side | outward lateral normal | check `--pair`: fuel doors and badges often break the symmetry |
| Bumper corners and other wrap-around skins | split into patches at the creases or where the normal turns past about 60° | per patch | one height field cannot wrap round a corner |
| Wheel, tyre, brake disc, round lamps | revolve: fit a profile curve, then `surface.revolve` / `solid.revolve` | the axis | spokes: one spoke, then pattern it |
| Fuel door, exhaust tips, asymmetric aero, interior | WHOLE | per patch | not symmetric, so never mirror |
| Glass | outer skin only; thickness ≈ 4–5 mm if printed | outward | usually a single height field |

## Scripts
| File | Use |
|---|---|
| `scripts/analyse_mesh.py` | step 1 report and strategy |
| `scripts/bsfit.py` | `HF` tensor B-spline height field: `fit(x, z, y, w, lam, sym, pen_scale)`, with directional penalties |
| `scripts/stepio.py` | STEP AP214 writer: B-spline curves and surfaces, trimmed faces, open shell or closed `MANIFOLD_SOLID_BREP` (`write(..., solid=True)`) |
| `scripts/igesio.py` | IGES 5.3 writer (128/126/102/142/144), because SolidCraft does not export IGES |
| `scripts/slice.py` | mesh plane sections → ordered polylines |
| `scripts/build_helpers.py` | `piecewise_curve`: an interpolating B-spline that is C0 at corners (needed for clean pcurves) |
| `scripts/shell_envelope.py` | the inner envelope for a constant-thickness shell (`frame`, `inner_envelope`) |
| `scripts/deviation.py` | mesh ↔ CAD deviation, both ways, with `--align-bbox` / `--shift` |
| `scripts/objload.py` | OBJ reader that keeps the original vertex order |

`bsfit.HF` fits `Y = f(X, Z)` in the frame it is given. For other parts, rotate the samples into the local frame
(`shell_envelope.frame(up)`), fit, then rotate the **control net** back. B-splines are affine-invariant, so the surface stays exact.
