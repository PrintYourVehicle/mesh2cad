# Which script for which job

Paths are from the repository's root. `E` = `experiments/07-lamborghini-miura-p400-full-car/scripts`, `M` = `skills/mesh-to-subd-nurbs/scripts`, `T` = `skills/print-ready-thickening/scripts`.

## General: use as they are

| Job | Script | Tested on |
|---|---|---|
| list, scale and clean a model file | `skills/full-car-rebuild/scripts/intake.py` | the Miura's full and interior `.blend` files: same scale as experiment 02 to 7 digits. FBX, GLB and OBJ use Blender's importers and were not tried |
| peel rolled edges, hidden layers | `M/peel_edges.py`, `T/remove_hidden_layers.py` | experiments 05, 06 |
| character lines | `M/feature_curves.py` | experiments 03–06 |
| smooth fit of a cage without creases | `M/fair_fit.py` | the Miura skin, disturbed by 6 mm of noise and refitted (p50 0.26, p99 2.7 mm); the GT3 hood (p99 2.2 mm, against 0.81 with creases: a part with crisp steps needs `fit_subd_cage.py`) |
| fit of a cage with creases | `M/fit_subd_cage.py` | experiments 04–06 |
| cage to few large exact faces | `M/large_faces.py` | Miura skin: 1,908 quads to 52 faces. GT3 hood: 164 quads to 96 faces |
| cage to one face per quad | `M/exact_export.py`, `M/cage_to_nurbs_step.py` | experiments 05–07 |
| sharpness along character lines | `M/line_sharpness.py` | game mesh against 07 |
| highlight quality along test lines | `M/highlights.py` | 06 against 07 |
| open edges and slits | `M/open_edges.py` | finds both slits of a faulty rear clam |
| second CAD program | `M/solidcraft_check.py` | all panels of 07 |
| STEP sheet to a mesh that can be thickened | `M/step_to_mesh.py` | rear clam (half) and door |
| print solid and its check | `T/thicken.py`, `T/verify_solid.py` | experiments 02–07 |

## Adapt: the method is general, the names and numbers are the Miura's

| Script | What it does | What to change |
|---|---|---|
| `E/skin/skinlib.py` | evaluates the skin, lays points on it, fair curves | the skin's file name (`out/skin8.json`) |
| `E/skin/loops.py`, `chains.py` | outline loops with corners; chains of sharp edges | nothing, or the angle limits |
| `E/panels/nurbs.py` | skin cage to large faces, with the names used by the trimming | reads the row and column names that `master.py` stores in the cage (`keys`, `lines`). Your cage must store them too, or take the faces from `M/large_faces.py` |
| `E/panels/uvtrim.py` | curves into a face's (u, v), cells, trimmed CAD faces | the code is general; it expects faces from `nurbs.py` and curves in `curves/*.json` |
| `E/panels/mkcurves.py` | outlines and shut lines | every start and end point is a Miura coordinate. Keep `seg`, `on`, `curve`, `offset` and `gap`; write the list below them again |
| `E/panels/panels.py` | cuts each panel | the table `D` at the top: per panel its mesh and its curves; also the special cases for the front clam's recess and the rear arch |
| `E/panels/secnurbs.py` | plain grids to large faces | nothing, but every connected sheet must be a regular grid without irregular points |
| `E/panels/joinedges.py` | lays the plain grids' edges on the skin | the list of edges |
| `E/panels/assemble.py` | sews skin faces, plain grids and flanges | one block per panel. `close()` (fit two neighbouring edges to each other) is worth keeping |
| `E/sheets/sfit.py`, `rear_fit.py` | fair fit of small plain grids to a mesh and to edge curves | file names |
| `E/check/devq.py`, `gapq.py`, `zq.py`, `clear.py` | deviation, angle across gaps, zebra numbers, clash | panel names, gap names |
| `E/check/foldq.py` | folds in plain grids | nothing |
| `E/print/mirror_print.py`, `thicken_all.sh` | all print solids | panel names |
| `E/showcase/*.py`, `E/images/*.py` | pictures, the full-car `.blend` | see [pictures.md](pictures.md) |
| `E/interior/tk/` | toolkit for interior parts | `/root/work` paths, scale, the names of decals |
| `E/exterior_details/common.py` | helpers for lamps and trim (build123d) | paths |

## Miura only: read them for the idea

- `E/skin/master.py`: the skin's layout. Worth reading: how rows are placed along the body line by arc length, how the nose turns the corner, how a cross-section is sampled with a fan of rays.
- `E/skin/mfit_D.py`, `blend.py`, `weld.py`: repairs of one skin. `fair_fit.py` has zones for the first; a clean cage does not need the others.
- `E/panels/details.py`, `quadopen.py`: the nose recess, mouth lip, vents.
- `E/sheets/door.py`, `cabin.py`, `sill.py`, `rear_*.py`, `fix_rear_corners.py`: the plain grids. The two `NOTES_*.md` files explain the choices.
- `E/exterior_details/parts/*.py`, `E/interior/build/**`: one script per part. Good examples for a headlight, a window channel, a seat, a dash.

## Data format of a cage

`{"P": points, "F": quads, "crease": [], "corners": [], "crease_s": [], "mir": mirror partner of each point, "half": number of points in the first half,
"keys": name of each point, "lines": [[family, number, [points]]]}`. `mir` may list only the first half. `keys` and `lines` are optional for the tools in `M`, and needed by `E/panels/`.
