# Miura interior, experiment 07: guide for part builders

Goal: rebuild interior parts of a Lamborghini Miura P400 from a cleaned game mesh as **quad cages → Catmull-Clark SubD → NURBS (one B-spline
face per quad)**. Every part will be opened and looked at close up. Earlier experiments had good numbers on
bad surfaces, and the feedback named: ovals that were not oval, creases that start and stop, wobbly zebra lines, uneven part edges. Judge by looking, not only by p99.

Axes, mm: x across (+x = car's LEFT = driver side), y front (-) to rear (+), z up. Source meshes are already scaled: `/root/work/src/*.obj` (index.json).
Game decals and stitching are already removed. **Never** model logos, text, stitch lines or gauge print.

## Setup
Work in `/root/work/build/<group>/` (your own folder; scripts named by part). Run with:
`source ~/ve/bin/activate; export OMP_NUM_THREADS=1; cd /root/work/build/<group>; PYTHONPATH=/root/work/tk python part.py`
Then `from itk import *`. READ `/root/work/tk/itk.py` first (short; docstrings say everything) and `ras.py` only if needed. **Don't edit tk/**; if you
find a bug, work around it in your own script and report it. The machine has 4 cores and 7 workers: no heavy jobs, keep one process at a time,
runs under a minute. Don't touch other groups' folders, git, or /mnt.

## Method per part
1. `m=load(...)`, `describe(m)`, look at it (`ras.render`, `sections`, `loops`, `fit_circle`). Measure; don't guess.
2. Choose construction. Round things: `revolve`/`tube` with TRUE radii (circle correction built in) so circles are really round, about the axis
   measured from the mesh, not a fit to a faceted polygon. Freeform (seat, dash pad, pods): design a clean grid on the part's own lines, sample points
   from the mesh, `interpolate` or `fit` with tagged creases. Flat/prismatic trim: few quads with creases.
3. Few, big, even quads; lines run edge to edge along the design lines; doubled lines (support loops) at folds; creases (10) only on real sharp
   edges, semi-sharp 3 (integers only) for small rounded edges; a crease must run to an edge or close on itself, never stop mid-surface.
   Outline corners: `corner()`. Holes: leave cells out, or a ring whose corner poles sit in flat surface, never on a crease. `cap()` has 4 poles at its
   grid corners on the ring: on visible parts add one more ring inside the flat before capping, so that poles aren't on a crease.
4. Game shortcuts to clean: rolled fake-thickness edges, hidden double layers, back sides nobody sees, open undersides. Make parts closed solids where the
   real object is a solid (knobs, levers, wheel rim, headrest, seat, pedals): close hidden undersides simply. Panels/trim stay open sheets with
   `save(..., solid=3.0)` (or 2.0 for thin trim). Faces must point to the visible side: `orient(...)`; walls are added behind.
   Give coarse game polygons their obviously intended smooth shape (a 12-gon bezel is a circle), and say so in notes.
5. `save(cage, group, target=mesh, solid=..., mirror_copy=True (names with 'left'), material=..., views=...)`. Separate physical parts = separate saves;
   small repeats (screws, 5 switches) can be one Cage with several pieces.
6. **Open sheet.png with Read for every part**, plus close-up crops (`sheet(..., crop=(xyz, width_mm))`) at every tricky spot (corners, ends of
   creases, openings). Compare with the game mesh row. Fix lumps, pinches, wavy zebra, missing features, blue (back-side) patches. Iterate until you'd show it.
Targets: 0 self-intersections (surface AND solid), STEP valid, reader ok, 0 poles on creases where avoidable, deviation p99 ≲1.5 mm on big parts,
≲0.7 mm on small ones, larger only where the game mesh is faceted (explain in `notes=`).

## Report back (under 250 words)
Table: part, quads, p99, selfx surface/solid, one-line verdict from LOOKING at it. Then: what you left out or simplified, anything still not good.
Be honest; I will look at every picture myself.
