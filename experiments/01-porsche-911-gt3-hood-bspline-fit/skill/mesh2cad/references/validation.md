# Validation: what to measure, and when it's good enough

## Deviation (`scripts/deviation.py`, plus SolidCraft `pointcloud.deviation` on ≤ 5k points)
| Metric | Meaning | Hood result | Reasonable target for a coarse game mesh |
|---|---|---|---|
| vertices → CAD | the honest accuracy number | RMS 0.19, max 1.10 mm, 96 % < 0.5 mm | RMS < 0.25 mm on panels; worst on 1–2-triangle strips |
| dense samples → CAD | includes the mesh's own facet error | RMS 0.073 mm, 99.7 % < 0.5 mm | RMS < 0.1 mm |
| CAD → mesh | catches overshoot outside the mesh (compare the **outer skin** only, not a solid's inner face) | n/a | p99 < 0.5 mm |
| area vs mesh | sanity check | −0.04 % | within ±0.5 % |
| bounding box | sanity check | matches to 0.02 mm | |

Python and native numbers should agree (they did, to 0.001 mm). If they don't, a translation is missing.

## Fairness
Plot the mean and Gaussian curvature of each height field over its plane. Smooth colour fields are good. A lattice of blobs at the mesh
spacing means λ is too low, or the facets are weighted too heavily. Blotches along a character line mean directional smoothing is needed. A useful
number: the RMS of the high-pass-filtered mean curvature away from the character lines (hood: 1.13 → 0.43 1/m after tuning).
Also render the CAD in SolidCraft from a grazing angle; reflections show ripples that the numbers miss.

## B-rep
- `body_topology`: all faces spline and exact.
- No `needs_repair` defect. A surface body may be `open` by design; a solid must be `closed: true` with a volume.
- STEP text: no `TRIANGULATED`, `FACETED` or `POLY_LOOP` entities.
- Round trip: re-import your own STEP and IGES exports.

## Solid
Wall-thickness map (min ≥ T − 0.01 mm). STL watertight, consistent winding, one body, genus = number of through-openings. Volume ≈ area × T
(+ a few % at the rims).

## Be honest in the report
State what the mesh cannot tell you (anything smaller than its triangles, details that exist only in normal maps), where the largest errors are,
and what you assumed (thickness, inward direction, symmetry tolerance).
