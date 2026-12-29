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
2. **Final cage: design it** on the part's lines ([references/cage-design.md](references/cage-design.md)). A whole hood with two vents, a
   rib that turns into a scoop wall, and two scoops needed **164 quads, with no poles**, to reach a p99 deviation of 0.81 mm. The
   untessellated cage needed 1,217.
3. **Feature curves** come first, because the cage lines and the crease targets come from them:
   `scripts/feature_curves.py skin.obj name [mirror_x]`. On coarse meshes, set `SKIP_SOFT=1`, because soft lines there are facet noise.

4. **Several panels that share a surface (a whole car body)? Surface the skin once and cut the panels out of it.** Fitting panels one by one makes body lines and highlights
   break at every gap. See [references/one-skin.md](references/one-skin.md), and the [`full-car-rebuild`](../full-car-rebuild/SKILL.md) skill for the whole job.
5. **Creases or no creases?** `fit_subd_cage.py` keeps crisp steps and stays closest to the mesh: right for a hood with scoops and ribs. `fair_fit.py` gives calmer highlights and rounds folds a
   little: right for a painted skin that is judged by its reflections. On the GT3 hood, which is full of steps, the smooth fit is clearly worse (p99 2.2 against 0.81 mm).

## Workflow

1. **Clean the mesh into a single visible skin.** Remove fake edge thickness (turned-down strips), inner sheets and badges/emblems
   (undercut pockets fold any surface built through them; fill them). Keep units in **mm** at real scale.
   - **Peel rolled edges** with `scripts/peel_edges.py in.obj out.obj 6`. Game meshes roll every panel edge down by 2–6 mm to fake
     thickness. Left in, a roll is spread over a whole cage strip (2–3 mm errors) and breaks the 3 mm solid. On narrow or coarse
     panels, peel only where a roll exists (check the removed faces' angle to their neighbours).
   - **Make the target symmetric** if the panel is: compare it with its mirror. A peel can eat one side differently; then
     rebuild the target from the good half.
   - **Check the topology** (`m.euler_number`, boundary loops). A closed tube inside a panel (a door's window bar) makes it genus 1:
     no pole-free grid exists, and the 3 mm solid will collide with itself there.
2. **Extract feature curves** (step 3 above) and the **boundary loops** (outline, holes).
3. **Lay the cage** in a 2D projection where the part is close to a height field (a hood: top view). For panels that wrap round
   (clams, cabins, doors), use `scripts/layout.py`: it flattens the panel half with LSCM, and you place named nodes snapped to
   the outline or to feature chains, edges along them, and four-node patches filled by a Coons grid. It then mirrors, welds and writes the
   cage and the crease-target lines. Whatever the projection:
   - a plain grid of long lines and cross lines that follow the design lines; doubled lines on every step, wall and lip;
   - openings are cells removed from the grid (**no inset ring**: an inset puts a pole on the lip crease at every corner). Where
     an opening is round or sits in curved surface (headlight pods), a ring is acceptable if its corner poles stay off creases;
   - mirror it about the centre plane;
   - lift it onto the mesh.
   Details and pitfalls: [references/cage-design.md](references/cage-design.md).
4. **Creases.** Crease the real character lines only. Each step or ridge needs **two** lines (top and bottom, or peak and foot), and each creased
   line is **tagged** with the feature curve it must sit on (`crease_tag` + a `lines.json` mapping each tag to its polylines). **Check by height
   which curve is the top and which the bottom.** Where a feature runs out, make its last segment semi-sharp (`crease_s`: 2). Pin real outline corners.
   Then run `scripts/cage_quality.py cage.json`: you want 0 poles on creases and no sliver quads.
5. **Fit** with `scripts/fit_subd_cage.py cage.json target.obj fitted.json --lines lines.json --mirror-x C`. This runs closest-point
   least squares, point-to-plane in both directions, with boundary, tagged-line, pin, fairness, symmetry and **layout-hold** terms
   (`--hold 3`: points move toward the surface but don't slide along their lines; `--hold 2` on big panels with creased folds).
   With `--mirror-x`, no point may cross the mirror plane.
6. **Check** with `scripts/deviation.py fitted_limit.npz target.obj --png map.png`, sections with `scripts/secs.py`, and
   **self-intersections of the surface** with `scripts/selfx_surf.py fitted_limit.npz` (needs `bpy`; must be 0). Also look at sections across every feature, and at zebra or close-up
   renders; numbers alone have fooled us. Full checklist: [references/verification.md](references/verification.md).
7. **Export:**
   - `scripts/cage_to_nurbs_step.py fitted.json out.step` writes a sewn B-spline sheet, one face per quad, with uniform parameters, so
     neighbours share their edges exactly.
   - `scripts/cage_to_blend.py fitted.json out.blend` writes the SolidCraft/Blender cage. SolidCraft needs **all quads**: if the cage has
     triangles, run `scripts/walk_triangles_to_quads.py` first.
   - Then verify the `.blend` with `tools/blendcheck` (a copy of SolidCraft's own reader), and compare Blender's subdivision with ours using
     `scripts/blendcmp.py out.blend fitted_limit.npz` (`Q=6`: at Blender's default quality 3 it approximates irregular points by up to about 1 mm).

## Rules learned the hard way

- **Don't move the vertices of a dense untessellated cage to hug the mesh.** The fit rings and folds at thin features. Either use the mesh
  vertices as they are (dense cage), or fit a *coarse* designed cage (overdetermined, stable).
- **Tag the crease targets.** With "nearest sharp line" as the target, both lines of a step snap onto the same curve and the step disappears.
- **Look at the profile of every character line before placing lines.** A rib was a *ridge* with a steep face toward the centre (lines = peak +
  foot). The scoop walls were *steps* (lines = top + bottom). Placing them as two parallel offsets got it wrong.
- **End each crease at a vertex.** Put a cross line where a feature stops, and let the crease fade (semi-sharp) if the feature runs out.
- **No poles on creases.** An inset ring around an opening put a pole on the lip crease at every corner; a reviewer spotted the pinched corner
  at once. Cut openings out of a plain grid instead.
- **Read features with sections along their whole length.** The GT3 hood's rib and its scoop wall are one step that reverses direction (a
  "flip-flop"): one line pair, creased where the step exists, spread apart where it is flat.
- **Space an opening's edge points by its corner radius** (about 1.7 × r from each corner), or the fit drags the corner points into the lip.
- **Hold the layout while fitting.** Without it, points slide along their lines and cells squeeze to slivers (5°).
- **Pin corners.** Without pins, boundary terms slide corners along the outline (we saw 50 mm).
- **Adding loops where the error is largest rarely pays** once the layout follows the design. In our test, going from 126 to 304 quads only moved p99 from 1.40 to 1.27 mm.
  The remaining error sits in tight corners.
- **Use uniform parameters** for interpolated B-spline faces. With chord-length parameters, neighbouring faces don't meet (gaps up to about 0.15 mm).
- **Never hold "every boundary vertex is smooth" as a huge Python set** (it ran out of 8 GB). Use a match-all object, as the scripts do.
- A SubD surface is a *smooth* version of the mesh. Detail smaller than the mesh's triangles is gone; don't chase it.
- **Find outline corners by the outline's turning angle**, never by eye. Three corners guessed 30–70 mm off left 36–48 mm uncovered (Miura front clam).
- **A creased fold needs a support line beside it** (the doubled line). A crease with long cells on both sides bulged 6–10 mm.
- **Integer sharpness only** (2, 3, 10). A sharpness of 2.5 made Blender's surface differ from ours by 0.9 mm.
- **Square opening corners:** put the edge nodes exactly on the corners (`corner=True`) and give them short spans with a grid line nearby.
  With 150+ mm spans the surface bulged 15–17 mm into the opening. Do not also crease the diagonal from a rim corner to the edge corner, or keep a
  rim loop with 4–6 mm cells next to a narrow opening: both folded the surface over itself.
- **Game meshes are faceted.** On big panels, area deviation includes the chord sag of 100–300 mm facets (2–3 mm). Show it with a section
  before creasing a kink: most kinks are facets, not design lines.

- **A character line needs its own rows.** With one row on the line and a close one on each side it keeps its angle; without them it goes soft however well the surface fits. On the Miura the
  bonnet crease had no rows and came out at 7° where the mesh has 14°. Measure it with `line_sharpness.py`.
- **Tell the fair fit which rows carry lines** (`--keep`). Without it, the same Miura skin was refitted with p99 7.0 instead of 2.7 mm.
- **Two edges that meet must have the same shape, corner for corner.** Where one has a corner and the other runs through smoothly, sewing leaves a slit, and both CAD programs call the sheet valid.
  `open_edges.py` finds it.
- **Normals for a zebra must come from the CAD surface.** Averaged triangle normals made the same panels look several times bumpier than they are.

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
2. Cut the solid's back skin out as the fitting target: `scripts/back_skin.py solid.stl surface.stl back.obj`. It keeps everything deeper
   than 1.5 mm *except the edge walls*. Our two wrong targets first: "deeper than 1 mm" kept part of the walls and thinned the
   wall toward every opening (down to 1.6 mm). "Faces facing away" dropped the rib's step faces and left holes, which caused 12 self-intersections.
3. Run `scripts/cage_thicken.py fitted.json thick.json --back back.obj --thickness 3 [--mirror-x C]`. It copies the cage, fits the copy
   to the back skin (with the layout hold), flips it, and joins the two skins with one ring of rim quads with sharp rim edges. The result is a closed cage.
   The inner copy's edge points are pinned at the outer limit edge minus t × the limit normal (perpendicular rim walls), and its creases
   are made fully sharp. `--free-rims` and `--inner-semi-sharp` give the older behaviour.
4. Run `cage_to_nurbs_step.py thick.json solid.step --solid`. Each quad becomes one B-spline face, the faces are sewn into a closed
   shell, and the shell becomes a solid. Check it with OpenCASCADE's self-intersection check and with a Boolean (cut it in half), not only a validity flag.
5. `cage_to_blend.py thick.json` gives the closed cage for SolidCraft, which you can keep editing as a Form.

GT3 hood results (experiment 05):
- 402 faces, valid after STEP read-back, **0 self-intersecting faces**, Boolean split OK.
- Wall thickness: p1 2.42, p5 2.68, p50 2.95 mm; thinnest 1.04 mm at the rib's 7 mm step.
- Experiment 04 had 9 flagged faces. Without the layout hold on the inner copy, a 6 mm flange folded (18 flagged faces).
- For comparison: OpenCASCADE's trimmed (join) thicken crashed; a simple offset flagged 72 faces; a B-spline offset solid flagged 111.

Whole-car results (experiment 06, Miura P400): all eight CAD solids are valid and read back, but OpenCASCADE's BOP flags 9–254 faces per panel.
They sit where a feature is a few mm across (slots, tabs, bezels, a door's hollow window bar). The SDF print solids of the same panels are
watertight with 0–76 intersecting triangle pairs. For a panel that crosses x = 0, thicken the halves separately (resolution). When the cage is
mirrored, thicken one half and mirror the solid; `thicken_core.py` now keeps the input's side after fixing an inconsistent winding (before this, it
once thickened a half outward).

Where the inner skin still crosses itself, fix it in the cage (the inner copy's layout or creases), not by repairing faces afterwards.
Softening the inner copy's creases did not help on the hood: at the rib it thinned the wall to 0.2 mm.

## Scripts

| Script | Does |
|---|---|
| `untessellate.py` | triangles → original quads (matching) |
| `walk_triangles_to_quads.py` | remove leftover triangles without adding faces (symmetric) |
| `feature_curves.py` | character lines → STEP curves + JSON (raw vertex chains) |
| `cage_quality.py` | poles (and poles on creases), irregular boundary points, corner angles, worst quads |
| `fit_subd_cage.py` | fit a cage to a mesh (tags, pins, symmetry, layout hold) |
| `cage_to_nurbs_step.py` | cage → sewn NURBS sheet, or a solid with `--solid` (STEP + BREP) |
| `exact_export.py` | cage → STEP with the refined cage as the exact control net; keeps semi-sharp creases smooth (`cage_to_nurbs_step.py` turns them into kinks) |
| `large_faces.py` | cage → a few large exact B-spline faces (single patches only beside irregular points and creases). Use this for the final STEP |
| `fair_fit.py` | fit a cage for smoothness: mesh vertices only, robust weights, least change of curvature; zones, kept lines, mirror |
| `line_sharpness.py` | fold angle along character lines, game mesh against one or more surfaces; table and chart |
| `highlights.py` | bumps and variation of curvature per metre along test lines, several surfaces side by side |
| `open_edges.py` | loops of open edges and **slits** in a STEP/BREP sheet; exit code 1 if there is a slit |
| `solidcraft_check.py` | opens STEP files in SolidCraft's command-line program: faces left out, gaps, unwanted kinks |
| `step_to_mesh.py` | STEP/BREP sheet → surface STL for `thicken.py`, welded by the CAD model's shared edges; one half with `--half-x` |
| `cadio.py` | helper: read STEP/BREP/STL/OBJ/limit `.npz`, mesh with exact normals |
| `back_skin.py` | SDF solid + its design surface → the back skin only (the target for `cage_thicken.py`) |
| `cage_thicken.py` | open cage + back skin → closed cage (sharp rims) for a CAD solid |
| `cage_to_blend.py` | cage → Blender/SolidCraft Forms `.blend` (needs `bpy`); semi-sharp creases as value = √(sharpness/10) |
| `blendcmp.py` | Blender's own subdivision of a `.blend` vs our limit points (needs `bpy`) |
| `deviation.py` | two-way deviation, flipped normals, self-intersections, deviation map |
| `cc.py`, `ccpoly.py` | Catmull-Clark with creases (incl. semi-sharp, uniform rule), corners, smooth boundaries, limit positions (matches Blender to 0.07 mm) |
| `layout.py` | layout on the flat (LSCM) map of a panel half: nodes, edges along outline/feature chains, Coons-filled patches, mirror + weld, cage + lines JSON, map plots |
| `peel_edges.py` | drop the fake rolled-edge strips (all triangles within W mm of the outline) |
| `secs.py` | sections of the fitted limit surface (blue) against the mesh (grey) |
| `selfx_surf.py` | self-intersections of a fitted limit surface, clustered by place (needs `bpy`) |
| `tools/blendcheck` | SolidCraft's `.blend` reader as a standalone checker (Rust) |

Needs: Python 3.11+, `numpy scipy trimesh networkx matplotlib` (+ `libigl` and `shapely` for `layout.py`), `cadquery-ocp` (OCP; tested with 8.0.1.2) for STEP, Blender's `bpy` for `.blend`
and BVH checks, `cargo` for blendcheck.

Cage JSON format: `{"P": [[x,y,z]...], "F": [[a,b,c,d]...], "crease": [[a,b]...], "corners": [v...], "crease_tag": [...],
"crease_s": [sharpness per crease, 10 = fully sharp], "pins": [v...], "pin_xyz": [[x,y,z]...], "mir": [mirror vertex index...]}`.
