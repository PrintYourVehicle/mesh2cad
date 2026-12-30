# Assets: ready-to-use vehicle parts

Download these and start working straight away: the parts are already **extracted from the game file, cleaned, and scaled to the real
car in millimetres**. You don't need the game model, Blender scripts or any scaling step.

Every file here comes out of one of the [experiments](../experiments/). Its README says exactly how the file was made and what is still
wrong with it. Read the "known issues" below before you rely on a file.

> [!IMPORTANT]
> The vehicle meshes come from a video game and belong to their rights holders. The car designs may be protected too. They are shared
> for research and personal use only. See [NOTICE.md](../NOTICE.md).

## Porsche 911 GT3: hood → [`porsche-911-gt3/hood/`](porsche-911-gt3/hood/)

Units mm, true size (1,409 × 346 × 1,448 mm). Axes: **X across the car, Y up, Z along the car**.

**Use the v5 files** (from [experiment 05](../experiments/05-porsche-911-gt3-hood-clean-grid/)): a plain grid of 164 quads with no
poles, smooth vent corners, and a 3 mm CAD solid with no self-intersections. The v4 (126 patches) and v3 (1,217 patches) files are
kept for comparison.

| File | What it is | Open with |
|---|---|---|
| `gt3_hood_v5_subd_cage.blend` | ⭐ **SubD cage v5**: 164 quads, no poles, creases on the rib, scoop walls and vent lips (4 of them semi-sharp where the rib fades out) | Blender; SolidCraft: Surface › Forms › Import Blender Forms |
| `gt3_hood_v5_subd_cage.json` | the same cage as plain data: points, quads, creased edges with sharpness, corner vertices | your own code |
| `gt3_hood_v5_nurbs_surface.step` | ⭐ **NURBS surface v5**: 164 B-spline faces sewn into one sheet; 99% within 0.81 mm of the game mesh | any CAD |
| `gt3_hood_v5_3mm_subd_cage.blend` | ⭐ **closed 3 mm SubD solid** as a cage (402 quads, sharp rims): edit it as a Form | Blender; SolidCraft Forms |
| `gt3_hood_v5_3mm_solid.step` | ⭐ **3 mm CAD solid**: 402 B-spline faces, valid, 0 self-intersecting faces, survives Booleans | any CAD |
| `gt3_hood_v4_*` | v4: 126-quad cage, NURBS surface, closed 3 mm cage, 3 mm solid (9 faces flagged by the self-intersection check) | as above |
| `gt3_hood_game_mesh.obj` | the hood as it came out of the game: 3,200 triangles | anything |
| `gt3_hood_clean.obj` | same mesh with the fake edge thickness removed: 2,558 triangles, one open sheet | anything |
| `gt3_hood_subd_cage.blend` / `.json` | v3 SubD cage: 1,217 quads from the game model's own topology | Blender; SolidCraft Forms |
| `gt3_hood_nurbs_surface.step` | v3 NURBS surface: 1,217 small B-spline faces | any CAD |
| `gt3_hood_feature_curves.step` | character lines (outline, vent openings, lip edges, ribs) as B-spline curves | CAD tools that show wires (SolidCraft doesn't) |

Known issues (v5): the badge recess is filled smooth; the vents' outer front corners are up to 1.9 mm rounder than the mesh; the
CAD solid is thinner at the rib's rear end (down to 1.04 mm). See [experiment 05](../experiments/05-porsche-911-gt3-hood-clean-grid/).

## Lamborghini Miura P400: outer body → [`lamborghini-miura-p400/`](lamborghini-miura-p400/)

Units mm, scaled to the real car's length of 4,360 mm (×1001.378 from the game model; width comes out at 1,780 mm against a published 1,760 mm).
Axes: **X across the car (+X = left side), Y along the car (front at −Y), Z up, ground at Z = 0.**
All files share the same coordinates, so they line up with each other.

| Folder | What it is |
|---|---|
| [`panels_raw/`](lamborghini-miura-p400/panels_raw/) | the 8 painted body panels exactly as extracted, only scaled. They include hidden inner sheets and flanges |
| [`panels_clean/`](lamborghini-miura-p400/panels_clean/) | **visible outer surfaces only**: hidden parts removed, the cabin's roof slots filled. Start here for your own remeshing or surfacing. `panels.json` lists sizes and triangle counts |
| [`panels_quads/`](lamborghini-miura-p400/panels_quads/) | the same panels as **all-quad meshes**, symmetric left/right: one OBJ per panel plus a coloured `.blend` with all of them |
| `miura_p400_front_clam_feature_curves.step` | character lines of the front clam as B-spline curves |
| [experiment 06 `output/`](../experiments/06-lamborghini-miura-p400-full-body/output/) | **CAD versions of all 8 panels**: SubD cages for SolidCraft/Blender Forms (`.blend` + `.json`), NURBS sheets (STEP), closed 3 mm SubD cages and 3 mm CAD solids (STEP), and an assembly `.blend` with every cage in place. The 3 mm print STLs and the two clams' CAD solids are release downloads |
| [experiment 07 `output/`](../experiments/07-lamborghini-miura-p400-full-car/output/) | ⭐ **the full car**: all 8 panels cut from one smooth skin (NURBS sheets, STEP, and an editable `.blend`), and the interior as 177 SubD cages. The 3 mm print STLs, the lights/vents/windows STEPs, the interior STEPs and the full-car `.blend` are release downloads. Smoother than 06, but up to a few mm further from the game mesh |

Panels: front clam (bonnet + front wings), cabin (roof, pillars, window frames), rear clam (engine cover + rear wings), tail panel,
left and right doors, sill covers.

Known issues: the quad layouts are automatic, not designer-laid; each door has 3–5 self-crossing quads at the window-frame tip; the cabin's
windscreen cowl stubs are missing; the front vent rims and badge are softened in the quad version. See
[experiment 02](../experiments/02-lamborghini-miura-p400-body-panels/).

## Big files (not in git)

The 3 mm printable solids are too large for the repository (40–155 MB each). They are published as **release downloads** instead.

Experiment 07, the full Miura (all files share the same coordinates):
- `miura_p400_exp07_print_stl.zip`: ⭐ 3 mm print solids of every outer panel (11 STL files; clams and cabin in halves)
- `miura_p400_exp07_full_car_blend.zip`: the whole car with materials, for Blender
- `miura_p400_exp07_exterior_details.zip`: lights, vents, windows and trim as STEP, and a `.blend`
- `miura_p400_exp07_interior_step.zip`: the interior as one STEP assembly, 177 parts
- `miura_p400_exp07_interior_parts.zip`: every interior part on its own (cage, surface, solid, picture)

Earlier experiments:
- `Miura_P400_body_panels_3mm_solids.blend`: all panels as closed 3 mm solids (front clam in 4 print sections, cabin in 2 halves)
- `GT3_hood_v5_3mm_print.stl`: closed 3 mm print solid of the v5 hood (37 MB)
- `GT3_hood_v4_3mm_print.stl`: closed 3 mm print solid of the v4 hood (37 MB)
- `GT3_hood_3mm_print.stl`: closed 3 mm print solid of the v3 hood
- `GT3_hood_3mm_solid.step`: v3 3 mm CAD solid (inner surface self-intersects at the vent lips and rib steps; use the v5 solid instead)
- `GT3_hood_curves_tubes_and_surface.step`: the hood's character lines as thin tubes, with the surface (opens in SolidCraft)

## Adding a part

Put it under `assets/<make-model>/<part>/` with lowercase names. Say the units and axes, and link to the experiment that produced it.

## Peel P50: the whole car

Units mm, 1:1, 1,370 mm over the bumpers. Same axes as the Miura. Everything is in [experiment 08](../experiments/08-peel-p50-full-car/): STEP files, chassis plans and the build guide in its `output/` folder, print pieces and plywood buck as release downloads.
**Never built or load tested.** Read the first lines of its README before you use a part in a car that moves.
