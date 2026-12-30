# Experiment 08: Peel P50, the whole car as parts you can build

> [!NOTE]
> **Result: the complete 1962 Peel P50 at 1:1 as CAD solids: body, door, glass, interior, wheels, suspension, steering, lights, trim, and a chassis designed to be welded at home.**
> 115 parts, 189 solids. Every one is closed and reads back from STEP as valid. Beside the CAD there is a print set for a 200 x 200 mm bed, a plywood buck for building the body by hand, a set of chassis plans and a build guide.
>
> Designed by the PYV team. The new [build guide](output/guide/BUILD_GUIDE.pdf) covers tools, budget, motor choices, every part and every step with pictures.

![](images/collage.jpg)

![](images/front_left.jpg)

| Rear | Open door |
|---|---|
| ![](images/rear_right.jpg) | ![](images/open_door.jpg) |
| **Exploded** | **Chassis** |
| ![](images/exploded.jpg) | ![](images/chassis.jpg) |
| **Body in 200 mm pieces** | **Plywood buck** |
| ![](images/print_pieces.jpg) | ![](images/buck.jpg) |

**Want to build one?** Start with the [build guide](output/guide/BUILD_GUIDE.pdf) and the [chassis plans](output/plans/peel_p50_chassis_plans_A3.pdf). The print pieces and the buck are release downloads.

## What is different from experiment 07

| 07 | 08 |
|---|---|
| Panels are sheets without thickness; print solids are meshes | Every part is a CAD solid with real wall thickness: 4 mm body, 3 mm glass, 2.5 mm tube |
| SolidCraft's thicken refused 3 mm walls | No thickening. The *cage* is solved again so that its limit surface lies t mm inside, once for each depth we need (11 skins from 8 mm outside to 23 mm inside). A wall is one closed skin minus the next |
| Interior parts ran into each other | All pairs of parts are intersected as solids, and the overlaps are fixed |
| Wheels were set dressing | Wheels, brakes, suspension, steering and frame are modelled, with the wheels tested at lock and bump |
| Print parts bigger than a printer | Cut into 200 mm pieces with pin holes and numbers |

## Size

The mesh was scaled to 1,370 mm over the bumpers.

| | This model | Published |
|---|---|---|
| Length over bumpers | 1,370 mm | 1,370 mm (used for the scale) |
| Width over bumpers | 1,060 mm | 1,040 mm |
| Height, unladen | 1,233 mm | 1,200 to 1,220 mm |
| Wheelbase | 1,044 mm | 1,200 mm in some sources |

The published 1,200 mm wheelbase does not fit the model's wheel positions at this length. We kept the model's. Published figures: [Wikipedia](https://en.wikipedia.org/wiki/Peel_P50), [RUMCars](https://www.rumcars.org/).

## How it works

![](images/stages.jpg)

1. **One closed skin** ([`skin_cage.py`](scripts/skin_cage.py), [`skin_fit.py`](scripts/skin_fit.py)): a box-shaped quad cage around the whole car, 1,640 quads, windows and wheel openings closed. Fitted to the mesh's vertices and written as 31 exact B-spline faces, one closed solid.
2. **Offset skins** ([`skin_inner.py`](scripts/skin_inner.py)): the same cage solved for a surface t mm further in. Wall thickness measured on the 4 mm skin: 3.5 to 4.5 mm, median 4.00.
3. **Body** ([`body.py`](scripts/body.py)): shell = outer minus inner. Belt plane splits it in two mouldings with a bolted flange. Door, windows, wheel wells, engine bay, rear tunnel and foot pan are cut or added as solids.
4. **Chassis** ([`chassis.py`](scripts/chassis.py)): a ladder frame of 40 x 30 and 30 x 30 box tube under the floor, front A arms, trailing arm at the back, so the whole running gear works without the body.
5. **The rest** ([`trim.py`](scripts/trim.py), [`interior.py`](scripts/interior.py)): shapes measured on the game model. The backs, wall thicknesses and fixings are ours.
6. **Clash test** ([`clash.py`](scripts/clash.py), [`motion.py`](scripts/motion.py)): every pair intersected, then the front wheels at 0, 22 and 30 degrees each way, level and 25 mm up and down, and the rear wheel 25 mm up and down.
7. **Print set** ([`slice_bed.py`](scripts/slice_bed.py)), **buck** ([`buck.py`](scripts/buck.py), [`buck_extra.py`](scripts/buck_extra.py)), **plans** ([`plans.py`](scripts/plans.py)): made from the same solids, so a change in the CAD reaches all three.

## Numbers

| Check | Result |
|---|---|
| STEP read back | 115 of 115 parts, and the full car with 189 solids: all valid |
| Distance from the mesh's outside vertices to the finished body, above the belt | median 0.6 mm, 90 % within 7.1 mm |
| Same, below the belt | median 2.0 mm, 90 % within 16 mm |
| Overlaps, first run | 75 pairs, up to 59 cm3 |
| Overlaps now | 4 pairs, each under 0.25 cm3: badge on bonnet, seat strap on floor, rubber boot on the frame, wiper arm in its blade |
| Print set for a real build | 265 pieces, 25.3 litres, biggest side 195 mm |
| Display-only print set | 208 pieces, biggest side 196 mm |
| Print files opened again | all 473 fit the bed and start flat. 472 are watertight. One display-frame piece (`M1_02`) has edges that touch, which slicers normally repair |
| Buck, put together on screen | 32 ribs, no overlap, all inside six 1,220 x 2,440 sheets |
| Glass patterns, unrolled | stretch under 0.5 % |

The large distances above the belt are mostly places where we changed the shape on purpose or the mesh has something the skin does not: the headlamp bore, gutters, the door edge and the window frames.

## What went wrong, and what we changed

| # | Mistake | How it showed | Fix |
|---|---|---|---|
| 1 | Print meshes were made with the exporter's default tolerance, which is relative to the part | The belt strip was up to 2.7 mm off its own CAD, and looked like it ran into the body | Our own mesher with an absolute 0.02 mm tolerance and a small angle step for every part over 330 mm |
| 2 | Volume from the CAD kernel was wrong, even negative, on the big trimmed faces | A good door looked broken | Volume is taken from the closed mesh |
| 3 | Seat cushions were extruded to the wrong side | They sat 430 mm beside the seat. The solids were all "valid" | Look at every group in a picture |
| 4 | Damper bolts were drawn vertical, the damper eyes are horizontal | Only when we drew the plans | Clevis plates across the eye |
| 5 | A 42 mm bearing was called up for a 35 mm bore | Writing the parts list | Hub tube and bearing changed together |
| 6 | Front arm tube ran through its own bracket, and through the tie rod | Clash test | Arm bent, tie rod raised. The new height also reduces steering while the wheel moves up and down |
| 7 | Slots of the buck met too high where the surface slopes | 7 mm overlap at the nose, in the virtual assembly | Both ribs take the slot height from the same point |
| 8 | The brake pedal hung from the thin parcel shelf | Looking at the picture of the bare chassis: the pedals floated | A steel hoop, bolted through the floor to the frame ([`hoop.py`](scripts/hoop.py)) |
| 9 | The chain line had never been tried with a real motor | Placing a 1.8 kW motor in the car for the guide: the chain ran into the brackets of the rear arm | Sprocket moved 38 mm outwards, motor hung under its plate, tested with the wheel up and down ([`drive.py`](scripts/drive.py)) |
| 10 | Triangles of a thin overlap were counted by volume only | Harmless contact looked like a clash | Overlap is judged by thickness (2 x volume / area) |

**Drawing the plans found faults that all geometry checks had passed.** A valid solid says nothing about whether a bolt can go in.

## What has not worked (yet)

- **It has been checked in CAD only.** Nothing has been printed, cut, welded or driven, and no engineer has reviewed the chassis, brakes or steering. There are two hand calculations: bending of the main rails, and the pedal hoop. The guide has a section with checks before the first drive.
- No motor, exhaust, chain guard, fuel or battery system is modelled. The guide compares five motor options. The chassis is our own design and does not copy the original Peel frame.
- **Underside and sills are only roughly like the mesh**, and the lower door area has soft dents you can see in the zebra picture.
- **The shoulder and bonnet edges are rounder** than in the game mesh.
- **The parting lines of the printed body ignore the design.** They are straight grid cuts, not hidden along the body lines.
- 44 of the 265 pieces need noticeable supports.
- The display frame's tubes have no pin holes because the walls are too thin.
- Hinges, latch and rear handle are simple shapes. Screws, cables, wiring and brake lines are in the guide's lists but not modelled.
- Only one CAD kernel (OpenCASCADE) has checked the STEP files. The second program we used in 07 was not available this time.
- Left out from the game model: roll cage and race parts, gauges, bonnet scoop, number plates.

## Files

**In this folder**
- [`output/plans/`](output/plans/): chassis plans, ten A3 sheets as one PDF, one DXF per sheet, and all plate parts 1:1 in `plates_1to1.dxf`
- [`output/guide/`](output/guide/): the build guide as PDF
- [`output/cad/`](output/cad/): STEP of the outer skin, the chassis with running gear, the interior, and lights with trim
- [`output/cages/`](output/cages/): the skin cage as `.json` and `.blend`
- [`output/parts.csv`](output/parts.csv): all 115 parts with material, how to make them, volume and size
- [`qa/`](qa/): clash and motion logs, print manifest, buck log
- [`input/`](input/): the painted body from the game model in mm

**Release downloads** (too big for git)

| File | What is in it |
|---|---|
| `peel_p50_exp08_print_parts_200x200.zip` | all printable pieces, piece map, manifest |
| `peel_p50_exp08_buck.zip` | plywood buck, flat panels, glass patterns, templates |
| `peel_p50_exp08_cad.zip` | STEP of the full car, the body and every single part, the `.blend`, the plans |

Axes: +x = the car's left, -y = front, z up, ground at z = 0. Millimetres.

## How to run it

The scripts read `P50_WORK` (working folder) and `P50_OUT` (results) from the environment. Order: `dump`, `skin_cage`, `skin_fit`, `skin_inner`, then `trim`, `body`, `chassis`, `interior`, `hoop`, then `clash`, `motion`, `export_step`, `slice_all`, `check_print`, `maps`, `buck`, `buck_check`, `buck_extra`, `plans`, `scene`, `scene2`, then `surf`, `collage`, `welds`, `drive`, `tools3d`, `guide_pics` and `guide` for the pictures and the build guide. [`scripts/README.md`](scripts/README.md) has the arguments. We have not run the whole chain again from an empty folder.
