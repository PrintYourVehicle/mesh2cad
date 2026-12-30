# Scripts of experiment 08

Needs Python 3.11 or newer and `pip install numpy scipy trimesh networkx shapely rtree manifold3d build123d vtk matplotlib ezdxf reportlab pillow bpy`.
Set `P50_WORK` and `P50_OUT` first.

| Script | Arguments | What it does |
|---|---|---|
| `dump.py` | the three `.blend` files | game model to plain arrays |
| `skin_cage.py`, `skin_fit.py` | | cage by hand, then the fair fit. Uses `skills/mesh-to-subd-nurbs/scripts` |
| `skin_inner.py` | `-8 -5 -2.5 0.5 3.5 4 6.5 15 19 22 23` | one closed skin for each depth |
| `trim.py` | `lamps bumpers door_bits small` | run before `body.py`, which reads the hole positions |
| `body.py` | `lower upper belt door glass` | mouldings, door, glass, seals |
| `chassis.py` | `frame front rear wheels` | frame and running gear. Hard points are at the top of each block |
| `interior.py` | `seat steering shelf pedals levers soft` | |
| `hoop.py` | | pedal hoop, and its notches in the floor mat |
| `clash.py`, `motion.py` | `motion.py 0 25 -25` | overlaps between all parts, then with the wheels moved |
| `export_step.py` | `parts`, `body`, `mech`, `all` | STEP, read back and counted |
| `slice_all.py` | `0 1`, or `names <part>` | cut to the bed. Settings are in `slice_bed.py` |
| `check_print.py`, `maps.py` | | checks every print file, manifest, numbered map |
| `buck.py`, `buck_check.py`, `buck_extra.py` | | ribs and nesting, virtual assembly, flat panels and glass |
| `plans.py` | | PDF and DXF plans |
| `drive.py` | `-280` | motor and chain against all parts, with the rear wheel moved |
| `welds.py` | | weld lines of the frame |
| `tools3d.py` | `all` or names | pictures of tools and motors |
| `guide_pics.py` | `steps`, `parts 0 1` or names | pictures for the build guide |
| `guide.py` + `guide_text.py` | logo file | the build guide PDF, needs Chrome |
| `surf.py`, `collage.py` | names, scale; logo and output file | NURBS pictures and the share picture |
| `scene.py`, `scene2.py` | `render <view,...>`, `build` | pictures and the `.blend` |
