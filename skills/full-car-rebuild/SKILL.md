---
name: full-car-rebuild
description: Rebuild a whole car from a game or scan mesh as CAD, start to finish - intake and true scale, one smooth outer skin, panels cut from it, interior, lights and trim, checks, 3 mm print solids, pictures and the experiment write-up. Use when starting a new car in this repo, or when planning which script and skill to use for which stage.
---

# A whole car, start to finish

This is the plan experiment 07 (Lamborghini Miura P400) ended up with, ordered so that the next car avoids its detours. It uses two other skills:
[`mesh-to-subd-nurbs`](../mesh-to-subd-nurbs/SKILL.md) for surfaces and [`print-ready-thickening`](../print-ready-thickening/SKILL.md) for print solids.

**What you can reuse:** the tools in the three `skills/*/scripts/` folders take any car. **What you must write again for each car:** the layout of the skin
cage, the list of outlines, and the plain grids for roof, frames and sills. Those follow the car's own lines, and no script here draws them for you.
[references/script-map.md](references/script-map.md) says, file by file, what in experiment 07 is general, what to adapt and what only fits the Miura.

## Before you start

- Read the README of [experiment 07](../../experiments/07-lamborghini-miura-p400-full-car/README.md), above all "What went wrong" and "What has not worked".
- Set up: Python 3.11, `pip install numpy scipy trimesh networkx matplotlib shapely pillow rtree libigl pyvista cadquery-ocp==8.0.1.2 bpy`. `build123d` for the lights and trim; put it in its own
  environment, because it may bring another OCP version. SolidCraft's command-line program (0.76 or newer) for the second check.
- You need: the model file, the real car's length from a published source, and photos or a blueprint. Ask for the interior and the full model at the start: the Miura's
  lamps and glass were first guessed and then built again when the full model arrived.
- Agree on axes and never change them: mm, **+x = the car's left, −y = front, z up**.

## Stages

Each stage ends with a check. Don't start the next one on a failed check: three of 07's worst faults came from a stage before.

### 1. Intake
`scripts/intake.py car.blend out --list-only`, look at the list, then run it with `--length`, `--front`, `--body` and `--drop`.
- **The scale comes from the painted body only.** With the race kit included the Miura came out 1.8 % too small. Check the width and wheelbase against published figures.
- Decals, stitching, badges as pictures and number plates are dropped; read the dropped list, screws and dials can match the same pattern.
- A second file of the same car uses `--like first/index.json`, so both line up.
- Sort the parts: outer skin / plain sheets (roof, pillars, frames, sills) / mechanical parts (lamps, grilles, glass, trim) / interior / left out.

**Check:** size within about 1 % of the published figures; every dropped object is meant to be dropped.

### 2. Targets
One clean mesh per outer panel: visible side only (`remove_hidden_layers.py`), rolled edges peeled (`peel_edges.py`), symmetric (use the good half and its mirror).
Keep the originals. A peel removes real lips too, such as the inside of a grille mouth, and you will need sections of them later.

**Check:** open edges of each target are its outline and its real openings, nothing else.

### 3. Character lines
Extract them (`feature_curves.py`), then write down each one: where it starts and ends, whether it is a ridge, a step or a fold, and how sharp it is along its length.
This list decides the cage rows, so make it complete now. **A line without its own rows will be soft**: that is the bonnet crease in 07, 7° where the mesh has 14°.

### 4. The skin cage (by hand)
One cage for everything painted that reads as one surface, half plus mirror, straight across panel gaps and openings. Rules in [one-skin.md](../mesh-to-subd-nurbs/references/one-skin.md).
- One row on each character line with a close row on each side (10–20 mm); three rows make a small radius, no creases.
- Rows run nose to tail; around the nose the grid turns the corner with one irregular point per side. Put that point inside an opening that is cut away later (the headlight).
- Write a script that builds it, with every hand-picked number in one table at the top. You will move rows several times.

**Check:** all quads, no twin points on the centre line, `cage_quality.py` shows irregular points only where you put them.

### 5. Fit, then freeze
`fair_fit.py skin0.json skin1.json --target <panel targets> --mirror-x 0 --keep keep.json`, where `keep.json` lists the points of the character-line rows.
Look at zebra from at least four sides; raise the smoothing in a zone where stripes wobble (`--zones`). Then compare lines: `line_sharpness.py`.

**Check:** no line of stage 3 under 80 % of the mesh's angle; highlights calm (`highlights.py`); fit p99 of a few mm, with every large value explained.
Then **freeze it**. Everything later is laid on this surface, and changing it means redoing stages 6 to 8.

### 6. Panels
Outlines as fair curves on the skin, shut lines as one centre curve moved half the gap to each side, trimming in (u, v), flanges starting on the trimmed edge, plain grids for the
rest, sewing. Start from experiment 07's `scripts/panels/`; the port is described in the script map.
If you need no trimming, for example for one hood, `large_faces.py` writes a cage straight to a few exact faces.

**Check, for every panel:** `open_edges.py` (no slits; each loop is an outline or a real opening), `solidcraft_check.py` (nothing left out), `deviation.py`.

### 7. Trial print solid
Make the 3 mm solid of every panel **now**, not at the end: `step_to_mesh.py`, then `thicken.py`, then `verify_solid.py`. It is the strictest test of a sheet there is. A solid that is open or many times too deep
means a slit or a fold in the sheet; go back to stage 6, not to the thickener's settings.

### 8. Interior, lights and trim
They depend on the frozen skin and on nothing else, so they can run at the same time. See [references/parts.md](references/parts.md).

**Check:** each file read back in both CAD programs, bodies counted; clash test against the finished panels.

### 9. The whole car
Everything in one `.blend`, one STEP assembly of the panels, pictures. See [references/pictures.md](references/pictures.md). Look at each panel gap, each lamp and each window up close, from outside and at a low angle.

### 10. If somebody is going to build it
Real walls, clash test, chassis, plans, print pieces and a buck: see [references/buildable.md](references/buildable.md). Decide this **before stage 4**, because the skin then has to be one closed solid.

### 11. Write-up and release
Follow the checklist in [references/handoff.md](references/handoff.md).

## Working in parallel

The outer skin and its panels need **one owner**: in experiment 06 every panel was fitted on its own, and the lines broke at every gap. Interior groups, lamps, trim, pictures and research split well.
Give each helper: the axes and scale, their part list, their own folder, the shared toolkit read-only, the targets for the checks, and the order to look at every picture. Ask for what is *not* good in every report.
Print solids need about 4 GB of memory each: one at a time.

## The rules that cost us the most

1. Look at the result as well as at the numbers. p99 was fine on surfaces with visibly wobbly stripes.
2. A new measure has to be tested on something known to be bad before it is trusted. Our first zebra score rated the better car worse.
3. "Valid" in one CAD program proves little. Read the file back in a second one, and make a solid from it.
4. Count open edges *and* look where they are. Slits hide in the outline.
5. Say what is not good, with numbers. The README of an experiment is for the next person who has to improve it.
