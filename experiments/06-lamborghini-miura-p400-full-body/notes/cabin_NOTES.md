# Miura P400 cabin: SubD cage to NURBS (experiment 06)

Files: target `targets/cabin.obj` (built by `cabin_work/make_target.py`), layout `panels/cabin.py`, cage `out/cabin_cage0.json`,
crease targets `out/cabin_lines.json`, fit `out/cabin_fit.json` + `cabin_fit_limit.npz` (`--mirror-x 0`), map `out/cabin_layout.png`,
views `out/cabin_fit_views.png` (cage + deviation), QA `out/cabin_qa.json`. Helper scripts I wrote are in `cabin_work/` (section,
zoom, view tools; `cabin_peel.py` is a cabin copy of `peel_edges.py`, see 1c). No shared file was edited.

## Result

| | |
|---|---|
| Cage | **116 quads** (58 per half), 189 points, **0 poles** (0 on creases), 38 crease edges (6 semi-sharp at 3), 40 pinned corners |
| Cage quality (fitted) | `116 quads; corner angle min 25 p5 58 max 154; quads with an angle < 40: 4; interior poles 0 (on creases 0); irregular boundary vertices 8 (concave hole corners expected: 8)` |
| Deviation, uniform area (devwhere, 40k samples) | surface to mesh p50 **0.23** / p99 **1.08** / max **2.20** mm; mesh to surface p50 **0.23** / p99 **1.09** / max **2.11** mm |
| Same, pipeline quality stage (60k samples) | surface to mesh 0.226 / 1.092 / 2.774; mesh to surface 0.225 / 1.092 / 2.248 mm |
| NURBS sheet | 116 B-spline faces, sewn at 0.01 mm, valid, 146 free edges = the 146 open cage edges, interpolation error max 0.112 mm |
| SolidCraft reader (blendcheck) | accepted: 189 points, 116 quads, 38 edge creases, 40 vertex creases |
| Blender subdivision vs ours | p99 0.0, max 0.0 mm (30,864 points) |

Where the worst spots are (all under 2.3 mm):
- **Buttress waist groove** (x 795, y 650 to 800, z 630 to 655), up to 2.1 mm both ways. The waist is a small step: a convex line (c26) about 20 mm above a
  concave fold (c12), and at the fold the game mesh has a 2 mm inward notch. The cage has a line on each (creased) but does not follow the notch.
  It is facet-sized detail, so I left it.
- **Pillar-foot facet** (x 750 to 760, y −205 to −213, z 605 to 612), up to 2.0 mm (the 2.77 mm max in the pipeline sample is here). It is a 30 mm facet where the
  pillar's outer face ends. The mesh has a small ledge (c9) that the single cell rounds off.
- **Shoulder** (781, 733, 692): 1.4 mm. **Roof near the header** (413, 184, 943): 1.4 mm (the game mesh's own 200 mm facets).

## 1. Target: what was dropped and why (both sides, measured)

a. **Debris, 2 × 14 triangles (24,113 mm² each), dropped.** It is a copy of the roof skin over the filled vent area (x ±149 to 452, y 691 to 770),
   **1.25 mm under** the roof (signed distance p5/p50/p95 −1.59/−1.27/−0.79 mm, normals parallel, dot 0.998). It is a hidden layer (the vent's base plate
   left over from filling the vent slots). Note: `peel_edges.py` treats its outline as a panel edge, so it ate a ring of the real roof around it
   (`out/cabin_peel_compare.png`). Drop it first, then peel.

b. **Door-jamb wall and shelf at the pillar foot, dropped** (9,699 mm² wall + 6,595 mm² shelf, both sides). Behind the end of the windscreen-base strip, a
   vertical wall 22 mm high (top c4 at z 613 to 615, bottom c2 at z 593, checked by height) drops to a wedge-shaped shelf at z 593 (x 703 to 775,
   y −216 to −440). I cast rays over the hemisphere of each face's normal against the other panels. 99 % of the wall's rays and 97 % of the shelf's
   rays are blocked, 86 to 94 % of them by the door. It is the door shut area, hidden when the door is closed. Keeping it would have needed a doubled
   wall line plus a wedge row with a degenerate tip. The small visible facet where the pillar's outer face ends (17 % blocked) is **kept**.

c. **Rolled edges, peeled only where they exist** (`cabin_work/cabin_peel.py`, 6 mm). Sections across the edges (`cabin_sec_rolls.png`) show a roll
   about 5 mm wide, with two crease rows at 2.3 and 4.7 mm from the edge, on these edges: the roof's rear edge (c57/c58 in the raw mesh), the buttress
   rear and front edges (c27/29, c34/35), the roof-to-buttress top edge (c41/42), the buttress bottom (c49), and the cowl front edge (c17 to c21, 4 to 5 mm).
   There is **no** roll on the windscreen glass edge, the side-window top edge, the A-pillar edges or the header.
   - The shared peel tool peels every edge. On the cowl, which is only 10 to 15 mm wide between x 360 and 740, it also peeled the glass edge and cut the
     strip in pieces (`out/cabin_peel_compare.png`).
   - My copy peels only boundary stretches that have a crease 1.5 to 6.5 mm in from them (`out/cabin_peel_selective.png`, green = judged rolled).
     It removed 3.1 % of the area.

d. **Made exactly symmetric** (+x half mirrored). The game mesh is triangulated differently on the two sides, so the peel took the whole −x cowl
   between x −366 and −530 (86 mm hole) but only 4 mm on +x.

e. **Leftover roll cut off.** Two bits of roll survived the peel because long triangles reach past 6 mm:
   - the buttress bottom edge for y < 650 (cut along the roll crease, 4.2 mm above the edge; 2,214 mm²);
   - the last 40 mm of the buttress front edge at its bottom corner (432 mm²).

## 2. Features (current target chain ids; angle = mean bend; heights checked)

- **Roof**: smooth dome, z 963 (centre) to 920 (side). The filled vent area is smooth, so no feature.
- **Rain gutter** along the roof side, three faces:
  - roof → **roof-edge crease c18** (convex, 43°, z 919 to 893) → drop face (13 mm, down and out) → **lip crease c1** (65°; c6 is a duplicate row 1 mm away) →
    under face (27 mm, facing down and in) → side-window top edge F.
  - The under face is visible (65 % of rays escape), so it is not a hidden return. **Kept.**
  - A single closed "rain-gutter tube" does not exist in this mesh: the gutter is an open three-face profile.
- **A-pillar**: a V of two flat faces (windscreen face 18 mm, outer face 20 mm) on **crease c3** (63°; c2 is a duplicate row 0.7 mm away), with glass
  on both sides. The gutter's two faces turn into the pillar's two faces at a **mitre** at the windscreen top corner. The mesh edge there (566,160,909)–(540,160,901) bends **38°**,
  and the lip crease kinks **42°** into the pillar crease.
- **Windscreen base (cowl)**: one strip, flat within 2 to 5 mm, z 615 to 621. It is 10 to 15 mm wide from the pillar foot to x 365, then widens to 53 mm at the centre,
  with two corners on its front edge at (365,−629) and (307,−677). It has a soft 8.6° valley line (c10), left smooth.
- **Behind the side window**: the gutter ends in a slit (the side window's top rear corner, boundary from (560,750,869) to (587,750,877) to (578,757,893)).
  Behind the slit:
  - the roof-edge line continues as a shallow valley **c21** (concave 15°, about 5 mm deep);
  - a **ridge c19/c20** (convex 27°, two rows 2 mm apart, z 896 to 888) sits 25 mm outboard;
  - the convex roof-edge crease and the concave valley form one line whose bend changes sign at the slit (a small flip-flop).
- **Buttress (sail)**: ruled. Horizontal sections are straight lines within 0.1 to 0.7 mm (z 220 to 560), so one cell across is enough. The waist is a step:
  convex **c26** (10.8°, z 658 to 667) above concave **c12 / c17** (13° to 40°, z 624 to 645).

## 3. Layout (`out/cabin_layout.png`, `out/cabin_fit_views.png`)

A plain grid with no poles. The half is one long strip (gutter → pillar → cowl) with the roof block on one side of it and the buttress column hanging off behind the slit.
- **Roof**: 4 × 4 cells. Columns: centre, 3 plain lines, and the roof-edge line L_J. Rows: header, 3 plain lines (y about 290, 450, 610), and the rear edge.
  - The rear edge kicks back 46 mm at (525,776) to (555,821). Column 3 ends at the kick corner, and the last row there becomes a one-cell **tab**.
    Without this, a 1-segment rear edge would have cut the corner by 16 mm.
- **Gutter**: 2 rows (drop face, under face) × 4. The roof's cross lines run on across the gutter to F, so lines run edge to edge.
- **Pillar**: the same 2 rows (windscreen face | crease | outer face) × 4 down to the foot.
  - At the windscreen top corner, the cross line RC–PX–Ft is the mitre (creased). RC is an ordinary concave corner of the windscreen opening (3 faces).
- **Foot**: the pillar crease runs on to the wall-top edge. The outer face ends in one cell (the facet). From there the cowl is one row of 13 cells to the centre.
  - Stations are about 45 mm apart on the narrow curved part. With about 100 mm spacing, the boundary B-spline cut 5 to 7 mm into the 10 mm strip, and the fit
    pulled the front edge toward the glass edge (mesh to surface 6.6 mm, `cabin_bnd_cowl.png`).
- **Buttress column**: one cell wide from the tab down to the bottom edge. Rows: valley (L_J), ridge, 2 shoulder rows, waist top, waist bottom, 5 rows below.
  - The row at z 217 holds the chamfered bottom corners; without it, 3 to 4 mm error.
- **Slit apex N_E** (578,757,893): a boundary point with 4 faces (the slit's interior angle is 360°). It is listed among the "irregular boundary vertices".
  It is not an interior pole.
- **Creases**:
  - sharp (10): roof edge c18, gutter lip c1, pillar c3 (on to the wall-top edge), mitre, waist bottom c12. The mesh creases are single-vertex kinks, and sections
    show sharp creases sitting on them (`cabin_secs_gutter.png`).
  - semi-sharp 3: ridge c19, waist top c26, the foot facet fold (c9, 21°).
  - not creased: the valley c21 (soft).
- **Corners pinned**: windscreen top corner, the slit ends, the side-window rear corner, the ridge ends, the rear-edge kick corners, the cowl front-edge corners,
  the facet corners, the buttress waist and bottom corners, and the mitre kink PX (an interior crease vertex).

## 4. What did not work / what I changed on the way

- Fit 1 (no mitre crease, 1 waist line, cowl stations about 100 mm, asymmetric target): p99 2.75 / 3.03, max 86 mm.
  - The 86 mm was the missing −x cowl (1d).
  - The 8.5 mm was the gutter under face sagging at the uncreased mitre (`cabin_secs_v1.png`).
  - The 5.4 mm was the waist step modelled as one line.
- Making the waist **fully sharp** did not remove the 2 mm notch error.
- Moving the bottom row up to z 217 **without** keeping the z 290 row made the lower buttress worse (1.9 mm at z 280 to 420). I kept both rows.
- The shared `pipeline.py`, as it was then, also started the SDF (`thicken`) stage, because named stages did not limit what ran.
  - I stopped that process after a few minutes and deleted its partial output.
  - `out/cabin_surface.stl`, written by that run, is still there.
  - The quality, NURBS and blend results above are complete.

## 5. Open issues

- The 2 mm waist notch and the pillar-foot facet ledge are not followed (see above).
- The cowl's front edge is the peeled edge: the narrow part is about 4 mm narrower than the raw mesh, and the wall top is about 2 mm inboard of the real edge.
- The shelf and wall at the pillar foot are not modelled (hidden by the door). If they are wanted later, they need a separate small part.
- 4 quads have a corner under 40° (min 25°): cowl cells at the front-edge corners and the facet. They come from the outline shape.
