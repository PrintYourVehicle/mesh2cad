# Designing a low-count SubD cage on a part's design lines

Worked example: a GT3 hood (1.4 × 1.45 m, two vents, two ribs, a scoop in front of each vent) → **126 quads**, deviation
median 0.14 mm, p99 1.2 mm. Scripts for that example are in the mesh2cad repo, experiment 04 (`scripts/layout/`).

## 1. Read the part
- Plot the mesh in a projection where it is close to a height field (hood/roof/door skin: top or side view). Colour it by height, and draw the
  feature curves and boundary loops on top.
- Cut **sections across every feature** before deciding how many lines it needs:
  - **step**: two levels joined by a wall → lines at the wall's top and bottom;
  - **ridge**: a peak with a steep face on one side → lines at the peak and at the foot of the steep face;
  - **soft blend**: no crease; one line where the blend starts is enough;
  - **lip** around an opening: one ring of quads between the lip-top line and the real edge.
- Note where each feature **starts and ends**, so you can put a cross line there.

## 2. Lines, not faces
Every cage edge loop should be a line that runs boundary to boundary (or closes on itself). Draw two families:
- **long lines** (front to back on a hood): centre, lines between features, both lines of each step or ridge, lines through openings,
  the soft edge-roll line, the outline;
- **cross lines** (side to side): outline, a few blended lines, the feature-end lines, the edges of openings, the outline.

Build each line as a polyline in the projection: follow the feature curve where it exists, and extend it smoothly beyond. The grid
vertices are the crossings, computed per pair of lines, so every vertex lies exactly on its two lines. Check that each pair crosses exactly once.

Spacing: wide apart on gentle curvature (our hood: 100–250 mm), close where the shape turns tightly (edge roll: 20–70 mm). Two lines of a
step or ridge are only 3–8 mm apart, and that thin strip runs the full length. That's expected: it is the "double line" a
designer draws.

## 3. Holes
- Choose grid lines on the opening's edges (just **outside** it), so the opening is a block of whole cells. Remove those cells.
- Close the hole with **one ring of quads**. The outer loop is the hole's grid outline, put on the lip-top curve. The inner loop is the real
  edge, matched in the same order around the hole. The ring corners become valence-5 poles. That's fine (they are where the
  corners round anyway).
- Don't lift points that sit over the opening by ray casting: there is nothing below them. Snap them to the lip curve instead.

## 4. Corners and awkward spots
- A real outline corner: pin it in the fit (vertex crease + a position term), or the fit slides it along the outline.
- When two lines would meet the outline at almost the same point (an opening near a corner), bend one of them away beyond the
  feature, so no cell degenerates.
- A crease that ends mid-surface (a fading rib) should end on a cross line.

## 5. Things that did NOT work
- **Collapsing whole quad strips of the recovered (untessellated) game topology:** stalls with poles everywhere.
- **Adding loops wherever the error is largest:** more quads, small gain. Fix the line placement instead.
- **Moving the vertices of a dense cage to hug the mesh:** ripples and folds.

## 6. Symmetry
Lay out the left half, mirror the columns, put the centre column exactly on the plane, and keep a mirror map (`mir`). Symmetrise after every fit round.
