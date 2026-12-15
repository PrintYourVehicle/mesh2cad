# Designing a low-count SubD cage on a part's design lines

Worked example: a GT3 hood (1.4 × 1.45 m, two vents, a rib that turns into a scoop wall, a scoop in front of each vent). The result is
**164 quads, 0 poles**, with deviation median 0.10 mm and p99 0.81 mm. Its 3 mm CAD solid has no self-intersections. The scripts
are in the mesh2cad repo, experiment 05 (`scripts/layout/build_cage.py`). Experiment 04 is the cautionary version: 126 quads, but 8 poles
on creases, a pinched vent corner, and two crease targets on the wrong edges.

## 1. Read the part, with sections
- Plot the mesh in a projection where it is close to a height field (for a hood, roof or door skin: the top or side view). Draw the
  feature curves and boundary loops on top.
- **Cut sections across every feature, at several places along it**, before deciding anything. Feature extraction gives you pieces;
  sections tell you what they are:
  - **step**: two levels joined by a wall → one line at the wall's top and one at its bottom;
  - **ridge**: a peak with a steep face → one line at the peak and one at the foot;
  - **soft blend**: no crease; one line where the blend starts;
  - **flange / lip** at an opening: one line at the lip's crease and one at the real edge.
- **Find out which extracted curve is the top and which is the bottom by comparing their heights.** An edge detector often finds two
  curves 2 mm apart at the *bottom* of a wall (the wall and its fillet) and calls one of them the top. In experiment 04, two wall creases
  were pulled to the wrong edge.
- **Check whether a feature changes along its length** (see section 5).

## 2. Lines, not faces
Every cage edge loop is a line that runs boundary to boundary, or closes on itself. Each line should be one of the part's own
design lines, continued smoothly where the feature stops. On the hood, the fender crown line continues as the outer wall's top, and the
rib continues as the scoop's inner wall.
- Grid vertices are the crossings of two lines. Compute each crossing on the actual curves, so every vertex lies on both of its lines.
- **Don't squeeze lines.** If a line is only needed near one feature, it should not run the full length and get bunched against the others.
  Make it one of the existing design lines, or end it properly (see section 6).
- Spacing: wide on gentle curvature (100–250 mm on the hood), close where the shape turns tightly.
- A step or ridge is two lines, 3–8 mm apart, both creased. **Where the step has no height, let the two lines spread to a normal
  cell width.** A narrow strip in a smooth area makes a false ridge, even within 1 mm of the mesh.

## 3. Openings: cut them out of the grid
- Choose grid lines along the opening's edges and remove the cells between them. The opening's corners become ordinary points on its edge
  (3 faces each). **Don't close the opening with an inset ring**: an inset puts a pole at every corner of the ring, and if that ring is a
  crease (a lip), every pole sits on the crease. That's the pinched corner a reviewer flagged in experiment 04.
- A lip or flange around the opening is a doubled line: the lip's crease and the real edge. It turns each corner at an ordinary 4-edge
  point. **Let the row and the column through each corner of the opening run straight on past it**, so the four lines around the corner cross as a
  "#" instead of a skewed diamond.
- **Space the edge points of a rounded opening by the corner radius.** A subdivision boundary rounds a polygon corner by about
  0.24 × the distance to the neighbouring point. To follow a round of radius r, put the next edge points about 1.7 × r from the corner. With even
  spacing, the fitter pushes the corner point outward (10–17 mm on the hood), into the lip.
- Don't lift points over the opening by ray casting, because there is nothing below them. Take them from the edge curve.

## 4. Corners and awkward spots
- A real outline corner: pin it in the fit (vertex crease plus a position term), or the fit slides it along the outline (we saw 50 mm).
- An outline corner with an acute angle gives a thin corner cell. That's inherent and fine.
- Concave corners of openings, and the ends of crease lines, should be held still while fitting (section 7).

## 5. Features that change along their length (the "flip-flop")
Modern supercar panels are full of these. A step can be higher on one side at the rear, vanish in the middle, and be higher on the other side at
the front. A wall can grow out of a flat surface. A rib can run out.
- Model it as **one continuous pair of lines from edge to edge.** Which line is higher swaps along the way, and the cage doesn't need to know that.
- **Crease it only where the step exists.** Where the step dies, give the last crease segment a **semi-sharp crease** (sharpness 2:
  sharp for 2 subdivision levels, then smooth), so the crease fades instead of stopping dead. Blender and SolidCraft read
  `crease_edge` as value² × 10, so sharpness 2 is a value of √0.2 ≈ 0.447.
- In the flat zone, spread the pair (section 2). One support row across the zone gives you the place to do it.
- Check the zone with reflection lines (zebra) and a curvature map. Distances alone won't show a false ridge.

## 6. Ending lines (not done yet, but the next step)
A pure grid has no poles, but every doubled line continues across the whole part, even where nothing needs it. On the hood that's
164 quads instead of about 130, and it leaves a busy "#" at the vent corners. The fix is to end a pair of lines with two poles in a **flat,
uncreased** area, away from every crease. Never put a pole on a crease.

## 7. Fitting rules
- Pull each crease line to its own curve (by tag), never to "the nearest sharp line".
- **Hold the layout:** a point on a crease or boundary line may move toward the surface, but must not slide along its line. Hold crease ends and
  the concave corners of openings in both directions along the surface. Without this, cells squeezed to 5°, and when thickening, the inner skin folded.
- Mirror the half every round, keeping a mirror map (`mir`). Put the centre column exactly on the mirror plane.

## 8. Things that did NOT work
- **Collapsing whole quad strips of the recovered game topology:** it stalls, with poles everywhere.
- **Adding loops wherever the error is largest:** more quads, small gain. Fix the line placement instead.
- **Moving the vertices of a dense cage to hug the mesh:** ripples and folds.
- **More fairness to cure a wiggle:** it softened the real features before the wiggle went. The wiggle was a layout problem (section 2).
