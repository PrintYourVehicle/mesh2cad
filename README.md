# mesh2cad

**Our experiments in turning vehicle game meshes into real CAD and 3D-printable parts.**

Game car models are triangle meshes: coarse, faceted and hard to edit or print accurately. We want clean CAD from them (NURBS surfaces,
STEP files) and parts that print at 1:1. Nobody has a reliable recipe for this yet, so this repository collects every experiment we run
toward it. That includes the failures: each one has its inputs, scripts, outputs, numbers, and an honest account of what worked and what
didn't.

If you just want usable files, go to **[`assets/`](assets/)**. The parts there are already extracted, cleaned and scaled to the real
car, ready to download.

| Miura P400 body panels (experiment 02) | GT3 hood as NURBS patches (experiment 03) |
|---|---|
| ![](experiments/02-lamborghini-miura-p400-body-panels/images/01_quad_panels_coloured.png) | ![](experiments/03-porsche-911-gt3-hood-subd-to-nurbs/images/03_nurbs_patches.png) |

## Experiments

| # | Experiment | Approach | Result |
|---|---|---|---|
| 01 | [Porsche 911 GT3 hood: fitted B-spline patches](experiments/01-porsche-911-gt3-hood-bspline-fit/) | Patches traced along the mesh's creases, fitted by least squares in Python, assembled in SolidCraft; an agent skill for Claude | ❌ **Failed.** Close to the mesh, but wobbly edges and pinches at the vents; fails SolidCraft's geometry check |
| 02 | [Lamborghini Miura P400: every outer body panel](experiments/02-lamborghini-miura-p400-body-panels/) | Whole car: extract, scale to the real length, quad-remesh one half and mirror, then thicken to 3 mm with a signed distance field | 🟡 **Partly working.** True-scale, symmetric quad panels and closed 3 mm print solids; not CAD; automatic quad layout; a few small defects |
| 03 | [Porsche 911 GT3 hood: quad cage → SubD → NURBS](experiments/03-porsche-911-gt3-hood-subd-to-nurbs/) | Recover the model's own quads by removing the triangle diagonals, then SubD, then one B-spline face per quad; feature-curve extraction | 🟢 **Best so far.** Smooth, sewn NURBS surface within 1.2 mm of the mesh; SolidCraft-ready SubD cage. No clean CAD solid yet |

## What we know so far

- **A game mesh limits accuracy.** Nothing smaller than its triangles (often 20–40 mm) can be recovered. Aim for a fair surface through
  its vertices, not one that copies the facets.
- **Don't lay a new layout over the mesh; recover the one inside it.** Game models were usually modelled in quads and then triangulated.
  Removing each quad's diagonal brings back the designer's edge flow (03). Traced patches (01) and automatic quad remeshing (02) both
  fought the triangles.
- **Quad cage → SubD → NURBS works**, as long as the cage has few quads, creases on the real character lines, and no triangles
  (SolidCraft's Forms import needs an all-quad cage).
- **Moving the cage points to hug the mesh makes things worse:** it creates ripples and folds at thin features.
- **For printing, thicken with a signed distance field.** The outer surface stays exactly as designed, and material that would poke through is
  trimmed automatically (02, 03). Offsetting the surface inward fails at tight curls and creases.
- **Always check with the target tool's own reader or checker**, and look at the result close up, before calling anything done. Our own
  numbers have fooled us before (01).

Open problems: a clean CAD **solid** (thickening a NURBS sheet where it curls tighter than the wall), designer-quality layouts
on coarse meshes, and splitting large panels into printable pieces with alignment keys.

## Repository layout

```
mesh2cad/
├── README.md            this page: the index
├── assets/              ready-to-use parts: extracted, cleaned, real scale, mm (see assets/README.md)
│   ├── porsche-911-gt3/hood/
│   └── lamborghini-miura-p400/
├── experiments/
│   ├── 01-porsche-911-gt3-hood-bspline-fit/      + the mesh2cad agent skill (skill/)
│   ├── 02-lamborghini-miura-p400-body-panels/
│   └── 03-porsche-911-gt3-hood-subd-to-nurbs/
├── LICENSE              GPL-3.0-or-later
└── NOTICE.md            third-party assets, trademarks and code
```

Each experiment folder has a `README.md` (what we tried, results, what worked and what didn't), its `scripts/`, `images/`, and its
inputs and outputs. Large outputs (3 mm solids, 40–155 MB) are published as release downloads rather than committed.

## Adding an experiment

1. Create `experiments/NN-<make-model-part>-<approach>/`, with the next number.
2. Include a `README.md` with the goal, what is different from earlier experiments, the pipeline, numbers, **what worked, what hasn't**,
   and how to run it. Put the scripts that produced the outputs in `scripts/`.
3. If it produced a part others can use, add it to `assets/` and link back to the experiment.
4. Add a row to the table above.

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
