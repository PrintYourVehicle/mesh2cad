# Experiment 07: Lamborghini Miura P400, one continuous skin and the full car

> [!NOTE]
> **Result: the outer body is now cut from one smooth surface, and the car has its interior, lights, vents, trim and glass.**
> Body lines and zebra stripes run across every panel gap instead of restarting at it. The eight panels are 307 B-spline faces instead of 1,418, and their
> STEP files take 7 MB instead of 57 MB. SolidCraft 0.76 opens every panel with nothing left out.
>
> **What it costs, and what is not done:**
> - The panels follow the game mesh **less closely** than experiment 06 (99 % within 2.1–5.7 mm, against 1.0–3.0 mm). That is a deliberate trade for smoothness.
> - Zebra is better, not production-car quality. Along the test lines, three of the five bonnet lines have *more* small bumps than before.
> - There are **no 3 mm CAD solids** this time, only print STLs and zero-thickness NURBS sheets.
> - Two lines are softer than in the game mesh: the bonnet crease beside the fender, and the body line just behind the door.
> - There are no wheels, brakes, suspension or underbody. **The wheels in the pictures are set dressing**, not part of the rebuild.

![](images/2_character_lines/paint_01_front_three_quarter.jpg)

| Game mesh, quad cage, NURBS, finished car | Rear |
|---|---|
| ![](images/1_mesh_to_nurbs/09_front34_four_stages_in_one.jpg) | ![](images/2_character_lines/paint_04_rear_three_quarter.jpg) |

All pictures are in [`images/`](images/). Quick look: [exterior](images/0_overview_exterior.jpg), [interior](images/0_overview_interior.jpg).

**Want to do another car?** Start with the [`full-car-rebuild`](../../skills/full-car-rebuild/SKILL.md) skill. It turns this experiment into a list of stages, and says which scripts fit any car and which only the Miura.

## Why this experiment

Experiment 06 was well received, and the feedback was specific:

| Feedback on 06 | Cause we found | What 07 does |
|---|---|---|
| Body lines drop out: a line leaves the nose and is picked up again on the fender, and drops off the lip at the fender | Each panel was fitted alone, and the fender's crown crease stopped one row before the headlight | One cage for the whole outer skin. Lines are rows of that cage from nose to tail, and panels are cut out afterwards |
| Wobbly zebra lines | Creases with control points 200 mm apart; the fit followed the flat facets of the game mesh | No creases in the skin. The fit uses the mesh's *vertices* only and minimises the change of curvature |
| Edge continuity | Two neighbours had two different surfaces. The STEP exporter also turned soft creases into kinks | Both sides of a gap are the same surface. The control net is written out directly, so inside a face there is nothing to interpolate |
| The headlight is not a proper oval | 13 rim points, up to 5.9 mm off an ellipse | One smooth closed curve is the edge itself, within 1.2 mm of an ellipse |
| The recess in the centre of the nose is missing | It was left out | A 1.4 mm groove with sloped sides and a flat floor, from the cowl to just above the badge |
| Model the window channels | They were not attempted | Channels, seals, chrome and glass as separate CAD parts |

## Results

### Smoothness, experiment 06 against 07

![](images/7_compare_06_vs_07/01_zebra.png)

| Check | 06 | 07 |
|---|---|---|
| Angle between the panels across a shut line, median / 95th percentile: front clam to door | 1.31° / 6.64° | **0.06° / 0.93°** |
| door to cabin | 1.71° / 5.65° | **0.24° / 0.68°** |
| cabin to rear clam | 2.05° / 3.03° | **0.06° / 0.21°** |
| Width of those gaps | 8.2–13.3 mm | **4.0 mm** |
| Edges *inside* the panels with an unwanted kink of 0.1–5° (measured by SolidCraft) | 29.9 m | **1.9 m** |
| Curvature variation along 11 test lines, per metre | 0.206 | **0.129** (−37 %) |
| Curvature bumps along the same lines, per metre | 3.8 | **2.7** (−30 %) |

- Curvature variation is lower on all 11 lines. Bumps are fewer on seven, equal on one (side, z = 450) and **more on three bonnet lines** (x = 100, 250 and 550 mm: 3, 6 and 5 bumps against 1, 4 and 3).
- We found no CAD file of a production car to measure, so there is no side-by-side with a real one. Published surfacing figures ask for 0.05–0.2° across an edge; most
  of our edges meet that, and the 1.9 m above do not.
- Details: [`qa/zebra_numbers.json`](qa/zebra_numbers.json), [`qa/gaps.json`](qa/gaps.json), [`qa/solidcraft/`](qa/solidcraft/).

### The spots the feedback named

| Nose to fender: the cage | The same place: the surface |
|---|---|
| ![](images/3_flagged_spots/01_nose_to_fender_line_cages.jpg) | ![](images/3_flagged_spots/02_nose_to_fender_line_surface.jpg) |
| **Fender lip** | **Headlight opening against an ellipse** |
| ![](images/3_flagged_spots/03_fender_lip.jpg) | ![](images/3_flagged_spots/04_headlight_outline.jpg) |
| **Recess in the centre of the nose** | **Stripes across the panel gaps** |
| ![](images/3_flagged_spots/05_centre_recess.jpg) | ![](images/3_flagged_spots/06_panel_gaps_zebra.jpg) |

### How sharp the character lines are

![](images/3_flagged_spots/08_line_sharpness_chart.png)

The angle between the surface 25 mm to one side of a line and 25 mm to the other:
- **Body line, nose to tail: it runs without a break** and follows the game mesh within a few degrees along the nose, the front fender and the door.
- **Just behind the door it goes soft:** about 20° where the mesh has about 30° (around 2,900 mm behind the nose).
- **The bonnet crease beside the fender is about half as sharp as it should be:** about 14° in the mesh, 9° in 06 and 7° in 07. No row of the skin cage runs along it.
  [Close-up](images/3_flagged_spots/07_bonnet_crease_too_soft.jpg).

### Panels

| Panel | Faces | Surface → mesh p50 / p99 / max (mm) | Mesh → surface p99 / max (mm) | p99 in 06 (mm) | 3 mm print STL |
|---|---|---|---|---|---|
| front clam | 42 | 0.34 / 5.65 / 26.0 | 3.51 / 6.8 | 3.02 | 5,028 cm³, 18 crossing pairs |
| cabin | 57 | 0.29 / 2.14 / 9.0 | 2.00 / 5.3 | 1.09 | 1,841 cm³, 86 crossing pairs |
| rear clam | 75 | 0.40 / 3.74 / 8.2 | 4.97 / 11.2 | 1.68 | 3,555 cm³, 3,250 crossing pairs |
| tail panel | 3 | 0.12 / 3.70 / 9.2 | 2.70 / 8.6 | 0.97 | 1,770 cm³, 44 crossing pairs |
| door (right is its mirror) | 15 | 0.26 / 2.43 / 6.3 | 3.05 / 7.3 | 1.16 | 1,720 cm³, 1,216 crossing pairs |
| sill (right is its mirror) | 50 | 0.32 / 2.74 / 6.2 | 2.57 / 4.9 | 1.22 | 1,773 cm³, 34 crossing pairs |

- Same measure as in 06: even sampling, both directions, against the game mesh with its fake rolled edges peeled off.
- The front clam's 26 mm is the lip inside the mouth. The peeled target has no lip there; the original model has.
- Every panel is one valid sheet by OpenCASCADE's check, and its only open edges are the outline and the real openings. The door is two sheets: see "What has not worked".
- The clams and the cabin are printed in halves. The table shows the left half.
- All print STLs are watertight, with walls 2.96–2.98 mm thick (median) and never deeper than 3.6 mm. The rear clam's crossing triangles sit almost all at two small notches:
  at its lower rear corner below the tail light, and in the corner of the tail-panel recess (see "What has not worked").
- Assembled size: 4,359 mm long and 1,777 mm wide (published: 4,360 and 1,760).

### The rest of the car

| | Parts | Notes |
|---|---|---|
| [Interior](output/interior/) | 177 | Seats, dash, gauges, console, steering, pedals, doors, trim. SubD cages, one NURBS face per quad. [Its own write-up](output/interior/README.md) |
| [Lights, vents, windows, trim](output/exterior_details/) | 188, plus 18 race-kit parts and 48 roof-slot cutters | Closed CAD solids: lamps with lenses and housings, grilles, engine louvres, window channels, seals and glass, badges, exhaust. [Its own write-up](output/exterior_details/README.md) |

| Driver's seat | Interior alone |
|---|---|
| ![](images/4_interior/01_driver_seat_view.jpg) | ![](images/4_interior/07_interior_alone.jpg) |
| **Nose** | **Tail** |
| ![](images/2_character_lines/paint_18_nose_edge.jpg) | ![](images/2_character_lines/paint_08_rear.jpg) |
| **Side, zebra** | **Interior, taken apart** |
| ![](images/2_character_lines/zebra_03_side.jpg) | ![](images/6_interior_exploded/01_exploded_front.jpg) |

## How it works

1. **One cage for the whole outer skin** ([`master.py`](scripts/skin/master.py)): 2,024 points and 1,908 quads, half plus mirror, with no creases. Rows follow the
   body lines and pass straight under the places where the panels will be cut.
2. **Fair fit** ([`mfit.py`](scripts/skin/mfit.py)): only the game mesh's vertices are targets, outliers lose weight, and the smoothing term punishes *change* of curvature.
   A flat facet between two vertices is not a target. The front corner was refitted with stronger smoothing after zebra showed a wave below the headlight
   ([`mfit_D.py`](scripts/skin/mfit_D.py), [`blend.py`](scripts/skin/blend.py)). The skin is then frozen.
3. **Large exact faces** ([`nurbs.py`](scripts/panels/nurbs.py)): in a regular area, a Catmull-Clark cage *is* the control net of a bicubic B-spline. So a whole door side is one face.
   Only cells beside irregular points become single interpolated patches.
4. **Trim curves on the skin** ([`mkcurves.py`](scripts/panels/mkcurves.py), [`quadopen.py`](scripts/panels/quadopen.py)): every outline is a fair curve through the mesh's edge. A shut line is
   one centre curve, moved 2 mm to each side.
5. **Cut in (u, v)** ([`uvtrim.py`](scripts/panels/uvtrim.py), [`panels.py`](scripts/panels/panels.py)): curves are taken into the face's own parameters, and cells that lie on the panel are kept.
6. **Flanges, lips and the nose recess** ([`details.py`](scripts/panels/details.py)) are strips that start on the trimmed edge itself.
7. **Roof, pillars, window frames, sills and the rear frame** are small pole-free grids of their own. Their joining edge is laid on the skin, and *that edge* is then used as the skin's
   trim curve ([`joinedges.py`](scripts/panels/joinedges.py)), so the two meet without a gap.
8. **Sew** ([`assemble.py`](scripts/panels/assemble.py)) and count the loops of open edges. Every loop must be an outline or a real opening.

## What went wrong, and what we changed

| # | Mistake | How it showed | Fix |
|---|---|---|---|
| 1 | Our first zebra number compared the surface with a blurred copy of itself | It rated 07 no better than 06, because it counts true curvature and the new lips as errors | Count bumps and variation of curvature along lines, leaving out edges and openings |
| 2 | Ten points on the nose's centre line had an unwelded twin | An open slit up to 3 mm wide down the nose | [`weld.py`](scripts/skin/weld.py), and a check for doubled points |
| 3 | The two sides of a shut line were swapped | Panels overlapped by 4 mm | Side is taken from the panel's own outline |
| 4 | Two curves of a joint had vertices in different places | Hairline cracks after sewing | Neighbours' vertices are passed on, and each edge is split at them |
| 5 | The exhaust notches were smoothed over, and a first fix did not cut because the curve stopped short of the arch edge | 114 mm "deviation" on the rear valance | Shorter smoothing span, and the curve now runs into the arch edge |
| 6 | The mouth lip turned up at the ends and stopped 5 mm short in the middle | The round lamps were covered and light showed over the grille | Lip rebuilt against sections of the original model |
| 7 | Sparse curve points next to a tight corner | A 1.4 mm swing in the recess floor's edge. SolidCraft rejected the face; OpenCASCADE called it valid | Point spacing may only grow gradually away from a corner |
| 8 | A joint on the sill was 0.07 mm off with a 0.05 mm sewing tolerance | A 460 mm crack that we had first counted as "an opening" | Tolerance 0.12 mm. Compare each loop's place with the mesh's own openings, not only the number of loops |
| 9 | Print meshes were welded by distance | Folded slivers, two broken solids | Weld by the CAD model's shared edges instead ([`print_surface.py`](scripts/print/print_surface.py)) |
| 10 | Control rows of the rear clam crossed at two corners | The sheet folded over itself there. No CAD check complained; the 3 mm solid came out open and 60 mm deep | Points spread by hand ([`fix_rear_corners.py`](scripts/sheets/fix_rear_corners.py)), and [`foldq.py`](scripts/check/foldq.py) counts folds in every grid |
| 11 | Beside the tail lights the flat rear face has a corner where the bevel next to it runs through smoothly | A slit up to 2 mm wide and 400 mm long on each side, and a second one 0.4 mm wide above. They open at the outline, so counting loops missed them. The print check found them | Neighbouring edges are fitted to each other before sewing (`close()` in [`assemble.py`](scripts/panels/assemble.py)), and [`slitq.py`](scripts/check/slitq.py) looks for open edges that run side by side |

## What worked

- **One skin, cut afterwards.** It fixed body lines, edge continuity and uneven gaps at the same time. We would start here for the next car.
- **Vertices as targets, not facets**, with smoothing on the change of curvature.
- **Reading the panels with a second CAD program.** SolidCraft's command-line version found faces with bad edges that OpenCASCADE's validity check had passed.
- **Making the print solid as a test.** Two faults that both CAD programs accepted showed up only when the panel was given a thickness.
- **Splitting by zone.** The interior, the lights and vents, and the tool research were made in parallel. The outer skin had one owner.

## What has not worked (yet)

- **Fit.** Up to 5.7 mm at p99, for example where a crisp fold of the mesh was rounded: the rear rail and crest are rounder than the original.
- **Two soft lines:** the bonnet crease and the body line behind the door, measured above. Both need rows of their own in the skin cage and a new fit, and then the panels cut again.
- **Bumps on the bonnet** along three test lines, as listed above.
- **1.9 m of small kinks**, mostly on the cabin (0.8 m), the rear clam (0.6 m) and one sill (0.5 m).
- **Joint tolerances.** The rear clam's worst edge lies 0.23 mm off its face. The CAD programs accept that as tolerance, but it is not a 0.001 mm joint.
- **Small notches in the rear clam.** A V-shaped notch 33 mm long and up to 2.8 mm wide is open at each lower rear corner, below the tail light, and one of 3 mm in each corner of the tail-panel recess.
  We found them with a better check after the panels were finished. The print solid is closed all the same, but most of its 3,250 crossing triangle pairs are there.
- **One tiny fold.** The cabin's lower windscreen edge has a fold of less than 1 mm near x = 370. The door's window-bar sheet has two short slits (13 and 5 mm) at its ends.
- **No 3 mm CAD solids.** SolidCraft's thicken refused the experiment 06 panels, and we did not solve it here. Print from the STLs.
- **The door's rear window bar is a separate sheet** lying on the door. In the print STL it is fused with the door, but about 1,200 triangle pairs cross at its two ends. Most slicers repair that.
- **SolidCraft's edge check did not run on two trim files.** It opens the nose and rear parts without leaving a face out, but the check stops at 4,096 edges per body and 64 bodies per file.
- **Small details left out:** the raised rim round the bonnet vent (2–4 mm), 1.5–4 mm steps at the rear seams, the 3 mm tail-light bezel. The roof vent slots are not cut; cutters for them are supplied.
- **Clearances.** The roof lining overlaps the 3 mm roof by up to about 1 mm, and the A-pillar trims by 0.75 mm. Interior parts run into each other where they mate. This is a model of a car, not a set of parts ready to bolt together.
- **The skin's layout is specific to this car.** `master.py` was written for the Miura by hand.

## Files

**In this folder**
- [`output/panels/`](output/panels/): one STEP per panel, and `miura_p400_exp07_body_NURBS_assembly.step` with all eight in place.
- [`output/miura_p400_exp07_body.blend`](output/): the skin cage and the grid cages with live subdivision, the trim curves, and the finished panels.
- [`output/cages/`](output/cages/) and [`output/curves/`](output/curves/): the same cages and curves as plain JSON.
- [`output/interior/`](output/interior/): all 177 interior cages in one `.blend`, and `parts.csv`.
- [`input/`](input/): target meshes, the starting curves and the grids before they were laid on the skin.

- [`images/`](images/): all pictures, with a list.

**Release downloads** (too big for git)

| File | What is in it |
|---|---|
| `miura_p400_exp07_print_stl.zip` | 3 mm print solids of every outer panel, 11 STL files: clams and cabin in halves, doors and sills left and right |
| `miura_p400_exp07_full_car_blend.zip` | the whole car with materials, one `.blend` |
| `miura_p400_exp07_exterior_details.zip` | lights, vents, windows and trim: nine STEP files and a `.blend` |
| `miura_p400_exp07_interior_step.zip` | the interior as one STEP, 177 named parts |
| `miura_p400_exp07_interior_parts.zip` | every interior part on its own: cage, surface, solid, checks and picture |

The outer panels' STEP files are in this folder, not in the release.

All files are in millimetres in experiment 06's axes (+x = the car's left, −y = front, z up), so they load in place.

## How to run it

```bash
bash scripts/run_all.sh /path/to/empty/folder     # curves -> cut -> sew: STEP, BREP and mesh per panel, about 10 minutes
```

This starts from the frozen skin ([`output/cages/master_skin.json`](output/cages/)). We ran it in a clean folder and got the same surfaces. The skin fit (`scripts/skin/`) is included as it was
used, but was not run again from zero.

In that folder, afterwards:
- `python print_surface.py door_left ...`, then `bash thicken_all.sh` for the print solids (4 GB of memory and 5–15 minutes each);
- `python to_blend.py body.blend` for the cages, and `python fullcar.py details.blend interior_cages.blend car.blend front rear` for the car and its pictures;
- `python devq.py` for the deviation. `gapq.py`, `zq.py` and `heroes.py` compare with experiment 06 and need its cages copied to `out/<panel>_06.json`.

The scripts for the interior and the exterior details keep the paths of the machine they ran on; change them first.
