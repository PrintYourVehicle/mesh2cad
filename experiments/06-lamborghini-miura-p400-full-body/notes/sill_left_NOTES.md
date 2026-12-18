# Left sill cover (Miura P400): SubD cage → NURBS — notes

## Result
- **75 quads, 98 points, 0 poles** (interior or on creases). The only irregular boundary points are the 4 corners of the intake opening, which is expected.
- Fitted cage quality: `75 quads; corner angle min 24 p5 54 max 157; quads with an angle < 40: 5; interior poles 0 (on creases 0); irregular boundary vertices 4`.
- Deviation, uniform area, 60k samples (pipeline `quality` stage):
  - surface → mesh: p50 0.21, **p99 1.22, max 2.56 mm**
  - mesh → surface: p50 0.22, **p99 1.23, max 2.56 mm**
  - `devwhere.py`/`sill_worst.py` with 40k samples: 1.23 / 1.24 p99, max 2.22 / 2.51 mm. 2.9 % of the area is above 1 mm.
- NURBS sheet: 75 B-spline faces, sewn at 0.01 mm, valid, 46 free edges (= the open cage edges), interpolation error max 0.14 mm.
- `.blend`: accepted by the SolidCraft reader (all quads, 42 edge creases, 7 vertex creases). Blender vs ours: p99 0.0, max 0.2 mm.
- 42 crease edges, all semi-sharp except one fully sharp segment (see the table below). 7 pinned corners.
- p99 is 1.2 mm, a little above the ~1 mm aim. Where that comes from is explained below.

## Target (`targets/sill_left.obj`, made by `sill_make_target.py`)
1. Source: `panels_clean/miura_p400_sill_left.obj`, the x > 0 piece of the cleaned sill covers. It has 993 triangles and x 630..862.
2. **Ragged holes are cleaning damage, so I put the triangles back.** Comparing the cleaned piece with the raw game mesh (`/tmp/m2c/assets/.../panels_raw/miura_p400_sill_covers.obj`) shows:
   - every cleaned triangle is also in the raw mesh;
   - the cleaning removed 32 triangles, all of them in the flat underside flange (z 1..7, y 56..783). That left the zig-zag notches along the inner bottom edge (the white specks in the renders).
   - The underside is invisible from the viewpoints, but a real sill is a continuous sheet. So rather than having the surface span gaps, I restored the 32 original triangles (31 400 mm²) unchanged. The fit is therefore checked against real data there. There is no gap left for it to dip into, and the fit's boundary is not pulled toward notch edges (the fitter's boundary term pulls toward every mesh boundary, so leaving the notches would have pulled the bottom edge in by up to 40 mm).
3. **The diagonal slot (y 545..627, z 28..164) is a real opening, not damage.** It is in the raw mesh, and it has smooth modelled edges with a 2 mm roll on its front side. It is the forward-facing mouth of the step where the rear **bulge** stands 45-60 mm proud of the front wall, ahead of the rear wheel. That is the intake in front of the rear wheel, so it stays open: its cells are cut out of the grid.
4. **End returns peeled.** At both ends (y = −840 and the diagonal rear end, y 918..948), the game mesh turns the panel inward by about 20 mm in a plane facing ∓y (about 4 500 mm² each). This closes the channel like an end cap, i.e. fake thickness. It is removed like the rolls, because we add our own 3 mm wall with sharp rims. This is a judgement call: if end flanges are wanted, it is one extra creased column at each end.
5. **Rolled edges peeled with `sill_peel_edges.py`.** This is a copy of `peel_edges.py` that drops an edge-strip triangle only if its normal is turned more than 15° away from the nearby surface. The original drops every triangle with all corners within W of the edge. On this coarse mesh (30 mm triangles) that also removed a flat 3 mm strip along the whole bottom edge and a 1 480 mm² triangle of the top lip, which would have moved the outline.
   - Peeled: the 2 mm turned-down strip along the lip's inner edge (normal 25° off), the end strips, and the intake's rolls.
   - Area peeled: 0.9 %.
6. **Intake rear edge.** A 4-6 mm forward-turned strip was left along the intake's rear edge (normal ≈ (0.6, −0.8, 0)). This is the rest of the bulge's turned-in leading edge, and it was dropped (867 mm²). The opening's rear edge is now the bulge's leading fold.

Result: 762 triangles, 1 boundary outline + 1 hole (the intake).

## Features (measured on the target: chain id, mean bend, convexity, positions)
Chain ids are `layout.Panel(..., sharp_deg=8)` on the final target. They change if the target changes.

| Feature | Chains | Measured |
|---|---|---|
| Flat underside flange, inner edge | boundary | x 644 → 635, z 6 → 0 |
| Knee, lower bend | c19 (21°, convex), then c22 (50°) | x 726-729, z 20 → 13, y −836..171; behind 171 it is the foot bottom, x 722, z 10 |
| Knee, upper bend → **foot top** | c18 (15°, convex) → c20 (20°, **concave**) | front x 750, z 28-31. The mesh pinches the knee to one bend at y = 171. Behind that, the lower wall turns into a vertical foot: 0 mm tall at y 171, 23 mm at 282, 41 mm at 485. The upper line changes from convex to concave (a small "flip-flop"), so it is modelled as one line, creased only where the foot exists |
| Wall | — | straight in section. It tilts inboard toward the rear (~20 mm at z 100 between y −800 and 500) |
| Top fold, lower / main | c6 (**74°**) → c7/c11/c43 (30-50°) → c46 (47°) → c4 (34°) | x 846 → 836 at z 158-171. Over the intake it sweeps out to x 859 (y 590 → 630) and becomes the bulge's top corner |
| Top fold, lip side | c5 (42°) → c45 → c12 (19°, lip ridge) | front x 842, z 161. Rear: the lip ridge at x 813-824, z 176-179 |
| Ledge under the fold | inner: c8 (17°, concave) → c40 (60°); outer: c9 (45°) → c38 (54°) → c37 | Starts at y ≈ 56-171. About 6 mm wide at y 487 and 9-15 mm at y 547-600, then runs into the top edge of the intake. A ~3 mm bead (c39) above it is not modelled separately |
| Intake | hole L1 | front edge (732,545,44) → (816,610,164); top edge → (857,623,160); rear edge = the bulge's leading fold c32 (55°), which continues below the opening down to the flange at (741,534,6) |
| Bulge | — | 45-60 mm outboard of the front wall. Rounded top corner over 4 chains, c57/c50/c4/c1, 11-36° each |
| Rear knuckle | c51, c0 (9-10°), the bend in c16 | y ≈ 865-881 at all heights. In z-sections the bend is 10-27° |

## Layout (`panels/sill_left.py`)
Plain grid. All lines run edge to edge. No poles.

**Rows** (bottom → top):
- R0: flange edge (boundary)
- R1: knee lower / foot bottom
- R2: knee upper / foot top / intake bottom
- 3 wall segments
- T: ledge inner / intake top edge
- S: ledge outer / bulge's lower fold
- P: main fold
- Q: lip start / rear lip ridge
- RE: lip edge (boundary)

**Columns** (front → rear):
- K0: front edge
- K1: y −330
- K2: y 171, where the foot and ledge start
- K3: y 394
- KA: intake front edge
- KB: intake rear edge = the bulge's leading fold
- K5: y 700
- K6: knuckle, y ≈ 870
- K7: rear edge

The KA-KB strip has 2 segments, so the bottom of the U-shaped opening has a point at its lowest place.

**Why the layout is this way:**
- The front 1 m is a slowly twisting extrusion. Two columns, 500 mm apart, are enough there.
- Columns go where a feature starts:
  - K2: the foot and ledge creases start here.
  - K3: the ledge widens here.
  - KA/KB: the two sides of the opening.
  - K6: the knuckle.
- T and S are real creases only from K2 to the intake. In front of K2 they are uncreased lines spread 10-35 mm down the flat wall. The same applies to R2 ahead of the foot: in the lessons' terms, where the step has no height, the lines spread out instead of making a narrow strip.
- The intake is a cell block left without patches. Its edges are the L1 boundary (`path='bnd'`).
  - The sharp top-front corner of the opening is pinned (`corner=True`).
  - The top-rear corner is deliberately **not** pinned. Pinned, it held the surface 5 mm inside the bulge's front-top 3D corner, (862,633,159). Unpinned, the fitter moves that control point onto the corner and the error there drops from 5.2 to < 2.3 mm.
- Creases are tagged to their own chain polylines. Each line follows its chain, and its target is that line's xyz polyline through the chain vertices.

**Crease table:**

| Tag | Where | Sharpness |
|---|---|---|
| knee_lo | K0 → KB | 3 |
| foot_top | K0-K2: 2; K2-K3: 5; K3-KA: 10 (the only fully sharp part; this is where the foot is 23-41 mm tall with a crisp concave corner) | 2-10 |
| ledge_in | K2 → KA | 3 |
| ledge_out | K2 → KB | 3 |
| fold | full length | 3 |
| lip_start | front: 3; rear lip ridge: 2 | 2-3 |
| bulge_lead | KB below the opening, and from the opening's top-rear corner up to S | 3 |
| foot_end | KA below the opening | 3 |
| knuckle | K6, R0 → T | 3 |

Pinned corners: the 4 outline corners, plus the fold tips at both ends (the fold crease ends in a sharp tip on the outline), plus the intake's top-front corner.

## Where the remaining error is (both directions, worst spots ≥ 25 mm apart)
- **2.2-2.5 mm: the small step face below the intake** at (750-773, 543-560, 17-32) and the foot end at (722-725, 514-517, 7-11). Here the game mesh is a fan of 6 short chains meeting at one vertex (732,545,44), with a 15 mm hook in the y = 550 section. The cage has one cell for this face (with the 2-segment strip, two). I accept this as detail at the size of the mesh's own triangles.
- **2.2 mm: the rear knuckle where it meets the top corner** at (840,865,145). Two soft lines meet the rounded corner there.
- **1.6-1.9 mm:**
  - the front knee at y −836..−817 and y ≈ 0, where the mesh knee is a polyline with 2-3 kinks 10-25 mm apart and the SubD rounds it;
  - the ledge/bead at (833-835, 502-575, 163-167), where the 3 mm bead between S and P is not a separate line;
  - the restored underside flange near y 510, which has ±1.5 mm facet waviness.
- The p99 of 1.2 mm is spread along these semi-sharp corners. The surface rounds the polyline corners of a 30 mm-triangle game mesh.

## What did not work / was tried
- **Pinning both top corners of the intake:** a 5.2 mm miss at the bulge's front-top corner (above).
- **First KB top nodes on the chain positions:** T@KB and S@KB were 7-11 mm apart along the row direction, which gave a 4° sliver quad (and 11° in a later try). S@KB was moved "up" the column, to (860,634,166), and P@KB to (853,635,171): min angle 24-25°.
- **Sharper creases (5) on knee_lo / ledge_in / ledge_out:** worse (p99 1.29, max 3.5). Back to 3.
- **More fit rounds (20) or less fairness (0.005):** no gain (p99 1.23).
- **One segment across the intake strip:** the U-shaped bottom of the opening and the step face were 3-4 mm off. Two segments fixed most of it, for +6 quads.
- **`peel_edges.py` as is:** it moved the outline on this coarse mesh (above), hence `sill_peel_edges.py`.

## Quads under 40° (fitted cage)
- The step-face cell below the intake: 24°.
- The bulge cell behind the intake's top-rear corner: 26°.
- The foot-end/flange cell: 36°.
- The ledge cell ahead of the intake's top-front corner: 37°.
- The intake-top ledge cell: 40°.

All of them sit where the intake's diagonal edges meet the long rows, and the small angles come from that geometry.

## Files and tools (copies with a sill_ prefix; shared files untouched)
- `sill_make_target.py`: builds the target (steps above).
- `sill_peel_edges.py`: normal-based peel (above).
- **`sill_pipeline.py`**: a copy of `pipeline.py` with one change. When `--stages` is given, ONLY those stages run. In `pipeline.py`, a stage whose output files do not exist yet runs even if it is not named, so `--stages quality,nurbs,blend` on a new panel would continue into sdf/solid/checks. (Fixed since in `pipeline.py`.) The light stages were run with `sill_pipeline.py`; give the target as an absolute path, because the pipeline changes into `out/`.
- `sill_worst.py`: worst spots, both directions. `sill_render.py`: deviation tint, zebra and target renders. `sill_cageview.py`: cage over mesh in 3 projections. `sill_secs_cage.py`: sections with cage points.
- Pictures:
  - `sill_left_layout.png`: fitted cage, side / top / front, creases magenta, pinned corners black;
  - `sill_left_layout_flatmap.png`: LSCM map;
  - `sill_left_intake_render.png`, `sill_left_front_render.png`;
  - `sill_left_secs_front.png`, `sill_left_secs_rear.png`, `sill_left_secs_closeups.png`: foot top, ledge, bulge front-top corner, step face;
  - `sill_left_raw_secs.png`, `sill_left_raw_slot.png`: the source mesh before any work.
