# Scripts for the pictures in `images/` 1 to 6

They were used once on one machine and read from `~/w/` (a clone of the repository in `~/w/repo/`, meshes cached in `~/w/geo.pkl`). `geo.py` also reads each panel's `.npz`, which
`../panels/assemble.py` writes to `out/panels/`, from `PAN` (`~/w/panels/`). Change these paths first. Blender's `bpy` (Cycles on the CPU) and Pillow are needed.
The wheels (`~/w/wheels.blend`) are not in this repository; leave them out or bring your own.

| Script | Does |
|---|---|
| `geo.py` | collects the game mesh, both experiments' surfaces, the cage and the body-line rows |
| `dumpgame.py` | interior meshes of the game model, decals dropped |
| `rl.py` | materials (paint, wireframe, zebra), studio lights, render function |
| `jobs.py`, `ijobs.py` | every exterior and interior picture: camera, lens, parts. `python jobs.py <scale> <samples> <name prefix>` |
| `compose.py`, `icompose.py`, `contact.py` | side-by-side pictures with captions, overview sheets |
| `lines.py`, `fold_edges.py`, `fold2.py`, `hl.py`, `chart.py` | body lines, line sharpness, headlight ellipse, the chart. For another car use `line_sharpness.py` in the `mesh-to-subd-nurbs` skill |
