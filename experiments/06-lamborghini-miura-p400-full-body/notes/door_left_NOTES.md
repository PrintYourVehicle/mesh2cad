# Miura P400 door, left: notes

Result: a **109-quad** cage (128 points, 27 creases, 13 pinned corners), fitted to the peeled target. **p99 1.16 / 1.27 mm**
(surface to mesh / mesh to surface, uniform area) and **max ~5.1 mm** in both directions. It meets the p99 goal. It misses the
max goal (2.5 to 3 mm) at three small spots, listed below. The NURBS sheet is valid. SolidCraft's reader accepts the .blend, and
Blender's subdivision matches ours (p99 0.0). The limit surface has **no self-intersections**. Because of the door's topology
(next section), the cage has **6 poles, all on crease ends**.

## 1. What the door is (measured)

The most important finding: **the door is not a disc. It has genus 1.** The game mesh has one boundary loop and an Euler
characteristic of -1 (V 665, E 1898, F 1232). Cause: the window frame's outer bar is a **closed flat tube**, about 30 x 3.5 mm in
cross-section (`door_left_read_bar_sections.png`). It is joined to the door top at its root (y 557 to 641) and to the frame header
at its top. The "thin fin" in the brief is this tube. Because of this:
- `layout.Panel` cannot be used. LSCM needs a disc and fails with "Triangulation is invalid".
- A quad cage of a genus-1 surface with one boundary **must** have irregular points. The total is
  Σ(4 − valence) over interior points + Σ(3 − valence) over boundary points = 4χ = −4. A plain grid with no poles is impossible
  here. This is topology, not a layout choice.

Features, read from sections (`door_left_read_*.png`). Chain ids are from `door_work/chains.py` on the target at 8°.

| Feature | What it is | Measured |
|---|---|---|
| Skin | gently curved, z 170 to 610 | x 835 to 873; faceted in horizontal bands by the coarse game mesh (0.5 to 1 mm chord bands show in the deviation map) |
| Shoulder (row r3) | rounded convex bend from the skin to the ledge, **not a crease** | chain c55, 1157 mm, mean 18°/edge, z 592 to 622 |
| Ledge (window sill) | flat, about 50 mm wide, turned inward | soft second line c21 (17°/edge) becomes row r4 |
| Ledge inner edge | outline; V tip at (709, −439, 616); a 13 mm jog at y −208/−195 | turns 76°, 53° and 46° (pinned as corners) |
| Sail | inner window-frame wall, about 65°. It grows out of the ledge as a step that **starts at zero height at y ≈ 430** (3 mm high at y 440, 25 mm at y 540, 90 mm at y 580; `door_left_read_sail_foot.png`) | foot = concave c45/c47 (30 to 45°/edge at the rear, about 10° at the front); top = **lip fold** c50, convex 38°/edge, about 90° |
| Lip | inward flange 12 to 19 mm along the sail's front edge. **Not a rolled edge, so it was kept** | free edge = outline |
| Bar (frame's outer member) | closed tube. Square front face with corners OF (c36, 81°/edge) and IF (c13 + c35, 79 to 96°/edge); the rear is a thin rounded knife (c2, 133° in one edge) | width 37 mm at the root, 20 mm at the top; thickness 3.3 to 3.9 mm |
| Bar root | the bar's outer face rises from the shoulder (concave c38, 21°/edge, x 797). Its inner face meets the ledge along **c7, concave 97°** (x 795, y 557 to 641). The roots of the two faces are only 2 mm apart | the rear knife foot is the outline point (795, 641, 621) |
| Cap (frame header) | a 3 mm hairpin plate over the sail top: upper plate (free edge x 580 = outline, with an 18 mm jog at y 728), the fold F2/F1 (c128/c144, 67° + 111° = 180°; these are the bar's OF/IF carried over the top), the lower sheet joined to the sail top, and a rear bullnose | x 580 to 635, y 690 to 745 |

Rolled edges: the front edge, the bottom edge, the lower rear edge and the ledge's inner edge each have a 2 to 5 mm roll. These
were peeled. The window frame has **no** roll: the lip is 12 to 19 mm, and the cap and bar are 3 mm double layers. It was kept
whole. `peel_edges.py` peels all edges at once, and at 6 mm it also ate parts of the lip and some triangles at the bar root. So I
used a copy, **`door_work/door_peel.py`**, which peels only the edges with a roll and protects the bar root. It removed 1.97 %
of the area, and the target still has genus 1. → `targets/door_left.obj`.

## 2. Layout and why

The builder is **`door_layout3d.py`**, a new tool with a door_ prefix (`layout.py` is unchanged). It uses the same method as the
layout tool, but works in 3D: named nodes snapped to the mesh, explicit quads, and crease tags pulled onto feature polylines. The
output is the same cage and lines JSON as `Panel.write(mirror=False)`. Layout script: `panels/door_left.py`.

- **Rows:** r0 bottom, r1, r2, r2b, r3 shoulder, r4 ledge line, r5 ledge inner edge / sail foot. Sail rows: s0 (z 650), s1 (710),
  s2 (790), then the sail top.
- **Columns:**
  - C0 front edge (continues round the ledge's front end to the V tip);
  - C0b (needed: without it the ledge's curved inner edge bulged 15 mm past the outline);
  - C1a and C1b, the two corners of the jog. They are 13 mm apart at the ledge and spread to 230 mm at the bottom;
  - C2;
  - C3 = the lip's free edge;
  - C4 = the lip fold;
  - C4b, a sail line (added so the cap fold has a middle point);
  - C5 = the bar's front feet, and also the sail's middle line;
  - C5b (skin only; it continues up the bar's outer face as its middle line OM);
  - C6 = the rear outline.
- **Bar:** a tube with 5 lines around it (OF, OM, Ro, Ri, IF), stations at t = 0.12 / 0.35 / 0.6 / 0.82, and the top ring at the
  cap's outer edge. The root opening is cells r3..r4 × C5..C6 left out of the grid. Its rear side is the outline, so the two rear
  root points are ordinary 3-face boundary points.
- **Cap:** the tube's four faces carry on into the header. The front face becomes the fold strip (F1–F2). The inner face becomes
  the lower sheet, which joins the sail top line. The outer face becomes the upper plate, which ends at the free edge. The rear
  face becomes the bullnose, which ends at the outline. The cap's front is closed by one quad.
- **Creases:**
  - lip fold;
  - sail foot;
  - c7, the bar inner face meeting the ledge;
  - the bar's outer root (fin_out, sharpness 2);
  - OF and IF along the bar and across the cap's fold;
  - the sail top line (ltop).
  
  Every crease is sharpness 3, except fin_out at 2. **Top vs bottom was checked by height in sections.** The lip fold is the step's
  top (z higher, convex). The sail foot is its bottom (concave). F2 (upper plate side, z 876 to 878) is above F1 (lower, z 874 to 876).
- **Pinned corners:** the bottom corners, the V tip, both jog corners, the lip start (731, 409, 615), the skin's rear-top corner,
  the plate front corner, the plate jog corners (two), the cap rear outline point, and the bar's two front feet.
- **Poles (6, all at crease ends, forced by genus 1):**
  - valence 5 at the bar's front feet (r3_C5, r4_C5) and at the bar's top front corners (e_OF, e_IF);
  - valence 3 at the front end of the cap fold (c_F2f, c_F1f), where the fold strip ends against the cap's front quad.
  
  Boundary points with 3 faces: r3_C6 and r4_C6 (bar root rear), r5_C3 (lip start), t_C6 (sail rear edge top), t_C3 (plate front
  corner). Check: −4 + 2 − 5 + 3 = −4 = 4χ.
- **Quad count:** 109 = 40 skin + 17 ledge + 16 sail/lip + 25 bar + 11 cap. The skin is dense at the rear only because the five frame columns have to reach the
  bottom edge (spacing about 40 to 70 mm there, against about 300 mm at the front).

## 3. Numbers (pipeline quality stage, 60k uniform-area samples)

| | p50 | p99 | max |
|---|---|---|---|
| surface → mesh | 0.21 | **1.16** | 5.08 |
| mesh → surface | 0.21 | **1.27** | 5.07 |

- Cage quality: `109 quads; corner angle min 5 p5 34 max 175; quads with an angle < 40: 23; interior poles 6 (on creases 6); irregular boundary vertices 5`.
- The quads with the smallest angles are thin by nature. The upper-plate middle quad (5°) narrows to the 9 mm gap between e_OF
  and e_OM. Then come the bar's front face (3.5 mm wide, 9 to 14°), the cap front and fold quads (10 to 16°), and the ledge cell
  between the jog columns (12°).
- NURBS: 109 B-spline faces, sewn at 0.01 mm, valid, 40 free edges = the 40 open cage edges, interpolation error max 0.10 mm.
- SolidCraft reader: FORM accepted, 109 quads, 27 edge creases, 13 vertex creases.
- Blender vs ours: p99 0.0, max 0.0.
- Self-intersections of the limit surface (`door_work/selfx.py`, BVH): **0**.
- The skill's `deviation.py` flags 3.8 % of normals as "against the target". This is most likely a false alarm on the 3 mm double
  layers (bar, cap), where the nearest target face can be the opposite layer. I have not proved this.

**Where the worst spots are** (`door_left_dev.png`, `door_left_sec_final.png`):

1. **Bar root, outer face, y 600 to 620, z 620 to 635: 4.7 to 5.3 mm.** The fitted outer face flares into the skin instead of
   meeting it at the mesh's tight concave corner. The rear root cell runs from the skin's rear-top corner (806, 635, 610) to the
   knife foot (795, 641, 621), and that pulls the rear of the root outward. Here the inner and outer faces of the bar are 2 mm
   apart. With fin_out at sharpness 3 the two layers crossed (28 triangle pairs), so it is at 2, which costs a little accuracy.
2. **Cap, under the plate at the inner elbow (627, 725, 867): 5.5 mm (mesh → surface).** The tube's inner face turning into the
   lower sheet is rounded off. Creasing that elbow brought it closer, but it made the lower sheet cross the upper plate, which is
   3 mm away (208 triangle pairs). So it is left uncreased.
3. **Cap front underside / lip top, (597, 682, 863): 4.5 mm.** The 2 to 3 mm hairpin at the header's front end
   (y 690 to 700) is smoothed over. Only one quad closes it.
4. **Lip start (735, 450, 623): 3.0 mm.** This is where the sail step grows from 0 to 10 mm over 40 mm of y. The flat lip there is
   pulled up by the s0 row.
5. Lesser spots: the front-bottom corner and the rear edge near (850, 394, 230), at 1.9 to 2.8 mm.

## 4. Mistakes made and corrected along the way

- **`sharp_path` wandered between chains:**
  - The ledge line followed the shoulder, so rows r3 and r4 coincided and gave degenerate quads.
  - The sail foot picked up stray edges.
  
  Fixed: the design lines are now waypoint polylines (`wline`) through the measured chain points.
- **The skin's rear-top corner was taken as the bar's outer-rear foot.** As a result the fin_out crease ran diagonally. The root
  error was 6.6 mm; after the fix it is 5.3 mm.
- **The bar's front feet slid 17 mm along their line during the fit.** The hold did not stop it. They are now pinned (corner=True).
- **First layout without C0b, C4b, r2b or s0:** p99 2.7 / 2.3 mm and max 15.6 mm (the ledge's inner edge). Adding those four lines
  brought p99 to about 1.2 mm.
- Tried and **rejected**:
  - crease on the cap's inner elbow (self-intersection);
  - fin_out at sharpness 3 (self-intersection);
  - `--hold 1.5`: p99 1.02 / 1.10, but skin control rows slid up to 40 mm. I kept the default hold of 3 to keep the layout.

## 5. Open issues

- **3 mm solid:** the bar (3.3 to 3.9 mm) and the cap (3 mm hairpin) are closed double layers. An inward 3 mm offset of these
  thin layers will collide with itself. In CAD terms the frame is better made as a **single sheet** there: the bar's outer face
  and the upper plate, thickened by the wall. That would also drop the genus and the poles. It is a modelling decision, so I did
  not make it. I did not run the sdf, solid or checks stages.
- The poles on crease ends at the bar junctions are required by the topology of the mesh as it is.
- The right door is a mirror of this one, made by mirroring (`mirror_panel.py`, `mirror_outputs.py`).

## Files

- `targets/door_left.obj`, `panels/door_left.py`, `door_layout3d.py`
- `door_work/`: `door_peel.py`, `chains.py`, `fit.sh`, `poles.py`, `selfx.py`, `devmap.py`, `rview.py`, `mview.py`
- `out/door_left_{cage0,lines,fit}.json`, `door_left_fit_limit.npz`, `door_left_layout.png`, `door_left_dev.png`,
  `door_left_sec_final.png`, `door_left_read_*.png`, `door_left_qa.json`, `door_left_NURBS_surface.step/.brep`,
  `door_left_SubD_cage.blend`

Reproduce: `door_work/fit.sh` (defaults: ELB=0, FO=2, LF0=3, OMY=628), then
`python3 pipeline.py door_left door_left_fit.json targets/door_left.obj --stages quality,nurbs,blend`.
