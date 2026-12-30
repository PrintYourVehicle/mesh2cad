# mesh2cad

**Our experiments in turning vehicle game meshes into real CAD and 3D-printable parts.**

Game car models are triangle meshes: coarse, faceted and hard to edit or print accurately. We want clean CAD from them (NURBS surfaces,
STEP files) and parts that print at 1:1. Nobody has a reliable recipe for this yet, so this repository collects every experiment we run
toward it. That includes the failures: each one has its inputs, scripts, outputs, numbers, and an honest account of what worked and what
didn't.

If you just want usable files, go to **[`assets/`](assets/)**. The parts there are already extracted, cleaned and scaled to the real
car, ready to download.

**Starting on a new car, or an agent picking this up?** Go to [`AGENTS.md`](AGENTS.md), then the [`full-car-rebuild`](skills/full-car-rebuild/SKILL.md) skill: the whole job in stages, with a check after each.

| Peel P50 at 1:1, 115 CAD parts with a chassis, print set and plywood buck (experiment 08) | Miura P400, the full car (experiment 07) |
|---|---|
| ![](experiments/08-peel-p50-full-car/images/front_left.jpg) | ![](experiments/07-lamborghini-miura-p400-full-car/images/2_character_lines/paint_01_front_three_quarter.jpg) |

## Experiments

| # | Experiment | Approach | Result |
|---|---|---|---|
| 01 | [Porsche 911 GT3 hood: fitted B-spline patches](experiments/01-porsche-911-gt3-hood-bspline-fit/) | Patches traced along the mesh's creases, fitted by least squares in Python, assembled in SolidCraft; an agent skill for Claude | ❌ **Failed.** Close to the mesh, but wobbly edges and pinches at the vents; fails SolidCraft's geometry check |
| 02 | [Lamborghini Miura P400: every outer body panel](experiments/02-lamborghini-miura-p400-body-panels/) | Whole car: extract, scale to the real length, quad-remesh one half and mirror, then thicken to 3 mm with a signed distance field | 🟡 **Partly working.** True-scale, symmetric quad panels and closed 3 mm print solids; not CAD; automatic quad layout; a few small defects |
| 03 | [Porsche 911 GT3 hood: quad cage → SubD → NURBS](experiments/03-porsche-911-gt3-hood-subd-to-nurbs/) | Recover the model's own quads by removing the triangle diagonals, then SubD, then one B-spline face per quad; feature-curve extraction | 🟡 **Worked, superseded by 04.** Smooth, sewn NURBS surface within 1.2 mm of the mesh; but 1,217 small patches with edges ending at random |
| 04 | [Porsche 911 GT3 hood: designer cage, 126 patches](experiments/04-porsche-911-gt3-hood-designer-cage/) | A low-count quad grid drawn along the design lines, fitted to the mesh as a SubD; then the *cage* is thickened into a closed SubD solid | 🟡 **Worked, superseded by 05.** 126 NURBS patches, p99 1.2 mm; first usable 3 mm CAD solid; but 8 poles on creases (a pinched vent corner) and wrongly assigned wall creases |
| 05 | [Porsche 911 GT3 hood: clean grid, flip-flop step](experiments/05-porsche-911-gt3-hood-clean-grid/) | A plain quad grid with no poles; vents cut out of the grid; the step that reverses direction along the hood modelled as one line pair; every crease target checked by height | 🟢 **Cleanest so far.** 164 patches, 0 poles, smooth vent corners, p99 0.81 mm; 3 mm CAD solid with 0 self-intersections. The README lists what went wrong in 04 |
| 06 | [Lamborghini Miura P400: the whole body with the 05 method](experiments/06-lamborghini-miura-p400-full-body/) | All 8 outer panels: rolled edges peeled, each grid laid out on a flat (LSCM) map of the panel, fitted as SubD, then NURBS, 3 mm CAD solids and 3 mm print solids; checked against the blueprint and published dimensions | 🟢 **Whole car, working.** 1,418 patches; every sheet valid; small panels p99 ~1 mm, rear clam 1.7, front clam 3.0 (facet sag); length within 2 mm. 🟡 CAD solids flag 9–254 self-intersecting faces each; print STLs are watertight and nearly free of them |
| 07 | [Lamborghini Miura P400: one continuous skin, and the full car](experiments/07-lamborghini-miura-p400-full-car/) | One SubD cage for the whole outer skin, fitted to the mesh's vertices for smooth curvature, written as large exact B-spline faces and *then* cut into panels; plus 177 interior parts and 188 lights, vents, windows and trim parts | 🟢 **Smoothest so far.** Body lines and zebra run across the gaps: 0.06–0.24° between panels (was 1.3–2.1°), curvature variation −37 %, 307 faces instead of 1,418. 🟡 Fits the mesh less closely (p99 2.1–5.7 mm); some bonnet lines got bumpier; the bonnet crease is half as sharp as in the mesh; no 3 mm CAD solids, print STLs only |
| 08 | [Peel P50: the whole car as parts you can build](experiments/08-peel-p50-full-car/) | One closed skin, solved again for each depth so that walls are CAD solids; interior, wheels, suspension and steering as solids; our own welded chassis with plans; all parts clash-tested; body cut to a 200 mm printer bed, and a plywood buck | 🟢 **First car meant to be built.** 115 parts, all valid solids, 1:1; 265 print pieces; 32-part buck; [33-page illustrated build guide](experiments/08-peel-p50-full-car/output/guide/BUILD_GUIDE.pdf). 🟡 Checked in CAD only so far, no engineer has reviewed the chassis; underside only roughly like the mesh; motor is the builder's choice |

## What we know so far

- **A game mesh limits accuracy.** Nothing smaller than its triangles (often 20–40 mm) can be recovered. Aim for a fair surface through
  its vertices, not one that copies the facets.
- **Fewer, bigger patches, laid along the design lines.** Recovering the game model's own quads (03) beats tracing patches (01) or automatic
  remeshing (02), but it keeps the model's poles and half-finished lines. A small grid drawn from the design (126 quads, lines running edge to
  edge, doubled lines at creases) and fitted as a SubD gives a far cleaner surface at the same accuracy (04). Low res, dense only where needed.
- **No poles on creases; cut openings out of the grid.** An inset ring around an opening puts a pole on the crease at every corner, and
  that is what pinched the vent corner in 04. A plain grid with the opening's cells removed has none (05).
- **Read character lines with sections.** The GT3 hood's rib and its scoop wall are the same step, reversing direction along the hood (the
  "flip-flop"). Model it as one line pair, crease it only where the step exists, and let the crease fade out (05).
- **Check what each crease is pulled to.** Two of 04's wall creases were pulled to the bottom of the wall instead of the top.
- **Quad cage → SubD → NURBS works**, as long as the cage has few quads, creases on the real character lines, and no triangles
  (SolidCraft's Forms import needs an all-quad cage).
- **Fit the cage to the limit surface, don't push points onto the mesh:** pushing cage points onto the mesh made ripples and folds (03);
  a least-squares SubD fit with fairness, symmetry and pinned corners stays smooth (04). Hold the layout while fitting: points may move toward
  the surface but not slide along their lines (05).
- **For a CAD solid, thicken the cage, not the surface:** a closed cage with sharp rims becomes a valid NURBS solid (04). Offsetting the
  NURBS sheet in OpenCASCADE crashed or self-intersected.
- **For printing, thicken with a signed distance field.** The outer surface stays exactly as designed, and material that would poke through is
  trimmed automatically (02, 03). Offsetting the surface inward fails at tight curls and creases.
- **Peel the game mesh's fake thickness and check the target's symmetry before fitting.** Rolled-down edges (2–6 mm) are spread over
  a whole cage strip otherwise. A peel can also eat one side of a panel and not the other (06).
- **Lay out wrapping panels on a flat map.** Flatten the panel half (LSCM) and draw the grid there, with nodes snapped to the outline and to
  measured feature lines. Take outline corners from the outline's turning angle, never by eye (06).
- **Check the fitted surface for self-intersections, not only its distance to the mesh.** Thin rings round narrow openings folded over
  themselves while fitting within a few mm (06).
- **Surface the whole outer skin once, then cut the panels.** Panels fitted one by one can't agree at a gap: body lines stop and restart, and highlights jump.
  Two panels cut from one skin match by construction (07).
- **Smoothness and closeness to the mesh pull against each other.** Fitting only the mesh's vertices and punishing the *change* of curvature took out most of the zebra
  wobble, and cost 1–3 mm of fit. Judge a surface by zebra and curvature as well as by deviation (07).
- **A regular SubD area is already one B-spline.** Write the cage out as the control net instead of one interpolated patch per quad: exact, fewer faces, much smaller files (07).
- **Count the open edges after sewing, and look where they are.** A valid sheet can still have a hairline crack, and a slit that opens at
  the outline does not even show up as an extra loop: also look for open edges that run side by side (07).
- **A character line is only as sharp as its rows.** A line without rows of its own in the cage goes soft, and neither deviation nor zebra says so clearly. Measure the fold angle along each line against the mesh (07).
- **Making a print solid is the strictest test of a sheet.** Slits and folds that two CAD programs accepted showed up as an open or far too deep solid (07).
- **Don't thicken a skin, solve it again deeper.** The same closed cage, fitted to lie t mm further in, gives a second closed solid, and the wall is one minus the other (08).
- **Intersect every pair of parts, and draw the plans early.** The clash test found 75 overlaps. Drawing the plans then found a bolt in the wrong direction and a bearing that did not fit, which no geometry check sees (08).
- **Always check with the target tool's own reader or checker**, and look at the result close up, before calling anything done. Our own
  numbers have fooled us before (01).

Open problems: drawing the grid automatically (it is still laid out by hand, also for the skin in 07), a smooth skin that also keeps crisp folds within 1–2 mm (07), 3 mm CAD solids
from trimmed panels (07), ending doubled lines cleanly
where they're no longer needed, CAD solids without self-intersections where features are only a few mm across (06), a pole-free layout
around round openings in curved surface (06), and splitting large panels into printable pieces with alignment keys.

## Repository layout

```
mesh2cad/
├── README.md            this page: the index
├── AGENTS.md            where an agent starts, and the rules of this repository (CLAUDE.md points to it)
├── assets/              ready-to-use parts: extracted, cleaned, real scale, mm (see assets/README.md)
│   ├── porsche-911-gt3/hood/
│   └── lamborghini-miura-p400/
├── experiments/
│   ├── 01-porsche-911-gt3-hood-bspline-fit/      + the mesh2cad agent skill (skill/)
│   ├── 02-lamborghini-miura-p400-body-panels/
│   ├── 03-porsche-911-gt3-hood-subd-to-nurbs/
│   ├── 04-porsche-911-gt3-hood-designer-cage/
│   ├── 05-porsche-911-gt3-hood-clean-grid/
│   ├── 06-lamborghini-miura-p400-full-body/
│   ├── 07-lamborghini-miura-p400-full-car/
│   └── 08-peel-p50-full-car/
├── skills/              agent skills (for Claude) distilled from the experiments
│   ├── full-car-rebuild/         a whole car from model file to release: stages, checks, script map
│   ├── mesh-to-subd-nurbs/       mesh → quad cage → SubD → NURBS / STEP solid, SolidCraft-ready
│   └── print-ready-thickening/   open surface → 3D-printable solid (SDF), cleanup, splitting, checks
├── LICENSE              GPL-3.0-or-later
└── NOTICE.md            third-party assets, trademarks and code
```

Each experiment folder has a `README.md` (what we tried, results, what worked and what didn't), its `scripts/`, `images/`, and its
inputs and outputs. Large outputs (3 mm solids, 40–155 MB) are published as release downloads rather than committed.

## Agent skills

[`skills/`](skills/) holds what we learned as skills for Claude (a `SKILL.md` with the workflow and rules, plus scripts):

| Skill | Use it for |
|---|---|
| [`full-car-rebuild`](skills/full-car-rebuild/SKILL.md) | a new car, start to finish. Uses the other two |
| [`mesh-to-subd-nurbs`](skills/mesh-to-subd-nurbs/SKILL.md) | one surface or part: mesh, quad cage, SubD, NURBS, and the checks |
| [`print-ready-thickening`](skills/print-ready-thickening/SKILL.md) | an open surface to a printable solid |

An agent that works in a clone of this repository can use them where they are. The skills link to each other, so install all three. To use one in Claude,
zip its folder (or download the `.skill` file from the release) and add it as a skill in Claude, or copy the folder into your
agent's skills directory.

## Adding an experiment

1. Create `experiments/NN-<make-model-part>-<approach>/`, with the next number.
2. Include a `README.md` with the goal, what is different from earlier experiments, the pipeline, numbers, **what worked, what hasn't**,
   and how to run it. Put the scripts that produced the outputs in `scripts/`.
3. If it produced a part others can use, add it to `assets/` and link back to the experiment.
4. Add a row to the table above.
5. Put new lessons and general tools into the skills. The full checklist is in [`handoff.md`](skills/full-car-rebuild/references/handoff.md).

## Tools we use

Python (numpy, scipy, trimesh, networkx), Blender's `bpy` module, OpenCASCADE via `cadquery-ocp`, QuadWild-BiMDF, and
SolidCraft for CAD. Each experiment lists exactly what it needs.

## Related

- [mesh2scan](https://github.com/PrintYourVehicle/mesh2scan): a Blender virtual-scan extension (dense triangulated surfaces from a mesh).
- [printyourvehicle.com](https://printyourvehicle.com)

## License

Code, scripts, the agent skill and the documentation are licensed under **GPL-3.0-or-later** (see [LICENSE](LICENSE)). The source vehicle
meshes, the assets made from them and the vehicles' designs belong to their owners and are **not** covered by this license. See
[NOTICE.md](NOTICE.md).
