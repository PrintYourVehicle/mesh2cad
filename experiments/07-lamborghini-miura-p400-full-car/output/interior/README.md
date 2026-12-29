# Miura P400 interior (experiment 7)

The cabin interior, rebuilt as 177 named parts with the experiment 05/06 method: quad cage, SubD, NURBS. Units are mm at 1:1, with experiment 06's scale (x1001.3778) and axes: +x is the car's left (driver) side, +y the rear, +z up. Load it next to the experiment 06 panels and it is already in place.

## Files

| File | What it is |
|---|---|
| `Miura_interior_cages.blend` | All 177 quad cages with live subdivision, one collection per group, with materials. Opens in Blender. SolidCraft's reader code also reads all 177 as Forms; I did not open it in the SolidCraft app itself. |
| `miura_p400_exp07_interior_step.zip` (release) | One STEP with the 177 parts as solids, named and coloured (113 MB zipped, 442 MB unpacked). |
| `miura_p400_exp07_interior_parts.zip` (release) | One folder per part: cage (`.json`, `.blend`), surface `.step`, a thickened solid where the part is a sheet, `qa.json`, and a picture of the cage and zebra. |
| `parts.csv` | Quads, thickness, checks and deviation for every part, with notes on what was changed. |
| [`../../images/`](../../images/) | `4_interior` to `6_interior_exploded` and `8_interior_checks`: renders, and zebra and cage pictures. Right-hand mirror copies are not pictured separately. |
| [`../../scripts/interior/`](../../scripts/interior/) | `tk/` is the toolkit, `build/` the script for each part group. Paths point at `/root/work`, so change them before a re-run. |

| Group | Parts | Quads |
|---|---|---|
| Console, tunnel, handbrake | 39 | 5,481 |
| Trim, carpet, roof lining, mirror | 37 | 4,479 |
| Dash | 28 | 5,670 |
| Doors | 26 | 8,538 |
| Steering wheel, column, pedals | 23 | 8,706 |
| Seats and belts | 14 | 4,616 |
| Centre gauge stack | 10 | 3,882 |

## Cleaning

The first game model had no interior, so this uses the interior file supplied later. Its coordinates match the full car model exactly. 16 layers of decals, stitching and labels were removed and 107 layers kept.

## What was checked

- The assembly STEP was read back: 177 named and coloured parts, 293 valid solids. The renders in [`images/8_interior_checks/`](../../images/8_interior_checks/) named `driver_view`, `cutaway`, `in_the_exp06_body` and `assembly_step_zebra` are made from that read-back STEP (the orange body is experiment 06's).
- Every part STEP reads back valid, with one NURBS face per cage quad.
- No part's surface crosses itself.
- Each part was looked at as cage and zebra, and the main ones beside the game mesh.
- Against the experiment 06 body, only two items still touch: the roof lining overlaps the 3 mm roof by up to about 1.0 mm at its corners, and the A-pillar trims by about 0.75 mm at the top.

## What worked

- Drawing each part by its feature lines first, then fitting the cage to the game mesh. The mesh is a guide for position, not something to copy facet by facet.
- Building the left door and seat, then mirroring them.
- Exporting flat and regular patches as exact bicubics. The part STEPs shrank from 1.3 GB to 470 MB.
- Zebra on every part. It showed a ripple on the horn button that the deviation numbers did not; that crown was refitted and its stripes are now straight.

## What didn't, and known limits

- **Overlapping parts.** Mating parts are separate solids that run into each other: spokes into rim, column through dash, seat runners up to 12 mm into the seat base. There are no bores, screw holes or clearances, so this is not ready to print or machine as an assembly.
- **Zebra is not perfect everywhere.** There is slight waviness on the A-pillar trims, a swirl at the two front notches of the roof lining, and small distortions near the round bulge on the dash top, the column shroud by the stalk, and the shifter knob.
- **Extraordinary points on creases.** 734 remain over all parts (`parts.csv` lists them), mostly on small or hidden pieces, but also on seats, headrests, doors and trim. Curvature is not continuous there.
- **Deviation.** 99% of the game mesh lies within 0.5 to 3 mm of most parts. The larger visible ones are the door trim (5.6 mm), headrests (4.9 mm), door rib panel (4.3 mm), dash panels (up to 4.6 mm) and seats (3.3 mm). A few small parts read higher (up to 17 mm) because their hidden ends were left off.
- **Left out.** Gauge glass, all printing and logos, stitching, the horn emblem, the ribbed label by the vents, ridges on knobs, grip ribs, and the cross seams on the seat bolsters.
- **Different from the game.** The 20 seat pleats are fuller, the 11 door flutes are parallel, and the speaker-style boss on the door is a true circle. Undersides and backs that the game leaves open are closed.
- **Thickness is a choice, not a measurement.** Leather 3 mm; stack, dash front, shroud and roof lining 2 mm; A-pillar trims 1.5 mm; boots and bands 1 to 1.5 mm; pads are 8 mm slabs.
- **Under the dash.** From a low angle there is a gap of up to 35 mm below the ends of the dash pad.
- **`section()` in `tk/itk.py`** returns nothing on open meshes. The build scripts use their own version.
