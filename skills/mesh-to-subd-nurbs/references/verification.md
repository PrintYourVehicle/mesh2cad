# Verification checklist (do all of it before calling a surface done)

1. **Two-way deviation** (`scripts/deviation.py`): surface→mesh and mesh→surface. Large mesh→surface means a part of the mesh isn't
   covered: a corner slid away, or a lip or wall is missing.
2. **Deviation map** in the main projection: the error should be uniform. Hot spots point at a missing line or the wrong line type.
3. **Sections across every feature** (mesh in black, surface in red): steps, ridges, lips, edge roll. A feature that fits "on average" but
   is smoothed away shows up only here.
4. **Zebra / close-up renders against the mesh:** continuous stripes on smooth areas, a clean break exactly on creases, no swirls where
   creases end.
5. **Folds:** flipped normals vs the target (%), and self-intersecting triangle pairs (BVH).
6. **Symmetry:** the mirror map holds to below 1e-6 mm.
7. **Exports:**
   - STEP: read it back, count faces and free edges (the free edges should be exactly the open cage edges), and check validity;
   - `.blend`: run blendcheck, and also evaluate Blender's own subdivision and compare it with your evaluator (expect < 0.1 mm);
   - the interpolation error of the B-spline faces against the exact limit (skipped grid points).
8. **Look at what the user will see,** in the format they will open it in (shading, scale, units).
9. **Open edges:** `scripts/open_edges.py panel.step`. Every loop must be the outline or a real opening, and there must be no slit.
10. **Character lines:** `scripts/line_sharpness.py lines.json game=mesh.obj new=panel.step`. A line below about 80 % of the mesh's angle looks soft.
11. **Highlights:** `scripts/highlights.py old=a.step new=b.step --line x,z=450 --line z,x=250`. Compare versions of the same car; the numbers mean little on their own. A few bumps per metre are real shape.
12. **A second CAD program:** `scripts/solidcraft_check.py panel.step --cli /path/to/solidcraft-cli`. OpenCASCADE called sheets valid that SolidCraft had to leave faces out of.
13. **A trial print solid** (`step_to_mesh.py`, then the `print-ready-thickening` skill). It fails on slits and folds that both CAD programs accept.
