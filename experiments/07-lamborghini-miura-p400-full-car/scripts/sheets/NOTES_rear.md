# Rear clam secondary pieces and tail panel (experiment 07)

Rebuild: `python rear_build.py` (curves, fit, cages), check: `rear_check.py`, pictures: `rear_show.py shade|zebra` (img/rear_*.png).
New plain grids, not the experiment 06 cage. Fit: mesh vertices with robust weights + third-difference fairness + edge curves
(face and tail panel also use facet samples, because those areas are nearly flat and have almost no interior vertices).

| cage | sheets | quads | poles | surface to mesh p50 / p90 / p99 / max (mm) |
|---|---|---|---|---|
| rear_frame.json | rail L+R (crest to engine opening / tail gap), front bar, rear bar, opening lip L+R | 234 | 0 | 0.35 / 1.71 / 4.35 / 8.6 |
| rear_face.json | face, bevel L+R, lower return, lower side lip L+R | 94 | 0 | 0.05 / 1.02 / 3.37 / 5.3 (light opening left out) |
| tail_panel.json | one sheet, creases (sharpness 3) at the valley and the top edge | 36 | 0 | 0.11 / 0.51 / 2.99 / 7.6 |

- Sheets inside a cage are NOT welded (`parts` lists the faces of each). Hard edges are sheet borders: neighbours share the same
  edge control points, so the limit edges match and sew. No creases are needed except in the tail panel.
- Curves: `rear_crest` (starts x 606.0 y 835.1 z 884.8), `tail_edge` (starts where rear_crest ends, runs to x = 0), `taillight` (closed, on the face).
- The FACE HAS NO HOLE: trim it with `taillight`. Outline is within 1.9 mm of the mesh's (p50 0.5).

Known faults
- The skin misses the mesh by up to 7.5 mm at the lower outer tail corner (757, 2095, 350), p50 1.7 along the tail edge; the bevel follows the skin there.
- Worst frame spots: opening corners at the rear bar (543, 1613, 657), 8.6 mm: the lip rounds a small game-mesh step.
- The 1.5-4 mm seam step between the bars and the rails (x 548) is averaged out, not modelled. The 3 mm tail-light bezel recess is not modelled.
- Tail panel's side edge cuts the valley corner (507, 2067, 521) by up to 7.6 mm. Front bar's front corner is 2.6 mm off.
- Zebra is clean on the face and the tail deck; the narrow rails and the bevel's outer corner still show small tight stripes.
- Arch flange not included (skin/arch work). Not tried: STEP export, sewing, Blender/SolidCraft reading, self-intersection check.
