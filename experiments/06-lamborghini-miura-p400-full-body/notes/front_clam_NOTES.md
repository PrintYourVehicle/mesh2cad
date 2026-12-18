# Miura P400 front clam: notes

The front clam is the largest and busiest panel: bonnet, both front wings, the nose, the chin, the headlight pods, the
bonnet vent and the chin slot. It is laid out on the +x half, mirrored and welded at x = 0.

## Result

| | |
|---|---|
| Cage | 468 points, **394 quads**, 118 creases (all semi-sharp), 40 corner points |
| Poles | 24 interior poles, **0 on creases**. All of them are corners of the rings round the vent, the headlights and the slot, in flat surface |
| Quads with a corner under 40° | 38 (min 10°): thin rim strips of the rings and the narrow centre bars between the vent and slot halves |
| Surface → mesh (uniform area) | p50 0.40, p99 3.02, max 7.5 mm |
| Mesh → surface | p50 0.40, p99 3.16, max 6.3 mm |
| Self-intersections of the surface | 0 |
| NURBS sheet | 394 faces, sewn, valid; free edges = the cage's 160 open edges; within 0.22 mm of the limit surface |
| Blender vs ours | max 0.002 mm |
| 3 mm print STL (two halves) | watertight, 4957 cm³ per half, 38 intersecting triangle pairs, back depth median 2.96 mm |
| 3 mm CAD solid | 948 faces, valid, 9877 cm³; **224 self-intersecting faces (OpenCASCADE BOP)**, wall p5 2.70 / p50 2.95 mm |

The deviation is well above the small panels' (~1 mm). Sections show why: the game mesh's bonnet and wings are made of
100–300 mm flat facets with kinks between them. The surface runs smoothly through the kinks and misses them by 2–3 mm
(chord sag). Creasing each kink would follow the mesh, but it would put low-poly facets into the CAD surface.

## Target

- `targets/front_clam_sym.obj`: the clean panel with the mouth-end pockets removed (`fc_prep.py`: 540 faces facing into
  the mouth), rolled edges peeled at 6 mm (`peel_edges.py`), then made exactly symmetric from its +x half. The peel removed a
  30 mm strip at the −x arch front corner only, on one side. A symmetric fit could not cover it and showed a 28 mm "error".
- The 1.5 mm step at the centre seam (x ≈ 8–10) is not modelled.

## Layout (`panels/front_clam.py`)

The layout is an L-shaped grid on the flat map of the half (rows i… front to back, columns j… centre to bottom edge), with
cells removed for the openings and inset rings round them.

| Line | What it follows |
|---|---|
| column j0 | centre line (welded) |
| columns j1, j1a | bonnet; j1a gives the vent's inner corners short spans |
| columns j1b, j1c | j1c ends on the rear edge's 40 mm jog (outline corners −53° / +48°) |
| column j2 | **valley** (chain 102, 12° concave): crease, sharpness 2, rows i0b–i3 |
| column j2c | support line 45 mm inboard of the crown |
| column j3 | **crown** (chain 4, 28° convex): crease, sharpness 3, rows i0b–i4 |
| columns j3b–j6 | wing side down to the bottom edge |
| row i9 | **nose leading edge** (chain 18): crease, sharpness 3 |
| column j3b in the chin | **chin lip** (chain 40): crease, sharpness 3 |
| rings | vent: crest crease 6 mm out (sharpness 3) + edge; headlights: pod rim (chain 121) + flange (HLFL) + edge; slot: edge only |

## Mistakes made and corrected

| # | Mistake | How it showed | Fix |
|---|---|---|---|
| 1 | Three outline corners guessed as points on the edge, 30–70 mm off the real corners (rear wing bottom, arch rear, arch front) | Mesh not covered: 36–48 mm | Corners taken from the outline's turning angle |
| 2 | Front-corner rows i8–i10 started at points that are stacked along the turning column j3 | Quads of 3–17° | Rows bend with the mouth end (a 230° concave corner): explicit map positions, every cell checked convex |
| 3 | Chin row from the mouth end to row i11 was 300 mm long | 11–15° quads, 15 mm misses | Row i10b along the chin lip's 25 mm jog; a special mouth-end cell |
| 4 | Ring nodes moved toward the opening's centroid | The slot ring's nodes slid along its long sides | Ring levels on a cleaned, mitred offset of the opening's outline, nearest point |
| 5 | Vent and slot corners on plain nodes with long spans | The surface bulged 15–17 mm into the openings | Edge corners `corner=True`, column j1a for short spans |
| 6 | Diagonal creases at the vent's rim corners (to hold the corners) | 224–1200 self-intersecting triangle pairs on the 21 mm centre bar | Removed. The slot's rim loop was also removed (4–6 mm cells folded) |
| 7 | Crown creased with no support line | Bulged 6–10 mm over the flat strip next to it | Support column j2c |
| 8 | Crown and valley creases ran through ring corners (poles) | 18 poles on creases | Creases stop one row short |
| 9 | Crown sharpness 2.5 | Blender's surface differed from ours by 0.9 mm (fractional sharpness) | Integer sharpness only |
| 10 | The right print half was thickened outward | The CAD solid's back skin was on the wrong side for one half; volume came out negative | `thicken_core.py` keeps the input's orientation after fixing the winding; the right half is now the mirror of the left |
| 11 | The fitter let 2 points slide across x = 0 | The chin slot's centre folded | The fitter now keeps every point on its side of the mirror plane |

## Open issues

- **CAD solid: 224 self-intersecting faces**, at the chin slot, the chin tab and the vent's outer end. The inner copy of the
  cage meets the outer skin where features are only a few mm across. The print STL is the one to print.
- **Thin CAD-solid wall at the rear-edge jog** (x ±250, y −710): down to 0.5 mm.
- **p99 3 mm**: chord sag of the game mesh's facets (above), and the crown's end at the headlight (y ≈ −1480, 5 mm).
  The crown crease stops one row short of the headlight ring's corner pole.
- **24 poles** at ring corners. Experiment 05's hood had none, because its vents were cells cut out of the grid. The front
  clam's openings are rounded (headlights) or sit in curved surface, so we used rings.
