---
name: print-ready-thickening
description: Make 3D-printable solids from open surfaces (car body panels, hoods, game-mesh skins) - SDF thickening that keeps the outer surface exact, hidden-layer cleanup, splitting big panels into print sections, and verification. Use for "add 3 mm thickness", shell to solid, watertight STL, print prep.
---

# Print-ready thickening

Turn an **open design surface** (one visible skin, normals pointing out of the part) into a **closed solid of constant wall
thickness**, ready for a slicer. If you also need a CAD solid (STEP), see "CAD solids" below.

## Why not just offset the surface
Offsetting every vertex inward along its normal (or "Solidify" in Blender) fails on car panels:
- it folds where the surface curls tighter than the wall (vent lips, rolled edges);
- it overlaps at concave creases (the foot of a step, the inside of a ridge);
- its inner skin pokes through nearby surfaces (return flanges, double layers);
- it leaves walls thinner than intended at thin fins.

Our relaxed inward offset still had thin spots and poke-through on 8 Miura panels.

## The method that works: SDF thickening (`scripts/thicken.py`)
`thicken_core.py`, a reference implementation shared by a community member:
- the design surface is used **as-is**, and every input vertex is in the output;
- the back side is a marching-cubes surface of a signed distance field, clipped at the wall thickness;
- material is only where the closest point of the design surface is an *interior* point, on its back side. So edge walls come out
  perpendicular to the surface, and anything that would poke through another part of the surface is trimmed automatically (it thins locally);
- the back side can be decimated (`--decimate 0.9`), which cuts triangles about 10× and changes nothing else.

```
thicken.py panel.stl panel_3mm.stl --thickness 3 --voxel-budget 35e6
verify_solid.py panel_3mm.stl panel.stl
```

## Workflow
1. **One visible skin per part.** Keep only what you can see from outside. Use **outward** normals, **mm**, and the real scale.
2. **Remove hidden layers and folded-back flanges** with `scripts/remove_hidden_layers.py in.stl out.stl [--mirror-x C]`. A thin flange that
   folds back under the skin, or a hidden duplicate layer, would otherwise be thickened through the outside. **Look at what it removed**
   (a top view of removed faces, plus sections). In our test it once removed a visible roof strip before the rule was fixed.
   Don't run it on thin double-sided fins that are real parts (a door's window frame): there it removes pieces in patches. Keep the original for those.
3. **Split big panels** into print sections *before* thickening, with `scripts/split_surface.py`. The flat cuts become glue faces, and the
   voxel size stays small. The voxel size grows with the part's area: a 1.8 m front clam at a 25e6 budget had 1.2 mm voxels, while four sections at 35e6 had 0.57–0.61 mm.
   A bed-sized section is needed anyway.
4. **Thicken one part per process,** in sequence. Memory is about 4.3 GB at a 35e6 budget, and several parts in one process have run out of 8 GB.
   For a mirror-symmetric part split at x = 0, thicken one half and mirror the
   solid (x → −x, reverse the faces): it is exact and halves the time. **Check which side the material went to** (a few points of the solid
   against the surface normal). If the input's winding is inconsistent, `thicken_core.py` makes it consistent and then keeps the side the
   input's normals vote for. Before this fix, one half of the Miura front clam was thickened outward, and nothing else flagged it.
5. **Verify** with `verify_solid.py`: closed, consistent winding, **100 % of design vertices unchanged**, back depth (median about t, max a bit over t at
   corners), and self-intersecting triangle pairs. Then look at sections, outer surface against solid.
6. **Name what is left.** A few intersecting triangle pairs at fins thinner than the wall are normal. Report where they are. Slicers usually merge them.

## What makes the result clean
- **Meshing a STEP/BREP sheet:** weld the triangles by the CAD model's shared edges, not by distance, and collapse the tiny edges left over. Welding by distance (0.01–0.1 mm)
  folded slivers over. Tool: `mesh-to-subd-nurbs/scripts/step_to_mesh.py panel.step panel.stl`.
- **A solid that comes out open, or with walls many times too deep, points to a fault in the design surface:** a sheet that folds over itself, or a slit narrower than the wall. One Miura half had
  both and came out with walls up to 62 mm deep. Find slits with `mesh-to-subd-nurbs/scripts/open_edges.py` and folds with `selfx_surf.py` there; changing the voxel size does not help.
- **A clean, smooth design surface.** A 126-patch SubD surface laid on the design lines gave 8 intersecting triangle pairs; a dense
  surface built on the game mesh's own topology gave 694. Thicken the cleaned surface, not the raw game mesh.
- Voxel size about thickness/5 or finer. The tool warns when it has to coarsen.
- Pinholes or slots in the skin turn into walls. Fill small holes first, unless they're real openings.

## CAD solids (STEP)
- **Thicken the cage, not the surface.** For a SubD/NURBS part, copy its quad cage, fit the copy to the SDF solid's back side, flip it, and
  join the two skins with one ring of rim quads with sharp rims. The result is a closed SubD solid → NURBS faces → a valid solid that survives
  Booleans. This is the same idea as SolidCraft's Form › Thicken with Sharp rims.
  Tools: `mesh-to-subd-nurbs/scripts/cage_thicken.py` and `cage_to_nurbs_step.py --solid`.
- OpenCASCADE's trimmed thicken (`MakeThickSolidByJoin`) crashed on every hood sheet we tried. Its simple offset makes offset surfaces that
  fail validity after STEP read-back, and it self-intersects at concave creases.
- Always check a CAD solid with a Boolean (for example, cut it in half), not just a validity flag.

## Printing notes
- Choose the wall for the process and the size: 3 mm worked as a default for large FDM body panels. For small-scale or resin prints, scale
  the wall to the print, don't keep 3 mm.
- Use flat split faces for glue joints. Alignment keys (pins or dovetails) on split faces are still open; add them in CAD if needed.
- Orient each section to put the visible outer surface away from supports where possible.

## Scripts
| Script | Does |
|---|---|
| `thicken.py` | SDF thickening CLI (wraps `thicken_core.py`) |
| `thicken_core.py` | the SDF method, plus optional back-side decimation |
| `remove_hidden_layers.py` | drop hidden double layers and folded-back flanges before thickening |
| `split_surface.py` | cut a design surface into sections with planes |
| `verify_solid.py` | closed, design vertices exact, back depth, self-intersections |

Needs: `numpy scipy trimesh libigl pyvista` (thicken), `networkx`; Blender's `bpy` for the self-intersection check.
