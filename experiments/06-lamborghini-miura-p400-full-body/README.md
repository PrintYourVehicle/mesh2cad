# Experiment 06: Lamborghini Miura P400, the whole body with the experiment 05 method

> [!NOTE]
> **Result: the whole outer body as SubD cages, NURBS sheets, 3 mm CAD solids and 3 mm print solids.** There are eight panels:
> front clam, cabin, rear clam, tail panel, both doors and both sills. Together they make **1,418 quads**, and every NURBS sheet is sewn and valid.
> Blender reads every cage the same way we evaluate it (max difference 0.2 mm), and SolidCraft's Blender reader accepts all eight. Assembled, the panels match the
> published length to 2 mm and the supplied blueprint's side and plan views closely ([overlays](#the-whole-car-against-the-blueprint)).
>
> **Not everything is as clean as experiment 05's hood.**
> - The two clams fit the game mesh to p99 1.7 mm (rear) and 3.0 mm (front), against about 1 mm on the small panels. Most of the front clam's error is chord sag across
>   the game mesh's long flat facets.
> - The front clam has 24 poles, all at the corners of the rings round its openings, in flat surface. The doors have 6, which their shape makes unavoidable.
>   No panel has a pole on a crease except the doors.
> - Every 3 mm CAD solid is valid, but OpenCASCADE flags self-intersecting faces in each one: 9 to 254. The print STLs are watertight with few or no
>   intersecting triangles, so print from those.

![](images/01_assembled_hero.png)

<img width="3012" height="1012" alt="22_panel_cabin" src="https://github.com/user-attachments/assets/baccac1f-c2f7-499c-ac52-774cedc30f1c" />
<img width="3012" height="1012" alt="21_panel_rear_clam" src="https://github.com/user-attachments/assets/41929c68-5660-4a18-ad06-cafa95098bf7" />
<img width="3012" height="1012" alt="20_panel_front_clam" src="https://github.com/user-attachments/assets/9cd3d6d2-01cf-445a-8801-2bdc5bc2d2a7" />
<img width="2406" height="1745" alt="11_tri_quad_subd_nurbs" src="https://github.com/user-attachments/assets/b3501860-09e9-465d-8baa-1392beee63fe" />
<img width="1600" height="1086" alt="10_overhead_patches" src="https://github.com/user-attachments/assets/99ee13bf-1aa4-462b-9bfc-4d6b785575d5" />
<img width="1600" height="1086" alt="09_door_cabin_cage" src="https://github.com/user-attachments/assets/781638fd-13fe-4665-b726-9e03e9df5921" />
<img width="1600" height="1086" alt="08_tail_cage" src="https://github.com/user-attachments/assets/2c5f2497-5ff3-4ba5-9872-a4a4291f592d" />
<img width="1600" height="1086" alt="07_nose_patches" src="https://github.com/user-attachments/assets/059a8ba5-2efa-43ce-b67a-ae1b1b00748c" />
<img width="1600" height="1086" alt="06_rear_low" src="https://github.com/user-attachments/assets/e976529c-d174-4813-aa53-54098cc1353d" />
<img width="1600" height="1086" alt="05_front_low" src="https://github.com/user-attachments/assets/34fa6da6-08e3-4f91-a415-d551c9b10086" />
<img width="1600" height="1086" alt="04_top_down" src="https://github.com/user-attachments/assets/eb7a05d8-5436-4679-9b24-2f952757f20e" />
<img width="1600" height="1086" alt="03_side_profile" src="https://github.com/user-attachments/assets/53817e57-e61b-4631-929c-0bf63c3d0372" />
<img width="1600" height="1086" alt="02_rear_three_quarter" src="https://github.com/user-attachments/assets/f927c510-cbc6-43dd-b40d-e40ebd920cc0" />
<img width="1600" height="1086" alt="01_front_three_quarter" src="https://github.com/user-attachments/assets/5699ff71-5560-4c4f-a9ac-551d994f8831" />
<img width="3012" height="1012" alt="25_panel_sill_left" src="https://github.com/user-attachments/assets/7ea652e5-6f2b-46cd-892e-b5d9390bff81" />
<img width="3012" height="1012" alt="24_panel_door_left" src="https://github.com/user-attachments/assets/368db3f9-96bd-45e8-9619-5149ba44f6e6" />
<img width="3012" height="1012" alt="23_panel_tail_panel" src="https://github.com/user-attachments/assets/9ddc404b-6fb4-42c4-be32-0bda1d9cb143" />




## Why this experiment

Experiment 05 made one clean part, the GT3 hood. This time we used the same method on every outer panel of a whole car: plain grid,
lines edge to edge, doubled lines at folds, crease targets checked by height, a held layout during the fit, cage thickening for CAD,
and SDF thickening for print. We used the Miura P400 from [experiment 02](../02-lamborghini-miura-p400-body-panels/). Its panels have
everything the hood didn't:
- openings of every shape: the bonnet vent, the chin slot, the headlight pods and the tail lights;
- a cabin with window frames;
- clams that wrap three sides of the car;
- doors with a hollow window frame;
- a very low-poly source mesh.

We used the supplied blueprint (side, plan, front and rear views) and the published dimensions (length 4,360, width 1,760,
height 1,060, wheelbase 2,500 mm) as a check on the assembled result.

## Results

| Panel | Quads | Poles (all / on creases) | Quads < 40° | Surface → mesh p50 / p99 / max (mm) | Mesh → surface p99 / max (mm) | Blender vs ours max (mm) | 3 mm print STL (volume, self-intersecting triangle pairs) | 3 mm CAD solid (volume, BOP self-intersecting faces) | CAD wall p5 / p50 (mm) |
|---|---|---|---|---|---|---|---|---|---|
| front clam | 394 | 24 / 0 | 38 | 0.40 / 3.02 / 7.46 | 3.16 / 6.35 | 0.002 | 9,914 cm³, 76 | 9,877 cm³, 224 | 2.70 / 2.95 |
| cabin | 116 | 0 / 0 | 4 | 0.23 / 1.09 / 2.77 | 1.09 / 2.25 | 0.0 | 3,654 cm³, 12 | 3,620 cm³, 88 | 2.88 / 2.92 |
| rear clam | 510 | 2 / 0 | 36 | 0.27 / 1.68 / 4.67 | 1.77 / 6.10 | 0.018 | 7,157 cm³, 28 | 7,153 cm³, 141 | 2.84 / 2.97 |
| tail panel | 30 | 0 / 0 | 0 | 0.13 / 0.97 / 2.19 | 0.93 / 2.30 | 0.001 | 1,758 cm³, 0 | 1,733 cm³, 9 | 2.69 / 2.95 |
| door (left; right is its mirror) | 109 | 6 / 6 | 23 | 0.21 / 1.16 / 5.08 | 1.27 / 5.07 | 0.0 | 1,708 cm³, 76 | 1,703 cm³, 254 | 2.90 / 2.96 |
| sill (left; right is its mirror) | 75 | 0 / 0 | 5 | 0.21 / 1.22 / 2.56 | 1.23 / 2.56 | 0.2 | 1,762 cm³, 2 | 1,754 cm³, 27 | 2.87 / 2.97 |

What the columns mean and how they were measured:
- **Deviation** is uniform-area sampling, measured both ways against the target mesh. The target is the game mesh with its fake rolled edges peeled (see below).
- **Blender vs ours** compares Blender's Catmull-Clark of the `.blend` (quality 6) with our own evaluator.
- **NURBS sheets** are one B-spline face per quad, sewn at 0.01 mm. In every panel the free edges are exactly the cage's open edges, and the sheet is within 0.22 mm of the limit surface.
- **The CAD solid** is the cage thickened into a closed SubD cage, then one B-spline face per quad. It is valid by BRepCheck and reads back from STEP.
  "BOP" is OpenCASCADE's self-intersection check.
- **The print STL** comes from SDF thickening of the limit surface. The outer surface is exact, and every one is watertight. The two clams and the cabin are thickened in
  halves for resolution, so each prints as two pieces. All numbers are in [`qa/`](qa/).

| Front clam | Rear clam |
|---|---|
| ![](images/10_front_clam_cage.png) | ![](images/11_rear_clam_cage.png) |
| **Cabin** | **Door** |
| ![](images/12_cabin_cage.png) | ![](images/13_door_left_cage.png) |
| **Sill** | **Tail panel** |
| ![](images/14_sill_left_cage.png) | ![](images/15_tail_panel_cage.png) |

Blue lines are cage edges and magenta lines are creases, drawn over the shaded limit surface. The layouts on each panel's flat map are
[front clam](images/10_front_clam_layout_flat_map.png), [rear clam](images/11_rear_clam_layout_flat_map.png),
[cabin](images/12_cabin_layout_flat_map.png), [door](images/13_door_left_layout_flat_map.png),
[sill](images/14_sill_left_layout_flat_map.png) and [tail panel](images/15_tail_panel_layout_flat_map.png).

## The whole car against the blueprint

![](images/03_blueprint_side_overlay.png)
![](images/04_blueprint_plan_overlay.png)

Our panels are drawn in colour over the supplied blueprint (grey). The blueprint is scaled so its length is the published 4,360 mm.
The arches, the door cut, the windscreen, the roof line, the nose and the plan shape all line up.

| | ours (mm) | published (mm) | difference |
|---|---|---|---|
| length | 4,358 | 4,360 | −2 (0.0 %) |
| width | 1,775 | 1,760 | +15 (+0.9 %) |
| height (roof above the ground plane) | 963 | 1,060 | −97 (−9.2 %) |
| distance between the arch-circle centres | 2,561 | wheelbase 2,500 | +61 |

- **Length and width:** the source model was scaled to the real length in experiment 02, and the width came out 20 mm wide then. It is still 15 mm wide.
- **Height:** the blueprint itself, scaled to 4,360 mm long, is only 911 mm tall, so the model follows the drawing rather than the published figure.
  The published 1,060 mm probably includes tyres at full height and the car's real ride height.
- **Wheelbase:** the circles are fitted to the arch openings, not to the wheels, so their spacing is not exactly the wheelbase. In the side overlay, the blueprint's
  wheels sit centred in our arches.

More views: [assembled, six views](images/02_assembled_views.png).

## What we did, panel by panel

The method is experiment 05's. These were new for a whole car:

1. **Peel the fake thickness first.** The game mesh rolls every panel edge down by 2–6 mm to fake sheet thickness. We peel
   these rolls off before fitting ([`peel_edges.py`](scripts/layout/helpers/peel_edges.py) for 6 mm, plus per-panel versions that peel only where a roll
   really exists: [cabin](scripts/layout/helpers/cabin_peel.py), [door](scripts/layout/helpers/door_peel.py),
   [sill](scripts/layout/helpers/sill_peel_edges.py)). On the tail panel, a 5 mm roll spread over a 28 mm cage strip had caused 2–3 mm errors
   and broke the 3 mm solid. As a result, the panel gaps are 3–4 mm wider than the game mesh's.
2. **Lay the grid out on a flat map of the panel** ([`layout.py`](scripts/layout/layout.py)). Each panel half is flattened with LSCM, and the layout
   is drawn there: named nodes snapped to the outline or to a measured feature chain, edges along the outline, along a chain or straight,
   and four-node patches filled by a Coons grid. The half is then mirrored and welded. The panel scripts are in [`scripts/layout/panels/`](scripts/layout/panels/).
   The door is not a disc, so it uses a 3D version ([`door_layout3d.py`](scripts/layout/door_layout3d.py)).
3. **Symmetric targets.** Each target is compared with its own mirror image. The peel had eaten a 30 mm strip at one front arch corner only,
   so the front clam's target is built from its good half.
4. **Check the surface for self-intersections**, not only its distance to the mesh ([`selfx_surf.py`](scripts/check/selfx_surf.py)). Two of the
   front clam's layouts fitted within a few mm but folded over themselves in thin rings.
5. **Mirror the left door and sill** for the right side (exact mirrors of the game's right-hand panels).

### Front clam (394 quads): the hardest one

The bonnet, both front wings, the nose, the chin, both headlight pods, the bonnet vent and the chin slot are all one panel.
- It is an L-shaped grid with cells removed for the openings and rings round them.
- **Crown** (28° fold) and **valley** (12°): semi-sharp creases, each with a support line beside it.
- **Nose edge and chin lip:** sharpness-3 creases.
- **Headlights:** two creased rings, one for the pod rim and one for its flange.
- **Vent:** a creased crest 6 mm outside its edge.

Full notes: [`notes/front_clam_NOTES.md`](notes/front_clam_NOTES.md).

![](images/20_front_clam_sections.png)

Sections in grey (mesh) and blue (fit): across the crown and valley at y = −1250 and −900, along the vent's centre bar, and at the
mouth end. Most of the remaining error is where the mesh kinks between 100–300 mm facets (chord sag).

### Rear clam (510 quads)

The rear clam is the two rear wings plus the cross-bars and the rear frame.
- **One grid.** Rows run along the wing and round under the car into the valance.
- **The bars' lines continue across the wing** and become the arch's flare, fold and flange ring.
- **One creased line wraps the rear face:** top fold, then rear corner, then the side fold of the rear opening.
- **Openings are cells left out.**
- **Only 2 poles:** one per side, at the lip corner over the middle bar, where a wall wraps a sharp vertical corner. Both creases stop one node short of it.
- **Worst spots** (sections: [image](images/21_rear_clam_worst_sections.png)):
  - that corner: 5.5 mm on a few samples;
  - a 20 mm upturned lip at the tail-panel opening;
  - the tail light's 3 mm deep bezel recess.

Notes: [`notes/rear_clam_NOTES.md`](notes/rear_clam_NOTES.md).

### Cabin (116 quads, 0 poles)

- **Roof:** 4 × 4 cells.
- **Gutter and A-pillar:** two rows that turn round the windscreen's top corner.
- **Cowl:** one row of 13 cells.
- **Buttresses:** a single column each.
- **Hidden geometry removed:** a hidden copy of the roof skin 1.25 mm under the filled roof slots, and the door-jamb wall and shelf, which are 97–99 % hidden by the door.

Notes: [`notes/cabin_NOTES.md`](notes/cabin_NOTES.md).

### Doors (109 quads each, 6 poles)

**The door is not a disc.** The window frame's outer bar is a closed flat tube, about 30 × 3.5 mm in cross-section
([sections](images/22_door_window_bar_sections.png)), joined to the door top and to the frame header. That gives the surface a handle (genus 1).
- **Poles are unavoidable.** A quad cage on a genus-1 surface must have irregular points, so the door has 6 poles at the bar's crease ends.
- **The 3 mm CAD solid has 254 self-intersecting faces** for the same reason. Pushing a 3 mm wall inward from both faces of a 3.5 mm tube makes the two inner skins cross.
- **The print STL handles it**, because the SDF fills the tube solid.

A CAD-friendly door would replace the tube with a single outer sheet. That changes the shape, so we left it as the game has it.
Notes: [`notes/door_left_NOTES.md`](notes/door_left_NOTES.md).

### Sills (75 quads each, 0 poles)

**Restored triangles:** the cleaning in experiment 02 had removed 32 triangles from the underside flange, leaving ragged notches. They were put back
from the raw mesh, because otherwise the fitter pulls the bottom edge in by up to 40 mm.

**Cut out:** the diagonal intake ahead of the rear wheel is a real opening, so it is cut out of the grid.

Notes: [`notes/sill_left_NOTES.md`](notes/sill_left_NOTES.md).

### Tail panel (30 quads, 0 poles)

**Layout:** six columns and four rows per half. Two of the columns are creases at sharpness 3: the valley and the top edge. A corner node sits where the top-edge crease meets the outline.

**Peeling:** the first fit missed by up to 3.3 mm because of a 5 mm rolled edge. Peeling it fixed that (p99 0.97 mm).

## What went wrong, and what we changed

| # | Mistake | How it showed | Fix |
|---|---|---|---|
| 1 | Outline corners guessed by eye (front clam: rear wing bottom, arch rear, arch front) | Uncovered mesh, 36–48 mm | Corners are taken from the outline's turning angle |
| 2 | Rolled edges left in the target (tail panel) | 2–3 mm errors along every edge; a sharp crease stuck out past the roll | Peel the rolls first; semi-sharp crease of sharpness 3 for small rounded edges |
| 3 | Peeled target not checked for symmetry (front clam) | A 28 mm "error" at one arch corner only | Compare every target with its mirror; build it from the good half |
| 4 | Rows started at points stacked along a turning column (front clam front corner, a 230° concave corner at the mouth end) | Quads of 3–17° | Rows bend with the corner; every cell checked convex on the map |
| 5 | Ring nodes moved toward the opening's centroid | Nodes slid along a long slot's sides | Ring levels on a cleaned, mitred offset of the opening's outline |
| 6 | Opening corners on plain nodes with 150+ mm spans | Surface bulged 15–17 mm into the vent | Edge corners `corner=True` and a grid line near the corner |
| 7 | Then also creased the rim corners' diagonals, and kept a rim loop round the slot | 224–1,200 self-intersecting triangle pairs on 4–6 mm cells | Both removed: 0 self-intersections |
| 8 | Creased a fold with no support line (front clam crown) | 6–10 mm bulge over the strip beside it | A support line 45 mm away (the doubled line) |
| 9 | Ran creases through ring-corner poles | 18 poles on creases | Creases stop one row short |
| 10 | A crease sharpness of 2.5 | Blender's surface differed from ours by 0.9 mm | Integer sharpness only |
| 11 | The fitter let two points slide across the mirror plane | The chin slot's centre folded over | The fitter now keeps every point on its side of the plane |
| 12 | `thicken_core.py` fixed an inconsistent winding by flipping the whole half | The right half of the front clam was thickened **outward**; the CAD solid's volume came out negative | It now keeps the side the input's normals vote for; symmetric panels thicken one half and mirror it |
| 13 | The wall-thickness check assumed the GT3 hood's y-up frame | Wall thickness "p50 170 mm" on the Miura | It now picks the direction that meets the inner skin |
| 14 | The pipeline ran stages that were not asked for | A parallel panel run started an SDF job on a 7 GB machine | `--stages` runs exactly the stages named |

## What worked

- **Laying out on the flat map.** Nodes snap to measured feature chains and to the outline, and the grid is filled by Coons patches. It made
  panels with 400–500 quads manageable, and the cages read cleanly in SolidCraft.
- **Peeling the fake thickness** before fitting, and **symmetric targets**.
- **Integer semi-sharp creases** (3 on rounded edges, 2 on soft folds, 10 on real folds) with a support line beside each fold.
- **Checking each surface for self-intersections** before thickening. It caught two layouts that looked fine by distance.
- **Splitting the work.** The cabin, door, sill and rear clam were laid out in parallel from one shared guide ([`scripts/TOOLS.md`](scripts/TOOLS.md)), which
  collects every lesson above. The thickening jobs ran one at a time on a small machine.
- **SDF print solids** are watertight for every panel, with an exact outer surface and a back depth of 2.96–2.98 mm median.

## What has not worked (yet)

- **The CAD solids have self-intersecting faces** (9–254 per panel, by OpenCASCADE's BOP check), although every one is valid by BRepCheck and
  reads back from STEP. They sit where a feature is only a few mm across: the front clam's chin slot and tab, the rear clam's tail-light bezel,
  the door's window tube, and the ends of tight folds. The inner copy of the cage meets the outer skin there. Experiment 05's hood had none.
  For printing, use the print STLs.
- **The front clam fits to p99 3 mm, not 1 mm.** Part of this is chord sag of the long facets. Part of it is where we chose not to crease the
  mesh's kinks (they are low-poly facets, not design lines). And part is the crown's end at the headlight, where its crease stops one row short of a pole.
- **The front clam uses rings round its openings**, so it has 24 poles (none on a crease). Experiment 05's rule, "cut the opening out of the grid", worked
  for the hood's straight vents. For round headlight pods in curved surface we didn't find a clean pole-free layout.
- **Thin CAD walls at a few spots.** The front clam's rear-edge jog goes down to 0.5 mm, and so do two small corners at the back of the rear clam (x ±406 and ±735).
- **The door's window tube** is kept as the game models it. That makes the door genus 1, with 6 poles and a self-intersecting CAD solid.
- **The 1.5 mm step at the front clam's centre seam is not modelled**, and the panel gaps are 3–4 mm wider than the game mesh's, because of the peeling.
- **Layouts are still drawn per panel.** Each panel script is a few hundred lines of nodes, chains and special cells.

## Files

**In this folder:**
- [`output/`](output/): one folder per panel. Each has:
  - `*_SubD_cage.blend`: the editable Form for SolidCraft (Surface › Forms › Import Blender Forms) or Blender;
  - `*_SubD_cage.json`: the fitted cage;
  - `*_NURBS_surface.step`: the NURBS sheet;
  - `*_3mm_SubD_cage.blend` and `.json`: the closed 3 mm cage;
  - `*_3mm_solid.step`: the 3 mm CAD solid, for the panels where it is under 30 MB.
- [`output/assembly/`](output/assembly/): `miura_p400_body_SubD_cages.blend` holds all eight cages as separate Forms, in place. It also has the dimension check.
- [`input/targets/`](input/targets/): the peeled and symmetric target meshes the cages were fitted to.
- [`qa/`](qa/): per-panel QA and the combined `qa_exp06.json`. [`notes/`](notes/): per-panel notes, with every feature measured, the layout reasoning
  and the open issues.

**Release download** (too big for git), `miura_p400_exp06_big_files.zip`:
- the 3 mm print STLs of every panel (the clams and the cabin in halves);
- the 3 mm CAD solid STEPs of the two clams;
- `miura_p400_body_NURBS_assembly.step`: all eight NURBS sheets as one named assembly;
- `miura_p400_body_3mm_solid_assembly.step`: all eight CAD solids as one assembly.

## Pipeline (scripts)

```
scripts/
├── TOOLS.md            the working guide used for every panel (method, rules, lessons)
├── layout/   layout.py (flat-map layout tool), door_layout3d.py (3D version for the genus-1 door),
│             panels/<panel>.py (one layout script per panel), helpers/ (peeling, target preparation, chain/corner tools)
├── fit/      fc_fit.sh (build + fit + deviation), door_fit.sh, fit_rc.sh   (fitter: the mesh-to-subd-nurbs skill's fit_subd_cage.py)
├── check/    devwhere.py (deviation and where), secs.py / meshsecs.py (sections), selfx_surf.py (surface self-intersections),
│             closed_selfx.py, vtx_dev.py, dev_grid.py, render_cage.py + view3d.py (cage-over-surface renders)
├── pipeline/ pipeline.py (quality → NURBS → blend → SDF print → closed cage + CAD solid → checks), mirror_panel.py and
│             mirror_outputs.py (right-hand panels), heavy_queue.sh (the heavy stages one at a time)
└── showcase/ showcase.py (renders, dimensions, blueprint overlays), assemble_blend.py, assemble_step.py, results_table.py
```

The scripts were run from one working folder holding `targets/`, `panels/` and `out/`, and they contain that folder's absolute path (`/home/claude/v9`).
Change the path, then for each panel run:
1. `python3 panels/<panel>.py`
2. `fit_subd_cage.py out/<panel>_cage0.json targets/<panel>.obj out/<panel>_fit.json --lines out/<panel>_lines.json [--mirror-x 0] --iters 12 --<img width="1600" height="1092" alt="08_front_wing_close" src="https://github.com/user-attachments/assets/bd2febbe-5c46-421f-b4fe-398fb8f5c9e8" />
<img width="1600" height="1092" alt="07_rear_wing_close_lines" src="https://github.com/user-attachments/assets/b9955e43-c3ed-48ca-91dc-ca833db2d9bf" />
<img width="1600" height="1092" alt="07_rear_wing_close" src="https://github.com/user-attachments/assets/7b74db06-4784-4b5b-b3a7-3bf4af23170b" />
<img width="1600" height="1092" alt="06_door_cabin_close_lines" src="https://github.com/user-attachments/assets/8922a1d1-b5ce-4596-bf00-baa9a81c0576" />
<img width="1600" height="1092" alt="06_door_cabin_close" src="https://github.com/user-attachments/assets/da98c436-95e0-4792-a8e5-c9fa184d0b5b" />
hold 2` (2 for the clams; the others used the default, 3)
3. `python3 pipeline.py <panel> <panel>_fit.json targets/<panel>.obj [--halves --mirror-half]`

The skills in [`../../skills/`](../../skills/) were updated with these fixes.

## Zebra Analysis
<img width="1600" height="1092" alt="05_nose_close_lines" src="https://github.com/user-attachments/assets/37032696-6c0c-4599-ad87-8da3077a69a7" />
<img width="1600" height="1092" alt="05_nose_close" src="https://github.com/user-attachments/assets/1396f106-14d5-46fc-83ba-b5ba39f02a56" />
<img width="1600" height="1092" alt="04_top_lines" src="https://github.com/user-attachments/assets/0505186a-b35f-4d5f-b821-2756d16e12af" />
<img width="1600" height="1092" alt="04_top" src="https://github.com/user-attachments/assets/9c9b551a-e715-41d7-bfba-4415cf32201d" />
<img width="1600" height="1092" alt="03_rear_three_quarter_lines" src="https://github.com/user-attachments/assets/f94fccc5-afdd-4ac2-b359-7f82f855b9e2" />
<img width="1600" height="1092" alt="03_rear_three_quarter" src="https://github.com/user-attachments/assets/45865e4f-e60e-4643-bffc-b2e827e19b6a" />
<img width="1600" height="1092" alt="02_side_lines" src="https://github.com/user-attachments/assets/98274c70-4bd9-4aa3-8039-5b8c5bba0200" />
<img width="1600" height="1092" alt="02_side" src="https://github.com/user-attachments/assets/8e779df5-12a0-4132-b072-2994a37fa166" />
<img width="1600" height="1092" alt="01_front_three_quarter_lines" src="https://github.com/user-attachments/assets/a738d218-4ae3-4e32-bc44-b7b387a8dbcb" />
<img width="1600" height="1092" alt="01_front_three_quarter" src="https://github.com/user-attachments/assets/0a72582a-9f2b-4ab3-8c0a-fce2212eebb8" />
<img width="1600" height="1092" alt="08_front_wing_close_lines" src="https://github.com/user-attachments/assets/5984150e-10c9-4597-aca4-bf38b82113c2" />

