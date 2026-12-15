---
name: mesh-to-subd-nurbs
description: Turn a triangle mesh (game/scan/STL car part) into clean CAD - a low-count SubD quad cage laid on the design lines, fitted to the mesh, exported as sewn NURBS (STEP) and as a SolidCraft/Blender Forms cage. Use for mesh-to-CAD, reverse engineering, quad topology, patch layout, SubD fitting.
---

# Mesh → SubD cage → NURBS

Route that works for vehicle panels: **quad cage → Catmull-Clark SubD → one B-spline face per quad**. It is the same route as
Fusion/Rhino "quad mesh → Form → NURBS" and SolidCraft's Surface › Forms › Import Blender Forms.

The aim is a **simple patch layout with few, big patches**, whose edges run boundary to boundary along the part's design lines.
Use high density only where the shape needs it. Lots of small patches, and patch edges that stop in the middle of a surface, are what
make thickening and later CAD work fail.

## Decide the route first

1. **Look at the mesh's triangles.** Most game meshes were modelled in quads and then triangulated: every quad shows as two triangles
   sharing a long diagonal. If so, run `scripts/untessellate.py` to get the original quads back (maximum-weight matching; much better than
   Blender's greedy Tris-to-Quads).
   - Good for: reading the designer's edge flow, finding feature lines, and a *dense* fallback cage.
   - Not good as the final cage. It carries the model's poles, diamonds and dead-end loops, and simplifying it by collapsing whole
     strips stalls (in our test it got stuck at about 500 quads, still full of poles).
2. **Final cage: design it** on the part's lines ([references/cage-design.md](references/cage-design.md)). A whole hood with two vents and two
   ribs needed only **126 quads** to reach a p99 deviation of 1.2 mm. The untessellated cage needed 1,217.
3. **Feature curves** come first, because the cage lines and the crease targets come from them:
   `scripts/feature_curves.py skin.obj name [mirror_x]`. On coarse meshes, set `SKIP_SOFT=1`, because soft lines there are facet noise.

## Workflow

1. **Clean the mesh into a single visible skin.** Remove fake edge thickness (turned-down strips), inner sheets and badges/emblems
   (undercut pockets fold any surface built through them; fill them). Keep units in **mm** at real scale.
2. **Extract feature curves** (step 3 above) and the **boundary loops** (outline, holes).
3. **Lay the cage** in a 2D projection where the part is close to a height field (a hood: top view):
   - long lines and cross lines that follow the design lines; holes are removed grid cells closed with one lip ring;
   - mirror it about the centre plane;
   - lift it onto the mesh.
   Details and pitfalls: [references/cage-design.md](references/cage-design.md).
4. **Creases.** Crease the real character lines only. Each step or ridge needs **two** lines (top and bottom, or peak and foot), and each creased
   line is **tagged** with the feature curve it must sit on (`crease_tag` + a `lines.json` mapping each tag to its polylines). Pin real outline corners.
5. **Fit** with `scripts/fit_subd_cage.py cage.json target.obj fitted.json --lines lines.json --mirror-x C`. This runs closest-point
   least squares, point-to-plane in both directions, with boundary, tagged-line, pin, fairness and symmetry terms.
6. **Check** with `scripts/deviation.py fitted_limit.npz target.obj --png map.png`. Also look at sections across every feature, and at zebra or close-up
   renders; numbers alone have fooled us. Full checklist: [references/verification.md](references/verification.md).
7. **Export:**
   - `scripts/cage_to_nurbs_step.py fitted.json out.step` writes a sewn B-spline sheet, one face per quad, with uniform parameters, so
     neighbours share their edges exactly.
   - `scripts/cage_to_blend.py fitted.json out.blend` writes the SolidCraft/Blender cage. SolidCraft needs **all quads**: if the cage has
     triangles, run `scripts/walk_triangles_to_quads.py` first.
   - Then verify the `.blend` with `tools/blendcheck` (a copy of SolidCraft's own reader).

## Rules learned the hard way

- **Don't move the vertices of a dense untessellated cage to hug the mesh.** The fit rings and folds at thin features. Either use the mesh
  vertices as they are (dense cage), or fit a *coarse* designed cage (overdetermined, stable).
- **Tag the crease targets.** With "nearest sharp line" as the target, both lines of a step snap onto the same curve and the step disappears.
- **Look at the profile of every character line before placing lines.** A rib was a *ridge* with a steep face toward the centre (lines = peak +
  foot). The scoop walls were *steps* (lines = top + bottom). Placing them as two parallel offsets got it wrong.
- **End each crease at a vertex.** Put a cross line where a feature stops.
- **Pin corners.** Without pins, boundary terms slide corners along the outline (we saw 50 mm).
- **Adding loops where the error is largest rarely pays** once the layout follows the design. In our test, going from 126 to 304 quads only moved p99 from 1.40 to 1.27 mm.
  The remaining error sits in tight corners.
- **Use uniform parameters** for interpolated B-spline faces. With chord-length parameters, neighbouring faces don't meet (gaps up to about 0.15 mm).
- **Never hold "every boundary vertex is smooth" as a huge Python set** (it ran out of 8 GB). Use a match-all object, as the scripts do.
- A SubD surface is a *smooth* version of the mesh. Detail smaller than the mesh's triangles is gone; don't chase it.

## SolidCraft specifics

See [references/solidcraft.md](references/solidcraft.md). In short:
- **STEP import** reads solids and surface (sheet) bodies, but not loose curves: a curves-only file shows "no solid". Wrap curves as thin tubes if they must show.
- **Blender Forms import:**
  - only Mirror (before Subdivision) and Subdivision modifiers are allowed;
  - the Subdivision must be Catmull-Clark, with boundary smooth = **All**, creases on, and level ≤ 4;
  - the cage must be **all quads**;
  - edge creases come from `crease_edge`, vertex creases from `crease_vert`;
  - mm comes from the scene's unit scale (set `scale_length = 0.001`).

## Thickening

**Thicken the cage, not the surface.** This is the same idea as SolidCraft's Form › Thicken with Sharp rims:
1. Make a print solid first with the `print-ready-thickening` skill (SDF). It gives the true back side at the wall thickness.
2. Run `scripts/cage_thicken.py fitted.json thick.json --back solid.stl --thickness 3 [--mirror-x C]`. It copies the cage, fits the copy
   to the back side of the solid, flips it, and joins the two skins with one ring of rim quads with sharp rim edges.
   The result is a closed cage.
3. Run `cage_to_nurbs_step.py thick.json solid.step --solid`. Each quad becomes one B-spline face, the faces are sewn into a closed
   shell, and the shell becomes a solid. Check it with a Boolean (cut it in half), not only a validity flag.
4. `cage_to_blend.py thick.json` gives the closed cage for SolidCraft, which you can keep editing as a Form.

GT3 hood results:
- 322 faces, valid, 3860.7 cm³, Boolean split OK.
- Wall thickness: p5 2.6, p50 2.9, p95 3.4 mm.
- BOP check flags 9 faces, where the rib crease meets the rear edge.
- For comparison: OpenCASCADE's trimmed (join) thicken crashed; a simple offset flagged 72 faces; a B-spline offset solid flagged 111.

Where the inner skin crosses itself (tight concave creases), the fix is in the cage: soften that crease on the inner copy
(`--no-inner-creases`) or move the crease's end. Don't try to repair the faces afterwards.

## Scripts

| Script | Does |
|---|---|
| `untessellate.py` | triangles → original quads (matching) |
| `walk_triangles_to_quads.py` | remove leftover triangles without adding faces (symmetric) |
| `feature_curves.py` | character lines → STEP curves + JSON (raw vertex chains) |
| `fit_subd_cage.py` | fit a cage to a mesh (tags, pins, symmetry) |
| `cage_to_nurbs_step.py` | cage → sewn NURBS sheet, or a solid with `--solid` (STEP + BREP) |
| `cage_thicken.py` | open cage + SDF back side → closed cage (sharp rims) for a CAD solid |
| `cage_to_blend.py` | cage → Blender/SolidCraft Forms `.blend` (needs `bpy`) |
| `deviation.py` | two-way deviation, flipped normals, self-intersections, deviation map |
| `cc.py`, `ccpoly.py` | Catmull-Clark with creases, corners, smooth boundaries, limit positions (matches Blender/OpenSubdiv to about 0.04 mm) |
| `tools/blendcheck` | SolidCraft's `.blend` reader as a standalone checker (Rust) |

Needs: Python 3.11+, `numpy scipy trimesh networkx matplotlib`, `cadquery-ocp` (OCP) for STEP, Blender's `bpy` for `.blend`
and BVH checks, `cargo` for blendcheck.

Cage JSON format: `{"P": [[x,y,z]...], "F": [[a,b,c,d]...], "crease": [[a,b]...], "corners": [v...], "crease_tag": [...],
"pins": [v...], "pin_xyz": [[x,y,z]...], "mir": [mirror vertex index...]}`.
