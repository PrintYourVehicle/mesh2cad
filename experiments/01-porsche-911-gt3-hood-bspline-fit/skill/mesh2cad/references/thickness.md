# Thickness: a closed, printable solid from the outer skin

## Why not `surface.thicken`
Car panels have creases with radii of 0.5–2 mm (vent lips, character lines). An inward offset larger than the smallest concave radius
folds over itself, and SolidCraft correctly refuses: "the wall is thicker than the face curves at …; the wall must be thinner than 1.61 mm".
For a 3–4 mm printable wall you have to build the inner side yourself.

## Recipe (keeps the outer skin exact)
1. **Sample the outer skin** densely (≤ 0.5 mm apart) from your own tessellation of the trimmed faces. For a mirrored half, add mirrored
   samples within T + 1 mm of the plane.
2. **Inner envelope**: `X, Y, g = shell_envelope.inner_envelope(samples_in_local_frame, T, h=0.5)`. This is the lower envelope of balls of
   radius T, which is exactly the inner boundary of a T-thick shell, folds resolved. Masks: inside the part outline, outside its openings.
3. **Fit** a height field `G` to `g` with the same knots as the skin (`sym=True` for a half). Then apply a **one-sided correction**: wherever
   `G > g` (too thin), multiply the weight by 4 and lower the target, then refit. 3–5 iterations reach ≤ 0.01 mm too thin.
   The first fit is up to 7 mm too thin at sharp creases, so **always** do this step.
4. **Walls**: for every open boundary of the outer skin (outline, openings), build a vertical ruled strip from the boundary curve down to its
   projection on `G`. Build both rows with the same parameters, so each wall is exact. Trim `G` with those projected curves; they are exact
   pcurves because `G` is a height field. Split the walls where the outline has a corner.
5. **Write a closed shell**: `stepio.W.write(..., solid=True)` gives `CLOSED_SHELL` → `MANIFOLD_SOLID_BREP`. Chain each new loop by
   matching end points, using each shared edge opposite to its neighbour face, and assert that every edge is used once each way.
6. **Check**: SolidCraft `file.insert_step` should report `closed: true` with a volume. Map the wall thickness (distance from points on
   `G` to the outer samples). Export STL (`file.export_stl`, chord 0.02) and check that it is watertight, one body, with the expected genus
   (number of openings).

## Results on the hood (T = 3 mm)
Closed solid, 26 faces; wall min 2.99 / median 3.03 mm (thicker only at sharp creases and rims); volume 4.19 L; STL watertight, one body,
genus 2; IGES round trip also closed. The envelope on 2.5M samples took about 50 s; the fit about 90 s.

## Printing notes
- 1:1 car panels are far bigger than printer beds. Cut them into tiles with keys or dowels, sized to the build volume; cut along flat regions,
  away from creases.
- 3 mm is a solid choice for PLA/PETG body panels. Thinner walls warp; thicker ones waste material. Add ribs instead of thickness.
- Mass estimate: volume × density (PLA 1.24 g/cm³ → the hood is about 5.2 kg).
