# mesh2cad

**Reverse-engineer vehicle game meshes into editable NURBS CAD, and into 3D-printable solids.**

> [!WARNING]
> **Status: failed attempt. Not usable as CAD yet.**
> The first experiment (the 911 GT3 hood) does **not** produce clean, valid CAD. From a distance it looks right and it stays
> close to the mesh, but up close it has wobbly, inconsistent edges and pinched areas around the vents, and
> SolidCraft's own geometry check fails it. Our earlier "success" claims were based on numbers we measured ourselves and were
> not checked closely enough. We are keeping everything here as an honest record of what we tried and what we learned.
> **We'll post an update once we have something that actually works.** See [What went wrong](#what-went-wrong).


Game car models are triangle meshes: coarse, faceted, and hard to edit or print accurately. The **goal** of mesh2cad is to turn them into proper CAD:
trimmed, joined **B-spline (NURBS) surfaces** that follow the mesh and keep the character lines, exported as **STEP / IGES**. It can also
give them a wall thickness, as a **closed solid** you can slice and print at 1:1.

It has two parts:
- **[`experiments/`](experiments/)**: real runs, with the input, the outputs, every script, logs and images.
- **[`skills/mesh2cad/`](skills/mesh2cad/)**: a **Claude agent skill**, so anyone can do the same with their own Claude for other parts
  (fenders, doors, bumpers, roofs …). It includes the reusable scripts and the playbook.

## Results so far (failed: see [What went wrong](#what-went-wrong))

### Experiment 1: Porsche 911 GT3 hood (failed) → [details](experiments/porsche-911-gt3-hood/)

These are the numbers we measured. They are accurate as measurements, but the geometry is **not** clean or valid CAD (see below).

| | Result |
|---|---|
| Input | game mesh, 3,200 triangles (median edge 39 mm), open sheet with 2 vent openings |
| Outer skin | 16 B-spline faces, trimmed and joined (STEP + IGES). **Fails SolidCraft's geometry check (54 failed tests)**; wobbly edges and pinches at the vents |
| Accuracy at the mesh vertices | **RMS 0.19 mm**, 96 % within 0.5 mm, max 1.1 mm |
| Accuracy over the whole mesh surface | **RMS 0.07 mm**, 99.7 % within 0.5 mm; area −0.04 % |
| Surface quality | large panels are smooth; **edges and vent details are not** (inconsistent edges, pinches, kinks) |
| Printable solid | closed 3 mm shell and watertight STL, but inherits the skin's defects; **fails SolidCraft's geometry check (95 failed tests)** |

| Source game mesh | Reconstructed NURBS | 3 mm solid (cross-sections) |
|---|---|---|
| ![](experiments/porsche-911-gt3-hood/images/17a_source_mesh_render.png) | ![](experiments/porsche-911-gt3-hood/images/17_final_nurbs_render.png) | ![](experiments/porsche-911-gt3-hood/images/21_solid_cross_sections.png) |

![Deviation map](experiments/porsche-911-gt3-hood/images/14_deviation_final_half.png)

**What we learned along the way** (still true, but not enough)
- A game mesh limits how accurate the CAD can be: nothing smaller than its triangles can be recovered. The right goal is a *fair* surface
  through the vertices, not one that hugs the facets. Densifying the same mesh (e.g. a virtual scan) adds smoothness, not information.
- SolidCraft has no surface-fit-to-points command, and fitted-section lofts were 10–20× less accurate. So the surfaces are fitted in Python
  (penalised least-squares B-splines) and SolidCraft imports, checks, mirrors and exports them.
- Symmetric parts are built as one half, with a zero-slope condition on the centre line, then mirrored with shared edges.
- Native thicken fails on real car creases (radii of 0.5–2 mm). The inner face is instead built from a rolling-ball envelope, so the wall is never thinner than the target.

## What went wrong

An independent CAD reviewer looked at the hood and pointed out problems we had missed. When we reopened the file, they were confirmed:

- **Inconsistent, wobbly edges.** The patch boundaries were traced along the mesh's crease edges, which zig-zag between triangles.
  The trimmed edges inherited the zig-zag, especially around the vent openings and the outer edge.
- **Pinches and kinks** where the vent walls meet the ramp and the opening. The game mesh describes these areas with one or two
  long, thin triangles, and our surfaces followed them instead of modelling a proper rounded edge.
- **SolidCraft's geometry check fails both bodies:** the outer skin fails 54 checks (edges up to 0.13 mm off their surfaces,
  smoothness breaks and kinks inside surfaces) and the 3 mm solid fails 95. Our own Python checker had reported "0 bad edges".
  It was checking its own output, not the CAD kernel's view of it.
- **The accuracy numbers are real but misleading.** RMS 0.19 mm against the mesh vertices says nothing about whether the CAD is clean.
  Following a coarse mesh closely can make the result *worse*, because it copies the facets.

Things we tried afterwards that did not work either (not published here):
- An automatic, Geomagic-style quad-patch layout and global fit. It is accurate, but it produces folded patches and kinks on narrow strips
  (edge rolls, vent lips).
- Building the model from a SolidCraft engineering drawing of the mesh (plan view and sections). The drawing itself works, but
  SolidCraft's "fit curves to section" fits only straight lines and arcs, which can't follow a curved car panel.

What we believe now:
- A coarse game mesh can't simply be "converted". The CAD has to be **rebuilt from design intent**: smooth feature curves
  chosen deliberately, large surfaces fitted away from the features, real fillets of measured radius, and trims computed by the CAD kernel,
  not traced from triangles.
- Not every part needs this. Some parts, like a wing that is already a closed, thick body, print fine straight from the cleaned mesh.
- Any result has to pass the CAD kernel's own check and a close visual review before we call it working.

## Use it with Claude (the skill)

> [!CAUTION]
> The skill reproduces the failed method above. Treat it as experimental, and don't expect clean CAD from it yet.


1. Install the skill. Copy `skills/mesh2cad/` into your Claude skills folder (for Claude Code: `~/.claude/skills/mesh2cad/`, or
   `.claude/skills/mesh2cad/` inside a project).
2. Install the requirements: `pip install -r requirements.txt`, plus the SolidCraft app with its MCP server connected to your Claude
   (`solidcraft --control 27878 <design.sc>`).
3. Ask, for example: *"Use mesh2cad to turn `front_bumper.obj` into NURBS CAD and a 3 mm printable solid."*

The skill tries to analyse the part and pick a strategy: **split and mirror** (hood, roof, bumper), **build one side, then mirror the part**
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
- **First, make one small piece actually work** (a vent and the skin around it), passing SolidCraft's geometry check and a close visual review, before going any further.
- More parts: fenders, doors, bumpers, roof, mirrors, wheels, and eventually a whole car.
- Automatic tiling of large panels into printable pieces with alignment keys.
- Generalising the hood pipeline into part-independent scripts (frames, patch layouts, walls).

## Related
- [mesh2scan](https://github.com/PrintYourVehicle/mesh2scan): a Blender virtual-scan extension (dense triangulated surfaces from a mesh).
- [printyourvehicle.com](https://printyourvehicle.com)

## License
Code, scripts, the skill and the documentation are licensed under **GPL-3.0-or-later** (see [LICENSE](LICENSE)). The source vehicle mesh and
the vehicle's design belong to their owners and are **not** covered by this license. See [NOTICE.md](NOTICE.md).
