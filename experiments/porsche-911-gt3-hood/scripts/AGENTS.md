# AGENTS.md: notes for an AI agent repeating or extending this work

This was done by Claude Code driving the SolidCraft MCP (v0.60.1) plus local Python. Read `README.md` for the pipeline. These are the
learnings that are **not** obvious from the code.

## Strategy that worked
1. **Analyse first.** Topology, boundary loops, symmetry and edge length. This mesh: 3,200 triangles, 39 mm median edge,
   symmetric to 0.4 mm. Coarse means "a fair surface through the vertices", not "a surface hugging the facets".
2. **Build half, mirror.** Tie control rows 0 and 1 of the height field (∂f/∂X = 0 at X = 0) so the mirrored skin is C2 across the centre line.
3. **Height fields where possible.** Make the surface parameters u = X and v = Z exactly (control points at the Greville abscissae). Then
   trim curves drawn in XZ are exact parameter-space curves (pcurves), and SolidCraft's importer accepts the trimming.
4. **Strips for the small features.** Use ruled or 3-row B-spline strips between feature curves (crease chains from the mesh) for walls, lips and the edge roll.
5. **Do the fitting in Python and import STEP into SolidCraft.** SolidCraft has no surface-fit-to-cloud command. The native
   "fit sections + loft" route tested 10–20× worse.
6. **Validate twice.** Python ray casting against your own tessellation (fast, dense), plus native
   `pointcloud.deviation` on the mesh vertices (small cloud). They agreed to 0.001 mm.

## Fairness lessons (important for "looks like a real car")
* A low smoothing λ copies the facets into the surface as a ~40 mm ripple lattice. Check this with a **curvature map**, not only the deviation.
* Weight the true vertices about 30× over interpolated facet samples.
* Character line: relax the penalty only **across** the line (∂²/∂X²) and **raise** it along the line (∂²/∂Z², 10×), inside a
  Gaussian band (28 mm) around the detected crease. Relaxing all directions makes the crease follow the mesh's zig-zag, which renders as blotches.
* Relax smoothing near the outline (λ × 0.5 within 40 mm) so the edge roll keeps its accuracy.

## SolidCraft / MCP traps
* The MCP only reads and writes files inside `%TEMP%\solidcraft-mcp-<pid>-…\`. Copy files in and out.
* **`pointcloud.deviation` on 110k points froze the app for over an hour** and it could not be cancelled. The SolidCraft window process
  had to be killed and relaunched (`solidcraft.exe --control 27878 <file.sc>`). Use ≤ 5k points.
* The STEP import checks are strict, and their messages are useful:
  * "pcurves failed: edge lies X mm off the face" → the edge and the face disagree. Use piecewise C0 curves (repeated knots at corners) and
    include the original vertices in the interpolation parameters.
  * "Control Net doubles back on itself" → a strip's control rows reverse direction. Clamp or redo the knee points, end lips just before
    corners, and split strips at sharp corners.
  * Loop winding: hole loops must run opposite to the outer loop. same_sense follows the surface normal (Newell normal for height
    fields, a local left-of-edge test for strips).
* `surface.stitch` refused the mirrored halves (gaps ≤ 0.05 mm against a tolerance of about 0.001 mm). Writing the full shell with shared centre-line
  edges from Python avoids stitching altogether.
* `surface.thicken` refuses any wall thicker than the smallest concave radius (vent lip about 0.57 mm, crease about 1.6 mm). Don't fight it:
  build the inner face yourself (see "Printable solid" below).
* SolidCraft has no IGES export. `igesio.py` writes IGES 5.3. Its importer rejected B-spline surfaces with more than about 4,000 control points per direction
  ("bad B-spline surface size"). Keep the strip density at about 1 point per 1.2 mm.
* A crash leaves a "Recover unsaved design?" dialog. Tell the user to Discard it if the design has been saved since.

## Printable solid (3 mm, inward)
* Inner face = B-spline height field fitted to the **lower envelope of balls** of radius T on dense samples of the outer skin, computed on a
  0.5 mm grid with `np.minimum.at` (about 50 s for 2.5M samples). This is the exact inner boundary of the T-shell, with no folds.
* A plain least-squares fit overshoots at the creases (up to 7.5 mm too thin). Do a one-sided correction (4× the weight and a lower target
  wherever the fit is above the envelope). It converges in about 4 iterations to ≤ 0.01 mm too thin.
* Close the solid with vertical ruled walls (outline → `G`, vent opening → `G`). Build both rows with the same parameters so each wall is exact
  and vertical. The trim curves on `G` are exact because `G` is a height field.
* Each new edge must be used once in each direction: chain the loops by matching end points, then compute same_sense locally. With that,
  SolidCraft imported it as `closed: true` with no repair needed, at the first attempt.
* Watch for overhangs: points of the outer skin that project inside the vent opening (here 1.6 mm at one corner). They're harmless if they sit
  above the rim wall, but check them.

## Final numbers (to beat)
Mesh vertices: RMS 0.191 mm, max 1.10 mm, 95.9% < 0.5 mm. Dense mesh samples: RMS 0.073 mm. Area −0.04% vs the mesh.
Solid: closed, 26 faces, wall min 2.99 / median 3.03 mm, volume 4,191,782 mm³, STL watertight.
The largest errors are on the 1–2-triangle vent and badge strips, where the mesh carries almost no shape information.

## Ideas not done
* Cut the 1.41 × 1.45 m solid into printable tiles with dowel/key joints sized to the printer.
* Add inner ribs or a frame like the real hood's, instead of a constant 3 mm shell.
* G1-blend the vent walls into the skin (`surface.blend`) instead of using sharp G0 creases, if the real part is rounded there.
* Use reference photos or scan data to pin down the lip radii, which the coarse mesh cannot resolve.
