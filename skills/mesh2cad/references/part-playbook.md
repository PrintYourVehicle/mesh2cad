# Part playbook: how to treat each kind of vehicle part

Always start with `scripts/analyse_mesh.py`; this page explains how to read and act on what it reports. Coordinates: game car exports nearly
always put the car's mirror plane at X = 0 (check `mirror_plane_offset_mm`). Up is Y or Z depending on the engine.

## 1. Choose the symmetry strategy

| analyse_mesh says | Means | Do |
|---|---|---|
| `SPLIT_AND_MIRROR`, symmetry p99 below ~0.5 mm | the part crosses the centre plane and is a mirror image of itself | Build X ≥ 0 only. In the fit, tie control rows 0 and 1 (`sym=True`), so ∂f/∂X = 0 on X = 0 and the mirrored halves join smoothly (C2) with no crease. Write half + mirror as one shell, with the centre-line edges shared. |
| `BUILD_ONE_SIDE` + `--pair` matches | a left/right pair (door, fender, mirror, lamp) | Build one side completely, then mirror the *finished* body for the other side (`solid.mirror`, plane YZ, or mirror the control nets in Python). |
| `BUILD_ONE_SIDE`, pair does not match | the two sides differ (fuel door on one side only, badge, intake) | Build both sides. Reuse the shared surfaces by mirroring, then add the side-specific features. |
| `WHOLE` | crosses the plane but is not symmetric (offset exhaust, asymmetric aero, steering-side details) | Build everything. Never mirror. |

**Check the symmetry first; don't assume it.** Game meshes are often modelled symmetric and then given asymmetric details. Mirror only
when the mirror error is far below the fitting tolerance.

## 2. Choose the parametrisation
- **Height field over a plane** (best: exact pcurves, easy symmetry, easy offsets). It works when `heightfield_ok_fraction` ≥ 0.97 for the
  region. Hoods, roofs, trunk lids, doors, outer fender faces and glass are usually one height field each, sometimes with a few ruled strips.
- **Split into patches** when the surface wraps round (bumper corners, a fender lip turning under, the A-pillar wrap). Put the split
  on a real crease, or where the normal turns about 60–70° away from the patch's `up`. Give each patch its own frame. Where two patches
  meet smoothly instead of at a crease, match them later with `surface.match` / `surface.blend` (G1/G2), or fit them with shared boundary
  data.
- **Ruled or 3-row strips** for narrow, steep features: vent walls, lips, edge rolls and flanges, badge pocket walls. Build them between two
  feature curves. Add a data-driven middle ("knee") row when the strip is curved in cross-section.
- **Revolve** for anything round: wheels, tyres, discs, round lamps and gauges. Fit the profile in a radial plane, then revolve it.

## 3. Part notes

**Hood / bonnet** (done; see the experiment). Typical features: character lines (3–5 mm steps), NACA vents, a badge pocket, the edge roll at
the shut line. Mirror at X = 0.

**Roof / trunk lid / rear deck.** Like the hood. Watch for a spoiler or lip: treat it as a separate patch (or part) when it overhangs.

**Front / rear bumper.** Usually SPLIT_AND_MIRROR, but each half is several patches: front face, corner wrap, lower lip, grille openings
(holes trimmed by curves taken from the mesh boundary loops), fog-lamp pockets (like the vent recess in the hood). Expect many
boundary loops; `analyse_mesh` lists them.

**Fender / quarter panel.** BUILD_ONE_SIDE. Height field over the side plane (normal ≈ ±X) for the outer face. The wheel-arch lip turns
under, so it needs its own strip or patch. The side vent/gill is a recess like the hood vent.

**Door.** BUILD_ONE_SIDE. Outer skin: height field over the side plane. The window frame and the handle recess are separate patches; the
handle is usually its own part. Doors are a strong left/right pair, but check `--pair`.

**Mirror.** BUILD_ONE_SIDE. Small and very curved: use several patches, or a loft of fitted sections. The glass is a separate part.

**Lamps / lenses.** Usually one smooth height field per lens. For printing, think about clear material and ~2–3 mm walls.

**Wheels / tyres.** Revolve the profile. For spokes, build one spoke and pattern it circularly. The tyre tread is usually a normal map in games,
so the mesh has no tread geometry: model it only if you need it.

**Glass.** Outer skin only, as a height field. Printed at about 4–5 mm, or left as a surface.

## 4. Things that trip the strategy
- Parts exported as one mesh with several components (`components` > 1): split them per component first.
- Units: game meshes are often in metres. `analyse_mesh` guesses this; scale ×1000 **before** fitting, so the penalties and tolerances mean mm.
- Normal-map-only details (panel gaps, small grilles, tread) have no geometry, so they cannot be reverse-engineered from the mesh.
- LODs: use the highest LOD (LOD0). A densified "virtual scan" of the same mesh (for example mesh2scan) adds smoothness, not information.
