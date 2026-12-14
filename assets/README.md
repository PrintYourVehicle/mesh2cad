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

| File | What it is | Open with |
|---|---|---|
| `gt3_hood_game_mesh.obj` | the hood as it came out of the game: 3,200 triangles | anything |
| `gt3_hood_clean.obj` | same mesh with the fake edge thickness removed: 2,558 triangles, one open sheet | anything |
| `gt3_hood_subd_cage.blend` | **SubD cage**: 1,217 quads, creases on the character lines, Subdivision modifier set up | Blender; SolidCraft: Surface › Forms › Import Blender Forms |
| `gt3_hood_subd_cage.json` | the same cage as plain data: points, quads, creased edges, corner vertices | your own code |
| `gt3_hood_nurbs_surface.step` | **NURBS surface**: 1,217 B-spline faces, sewn into one sheet; within 1.2 mm of the game mesh | any CAD (SolidCraft, Fusion, FreeCAD, Rhino …) |
| `gt3_hood_feature_curves.step` | character lines (outline, vent openings, lip edges, ribs) as B-spline curves | CAD tools that show wires (SolidCraft doesn't) |

Known issues: the badge recess is filled smooth; small swirls at one end of each vent lip. See
[experiment 03](../experiments/03-porsche-911-gt3-hood-subd-to-nurbs/).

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

Panels: front clam (bonnet + front wings), cabin (roof, pillars, window frames), rear clam (engine cover + rear wings), tail panel,
left and right doors, sill covers.

Known issues: the quad layouts are automatic, not designer-laid; each door has 3–5 self-crossing quads at the window-frame tip; the cabin's
windscreen cowl stubs are missing; the front vent rims and badge are softened in the quad version. See
[experiment 02](../experiments/02-lamborghini-miura-p400-body-panels/).

## Big files (not in git)

The 3 mm printable solids are too large for the repository (40–155 MB each). They are published as **release downloads** instead:
- `Miura_P400_body_panels_3mm_solids.blend`: all panels as closed 3 mm solids (front clam in 4 print sections, cabin in 2 halves)
- `GT3_hood_3mm_print.stl`: closed 3 mm print solid of the hood
- `GT3_hood_3mm_solid.step`: 3 mm CAD solid of the hood (inner surface still self-intersects at the vent lips and rib steps)
- `GT3_hood_curves_tubes_and_surface.step`: the hood's character lines as thin tubes, with the surface (opens in SolidCraft)

## Adding a part

Put it under `assets/<make-model>/<part>/` with lowercase names. Say the units and axes, and link to the experiment that produced it.
