# Experiment 02: Lamborghini Miura P400, every outer body panel (quad meshes + 3 mm print solids)

> [!NOTE]
> **Result: partly working.** Every outer body panel of the car came out as a true-scale, symmetric, all-quad mesh, and as a
> closed 3 mm solid that keeps the outer surface exactly. It is **not CAD** (no NURBS), the quad layouts are automatic rather than
> designer-laid, and a few small defects remain (listed below). Good enough to look at, share and print; not good enough to edit as CAD.

| All panels, one colour per panel (quads) | 3 mm print solids |
|---|---|
| ![](images/01_quad_panels_coloured.png) | ![](images/03_3mm_solids.png) |

## The brief

Take a game model of a Miura P400 and:
1. keep only the outer body panels (no interior, glass, chrome, wheels, mechanicals);
2. scale it to the real car's size;
3. remesh every panel into clean quads, working on one half of the car and mirroring it back;
4. reassemble the car with a different colour per panel;
5. deliver two versions: the quad panels, and the same panels with 3 mm of thickness for printing.

## What was different from experiment 01

| | 01: GT3 hood | 02: Miura body |
|---|---|---|
| Scope | one part | the whole outer body: 8 panels |
| Target | fitted NURBS (STEP) | quad meshes, then 3 mm solids |
| Scale | the mesh was already 1:1 | scaled from the published length of the real car |
| Symmetry | half fitted, then mirrored | each panel built on the +X half; the other half is an exact mirror (a vertex-to-vertex map), so both sides match |
| Thickness | rolling-ball envelope in CAD | first an inward offset (failed), then a signed-distance-field (SDF) thickening |

## Pipeline

All scripts are in [`scripts/`](scripts/). They were run in a scratch workspace, so some paths are hard-coded (`/home/claude/...`):
point them at your own folders before running.

**1. Extract and scale** (`quads/extract.py`): open the game `.blend`, keep only the car-paint objects, and scale every panel by one factor.
The factor comes from the real car's length: **4,360 mm / 4.354 m model length = ×1001.378**.
Result: length 4,360 mm, width 1,779.9 mm (published 1,760 mm, +1.1 %), height 962.9 mm (body panels only, no wheels).
The numbers are in [`qa/extract.json`](qa/extract.json). The extracted, scaled panels are in the repo's [`assets/`](../../assets/) folder,
so you can skip this step.

**2. Keep only what you can see** (`quads/occluders.py`, `visibility_p.py`, `clean.py`, `heal.py`): cast rays at each panel from outside,
against the other body panels only, and drop the regions that are never hit (inner sheets, hidden flanges). Only hidden regions of at least
3,000 mm² are dropped, so the random rays don't leave pinholes. The 48 roof-vent slots in the cabin are filled with
concentric rings plus a smooth (biharmonic) patch.

**3. Peel the tight return lips** (`quads/peel2.py`) on the rear clam and the door: these folded-under edges are too tight for the quad
remesher.

**4. Quad-remesh one half** (`quads/prep.py`, `part2.sh`, QuadWild-BiMDF with the configs in [`scripts/quadwild_config/`](scripts/quadwild_config/)).
Each panel is cut at X = 0, the +X half is remeshed, and `cage_build.py` mirrors it back with a vertex map.
Panels that cross the centre line (front clam, cabin, rear clam, tail) are welded on it; the doors and sills are mirrored as separate left and right parts.

**5. Repair** (`quads/finalize.py`, `repair.py`, `cut_cross.py`, `cutfill.py`): snap to the cleaned skin, then fix the remesher's defects
(twisted, degenerate and self-crossing quads). Smoothing is capped at a 2 mm move, and the best state is kept. Quads that still cross each
other are deleted together with their mirror twins, and the small hole is refilled.

**6. Assemble** (`quads/assemble.py`): one Blender file, one object per panel, one colour per panel, sharp edges marked above 35°.

**7. 3 mm solids** (`thicken/`):
- `export_panels.py` writes each quad panel as an outward-facing STL.
- `prep_thin.py` removes hidden double layers and folded-back flanges that would poke through the outside once thickened (see below).
- `run_thicken.py` and `thicken_core.py` thicken the panel with an SDF method. The outer (design) surface is kept exactly as it is. The
  back is a marching-cubes surface 3 mm inside, the open edges get walls perpendicular to the surface, and anything that would poke out
  through another part of the panel is trimmed off. The method and the reference implementation come from a community member's write-up
  on thickening open STL surfaces; `thicken_core.py` is that implementation, with an optional back-side decimation added.
- `verify_solid.py` checks each solid: closed, outer vertices unchanged, back depth, and self-intersecting triangles.
- `assemble_solids.py` writes the coloured `.blend`.

## Results

### Quad panels: [`output/Miura_P400_body_panels_quads.blend`](output/Miura_P400_body_panels_quads.blend)

| Panel | Quads |
|---|---|
| Front clam (bonnet + front wings) | 11,978 |
| Cabin (roof, pillars, window frames) | 2,818 |
| Rear clam (engine cover + rear wings) | 2,802 |
| Tail panel | 2,696 |
| Door, left / right | 1,382 each |
| Sill cover, left / right | 6,034 each |

- All quads, no non-manifold edges, left and right sides match exactly.
- Self-crossing quads: **0 on six of the eight panels.** Each door still has 3–5 at the tip of the window frame. The source surface folds sharply
  there; a local untangle (`untangle_door.py`) could not fix it.

![](images/02_quad_layout.png)

### 3 mm solids (`.blend` too big for git: 155 MB; see the release files)

The front clam is split into **4 print sections** and the cabin into **2 halves**. The workspace ran out of memory at full size, and
splitting gives a finer voxel grid; a full-size clam has to be split for any print bed anyway. The cuts are flat, so they can be glue joints.

| Part | Closed | Outer vertices unchanged | Back depth median / max (mm) | Self-intersecting triangle pairs | Voxel (mm) |
|---|---|---|---|---|---|
| Front clam, 4 sections | yes | 100 % | 2.95–2.97 / 3.1–3.4 | 0–116 per section | 0.57–0.61 |
| Cabin, 2 halves | yes | 100 % | 2.96 / 4.3–4.4 | 3,394 per half | about 0.6 |
| Rear clam | yes | 100 % | 2.93 / 3.65 | 2,338 | 0.92 |
| Tail panel | yes | 100 % | 2.97 / 3.39 | 46 | 0.50 |
| Doors | yes | 100 % | 2.97 / 3.25 | 186 / 76 | 0.48 |
| Sill covers | yes | 100 % | 2.97 / 3.4–3.5 | 0 / 2 | 0.58 |

Full numbers: [`qa/solids_3mm_verify.json`](qa/solids_3mm_verify.json). Cross-sections (red = outer surface, blue = solid):

![](images/04_3mm_sections.png)

## What worked

- **Scaling from one published dimension.** Length sets the scale; width then lands within 1.1 % of the published figure.
- **Building one half and mirroring it through a vertex map.** Re-projecting or relaxing the mirrored half broke the symmetry every time;
  the map keeps it exact.
- **Testing visibility against body panels only,** and dropping only large hidden regions.
- **SDF thickening.** It fixed everything the offset shell got wrong (thin spots, inner surface poking through, walls thinner than
  3 mm at fins), and the outer surface stays exactly as designed.
- **Removing hidden layers before thickening.** Same-facing double layers lose their hidden layer; for folded-back flanges, the side nearer the free edge goes. Decisions are mirrored.
  This cut the cabin's self-intersections from 42,934 to 3,394 per solid and the rear clam's from 6,042 to 2,338.

## What has not worked (yet)

- **It is still a mesh, not CAD.** There are no NURBS here. Experiment 03 tries the route to CAD.
- **The quad layouts are automatic.** QuadWild follows curvature, not design intent: the quads don't follow the panel's main directions the way a
  designer would lay them. Its defects depend on density, so each panel needed a different scale and a repair pass.
- **Doors:** 3–5 self-crossing quads at the window-frame tip.
- **Cabin:** the short cowl stubs at the base of the windscreen are missing. About 3.5 % of the cabin's surface
  (hidden double layers and the A-pillar return edges) was removed before thickening.
- **Softened details:** the front vent rims and the badge area lost some crispness in the remesh.
- **Leftover self-intersections in the solids,** mostly in the cabin (rain-gutter tube, window-frame corners) and the rear clam (arch lips, lower
  edges). There the material is too thin for 3 mm. The solids are still closed, and most slicers merge such overlaps, but check those spots.
- **Things we abandoned:** `relax.py` (broke symmetry), `fix_local.py` (moved vertices 25–55 mm), `thin_sheets.py` (opened holes), and the
  first 3 mm shell (`quads/shell.py`: inward offset with relaxation; thin spots and poke-through).

## Files

```
02-lamborghini-miura-p400-body-panels/
├── README.md
├── output/Miura_P400_body_panels_quads.blend   all 8 panels as quads, coloured, mm units
├── images/                                     renders and sections
├── qa/                                         scale, quad counts, quad and solid checks (JSON)
└── scripts/
    ├── quads/            extract → visibility → clean → peel → QuadWild → mirror → repair → assemble
    ├── quadwild_config/  QuadWild-BiMDF settings used per scale
    └── thicken/          hidden-layer removal, SDF thickening, verification, assembly
```

Requirements: Python 3.11+, `numpy scipy trimesh networkx matplotlib`, Blender's `bpy` module, `igl` and `pyvista` (for thickening),
`embree`/`pyembree` for fast rays, and a QuadWild-BiMDF build.
