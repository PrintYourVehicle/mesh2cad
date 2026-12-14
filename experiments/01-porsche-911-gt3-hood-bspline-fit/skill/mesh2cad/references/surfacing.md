# Surfacing: fitting the surfaces and building a clean B-rep

## Why fit in Python
SolidCraft has sections, curve fits, lofts, boundary surfaces and patches, but **no least-squares fit of a surface to a point cloud**. On the hood's
trial region a native "20 fitted sections → loft" was 10–20× worse than a direct fit (vertex RMS 0.37 vs 0.20 mm, dense max 38 vs 2 mm).
So: fit in Python, write STEP, and let SolidCraft import, check and export.

## Height-field P-spline (`scripts/bsfit.py`)
- `HF(tx, tz)` is a cubic tensor B-spline `Y = f(X, Z)`. With control points at the Greville abscissae, **u = X and v = Z exactly**, so any trim
  curve you draw in the XZ plane is an exact pcurve. This is why the importer accepts the trims.
- `fit(x, z, y, w, lam, sym, pen_scale)` minimises Σ w·r² + λ·(second differences in x and z + the mixed term).
  `pen_scale` scales the penalty per control point: one array, or a tuple `(px, pz, pxz)` for **directional** penalties.
- `sym=True` ties control rows 0 and 1, so f_x(0, z) = 0, which gives a C2 join to the mirrored half.
- Other directions: rotate the samples into `(e1, e2, up)` (`shell_envelope.frame`), fit, and rotate the control net back.

## Settings that worked (hood: 39 mm median triangles)
| Setting | Value | Why |
|---|---|---|
| knots | ~15 mm spacing, plus a 3 mm band over the character line | the panel is smooth, and the crease needs local freedom |
| data | the mesh vertices **and** ~200k samples on the facets | samples fill the gaps between vertices |
| vertex weight `vw` | 30 | vertices are true data; facet samples carry the chord error |
| λ (global) | 2 | lower values copy the facets as a ~40 mm ripple lattice; higher values lose the edges |
| λ near the outline | ×0.5 within 40 mm | keeps the edge roll accurate |
| character-line band | Gaussian, 28 mm wide, around the detected crease; ∂²/∂x² ×0.002, ∂²/∂z² ×10 | crisp across, straight along (otherwise it follows the mesh's zig-zag and renders blotchy) |
| exclude from the skin fit | recess/vent/badge regions and a 3 mm band at the outline | they are other patches |

Detect a character line from crease edges (dihedral above 6–15°) in a window, then fit a low-order curve `c(z)` through them to place the band.

## Strips and feature curves
- Feature curves come from crease edges (above 15°) chained with shortest paths on the crease graph, restricted to one component.
- **Outline**: interpolate **through the mesh boundary vertices** (C0 at real corners). Smoothing the outline moved it by up to 7 mm.
- **Edge roll / lip crease**: slice the mesh perpendicular to the boundary at each station and take the "knee" (the point farthest from the chord).
- **Knee rows** for walls: slice with a plane spanned by the wall chord and the local normal. Reject outliers (more than 0.5 × the chord
  length away from it, or outside 15–85 % along the chord), reset rejected stations to the chord midpoint, then smooth.
- Curves with corners: piecewise cubic, **C0 at the corners** (`build_helpers.piecewise_curve`), and include the original vertices in the
  interpolation parameters. Otherwise the pcurves fail ("edge lies 1.4 mm off the face").

## B-rep rules (STEP via `scripts/stepio.py`)
1. Write each shared edge **once**, as an `EDGE_CURVE`. The two faces use it in opposite directions.
2. Orientation: flip all loops globally so the main skin's outer loop runs CCW seen from outside. Hole loops run opposite to the outer loop.
3. same_sense: for a height field, compare the loop's Newell normal with the natural normal (−up for this layout). For a ruled strip,
   compare locally: is the strip's interior to the left of the traversed edge relative to the natural normal?
4. Mirrored copy: multiply control points by M = diag(−1, 1, 1), reverse every loop, and XOR same_sense with "mirrored".
   Centre-line edges are shared, not duplicated.
5. Check that every edge is used exactly once in each direction (closed solid), or once for open boundaries. `export_solid.py` in the example does this.
6. Control nets must not double back. SMLib rejects that ("Control Net doubles back on itself"). Typical causes: knee points beyond the
   chord, a lip ending exactly in a corner, or a strip going round a sharp corner. Split the strip at the corner.
7. Keep surfaces below ~4,000 control points per direction (IGES import limit seen in SolidCraft); ~1 point per 1.2 mm is plenty for strips.

## Continuity
Inside each face: C2. Across the mirror plane: C2 (from the `sym` tie). Patches meeting at real creases: G0 on purpose. Where patches
must be smooth (a split bumper face, for example), share the boundary data and then `surface.match` (G1/G2) or fit them together.
