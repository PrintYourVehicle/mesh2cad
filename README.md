# mesh2cad

**Reverse-engineer vehicle game meshes into editable NURBS CAD, and into 3D-printable solids.**

Game car models are triangle meshes: coarse, faceted, and hard to edit or print accurately. mesh2cad turns them into proper CAD:
trimmed, joined **B-spline (NURBS) surfaces** that follow the mesh and keep the character lines, exported as **STEP / IGES**. It can also
give them a wall thickness, as a **closed solid** you can slice and print at 1:1.

It has two parts:
- **[`experiments/`](experiments/)**: real runs, with the input, the outputs, every script, logs and images.
- **[`skills/mesh2cad/`](skills/mesh2cad/)**: a **Claude agent skill**, so anyone can do the same with their own Claude for other parts
  (fenders, doors, bumpers, roofs …). It includes the reusable scripts and the playbook.

![Reconstructed hood](experiments/porsche-911-gt3-hood/images/17_final_nurbs_render.png)

## Results so far

### Experiment 1: Porsche 911 GT3 hood → [details](experiments/porsche-911-gt3-hood/)

| | Result |
|---|---|
| Input | game mesh, 3,200 triangles (median edge 39 mm), open sheet with 2 vent openings |
| Outer skin | **16 exact B-spline faces**, trimmed and joined (STEP + IGES). No facets: SolidCraft reports every face as `spline` and `exact` |
| Accuracy at the mesh vertices | **RMS 0.19 mm**, 96 % within 0.5 mm, max 1.1 mm |
| Accuracy over the whole mesh surface | **RMS 0.07 mm**, 99.7 % within 0.5 mm; area −0.04 % |
| Surface quality | smooth panels with crisp, straight character lines, and no seam at the centre-line mirror (C2) |
| Printable solid | **closed**, 3 mm wall grown inward (min 2.99, median 3.03 mm); watertight STL; ≈ 5.2 kg in PLA |

| Source game mesh | Reconstructed NURBS | 3 mm solid (cross-sections) |
|---|---|---|
| ![](experiments/porsche-911-gt3-hood/images/17a_source_mesh_render.png) | ![](experiments/porsche-911-gt3-hood/images/17_final_nurbs_render.png) | ![](experiments/porsche-911-gt3-hood/images/21_solid_cross_sections.png) |

![Deviation map](experiments/porsche-911-gt3-hood/images/14_deviation_final_half.png)

**What we learned**
- A game mesh limits how accurate the CAD can be: nothing smaller than its triangles can be recovered. The right goal is a *fair* surface
  through the vertices, not one that hugs the facets. Densifying the same mesh (e.g. a virtual scan) adds smoothness, not information.
- SolidCraft has no surface-fit-to-points command, and fitted-section lofts were 10–20× less accurate. So the surfaces are fitted in Python
  (penalised least-squares B-splines) and SolidCraft imports, checks, mirrors and exports them.
- Symmetric parts are built as one half, with a zero-slope condition on the centre line, then mirrored with shared edges.
- Native thicken fails on real car creases (radii of 0.5–2 mm). The inner face is instead built from a rolling-ball envelope, so the wall is never thinner than the target.

## Use it with Claude (the skill)

1. Install the skill. Copy `skills/mesh2cad/` into your Claude skills folder (for Claude Code: `~/.claude/skills/mesh2cad/`, or
   `.claude/skills/mesh2cad/` inside a project).
2. Install the requirements: `pip install -r requirements.txt`, plus the SolidCraft app with its MCP server connected to your Claude
   (`solidcraft --control 27878 <design.sc>`).
3. Ask, for example: *"Use mesh2cad to turn `front_bumper.obj` into NURBS CAD and a 3 mm printable solid."*

The skill analyses the part and picks a strategy: **split and mirror** (hood, roof, bumper), **build one side, then mirror the part**
(doors, fenders, mirrors), **whole** (asymmetric parts) or **revolve** (wheels). It then fits, builds the B-rep, validates against the
mesh, adds thickness, and reports the numbers. See [`skills/mesh2cad/SKILL.md`](skills/mesh2cad/SKILL.md) and its `references/`.

Quick look at any part without Claude:
```sh
python skills/mesh2cad/scripts/analyse_mesh.py my_part.obj            # strategy, symmetry, coarseness, features
python skills/mesh2cad/scripts/deviation.py my_part.obj my_cad.stl --align-bbox
```

## Repository layout
```
mesh2cad/
├── README.md                      this file
├── LICENSE                        GPL-3.0-or-later
├── NOTICE.md                      third-party assets and trademarks
├── requirements.txt
├── experiments/
│   └── porsche-911-gt3-hood/
│       ├── README.md              results at a glance
│       ├── experiment_log.md      full technical log
│       ├── input/                 source game mesh
│       ├── output/                STEP / IGES / STL (skin and 3 mm solid)
│       ├── solidcraft/            SolidCraft working file
│       ├── images/                every stage, as screenshots and plots
│       └── scripts/               the complete pipeline (+ README.md, AGENTS.md)
└── skills/
    └── mesh2cad/
        ├── SKILL.md               the agent skill
        ├── references/            part playbook, surfacing, thickness, SolidCraft traps, validation
        └── scripts/               reusable tools: analyse, fit, STEP/IGES writers, envelope, deviation
```

## Roadmap
- More parts: fenders, doors, bumpers, roof, mirrors, wheels, and eventually a whole car.
- Automatic tiling of large panels into printable pieces with alignment keys.
- Generalising the hood pipeline into part-independent scripts (frames, patch layouts, walls).

## Related
- [mesh2scan](https://github.com/PrintYourVehicle/mesh2scan): a Blender virtual-scan extension (dense triangulated surfaces from a mesh).
- [printyourvehicle.com](https://printyourvehicle.com)

## License
Code, scripts, the skill and the documentation are licensed under **GPL-3.0-or-later** (see [LICENSE](LICENSE)). The source vehicle mesh and
the vehicle's design belong to their owners and are **not** covered by this license. See [NOTICE.md](NOTICE.md).
