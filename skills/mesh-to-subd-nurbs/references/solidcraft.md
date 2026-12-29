# SolidCraft facts (read from its source; it is open source, Rust)

- **STEP import** reads `MANIFOLD_SOLID_BREP`, `BREP_WITH_VOIDS`, `SHELL_BASED_SURFACE_MODEL` (open shells become sheet bodies)
  and friends. It ignores wireframe and curve sets: a curves-only STEP shows "the file has no solids". To show curves, sweep them into thin tubes.
- Offset surfaces (`OFFSET_SURFACE`) are supported, but OpenCASCADE's own simple-offset solids failed a read-back check for us. Prefer pure B-spline faces.
- **Surface › Forms › Import Blender Forms** (`form.blend.import`) reads `.blend` mesh objects as editable SubD Forms:
  - modifiers: only Mirror (it must come before Subdivision) and Subdivision (Catmull-Clark; `boundary_smooth = ALL`; `use_creases` on;
    levels ≤ 4); any other modifier rejects the object;
  - control cage: **all quads**, manifold, consistent winding, at most 64 faces around a vertex, coordinates within 100,000 mm, and within the Forms size limits;
  - creases: edge attribute `crease_edge` and point attribute `crease_vert` (0..1, 1 = sharp);
  - units: the scene's `unit_settings.scale_length` (0.001 → coordinates are mm);
  - every supported mesh object becomes a Form, so don't put a reference mesh in the same file.
- Then **Finish Form** turns it into CAD surfaces, and **Surface Thicken** (on the finished Form or a surface body) makes a solid.
- `tools/blendcheck` is a standalone copy of the Blender reader. Run it on every `.blend` before handing it over.

## Command line (0.76)

`solidcraft-cli` ships inside the AppImage (`./SolidCraft*.AppImage --appimage-extract`, then `squashfs-root/usr/bin/solidcraft-cli`). `scripts/solidcraft_check.py` wraps it.
- `inspect.continuity` lists gap, angle and curvature jump of every edge, and the import log names faces it had to leave out. Read that log first: a missing face is the worst fault and is only a warning.
- Limits of that check: 4,096 edges per body and 64 bodies per file. Bigger files still open.
- Its thicken refused the single-face-per-quad panels of experiment 06. Not tried again on 07's large faces.
- Read from 0.76's behaviour, not from its documentation; newer versions may differ.
