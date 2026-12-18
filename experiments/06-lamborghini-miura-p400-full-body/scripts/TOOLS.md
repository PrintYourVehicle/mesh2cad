# Experiment 06 toolchain (Miura P400 panels → SubD cages → NURBS → 3 mm solids)

Working folder: `/home/claude/v9`. Panel meshes (game mesh, already cleaned of hidden parts, mm, true scale, normals point OUT
of the car): `panels_clean/miura_p400_<name>.obj`. Axes: **x across the car (centre x = 0; +x is the car's LEFT side), y from front (−2174) to
rear (+2186), z up.** The car is symmetric about x = 0.

Method and rules: read `/home/claude/skills/mesh-to-subd-nurbs/SKILL.md` and `references/cage-design.md` first. They come from
the GT3 hood experiments (04, 05): `/tmp/m2c7/experiments/05-porsche-911-gt3-hood-clean-grid/README.md` lists the mistakes we made.

## Steps for a panel

1. **Peel the rolled edges** (game models roll every panel edge down over ~2–6 mm to fake sheet thickness; we add our own 3 mm wall):
   `python3 peel_edges.py panels_clean/miura_p400_<name>.obj targets/<name>.obj 6`
   Check first: list the feature chains and their distance to the edge (see `layout.Panel.report()`); if the outermost
   chains sit 2–6 mm from the edge all round, it is a roll → peel. The peeled mesh is the TARGET for layout and fitting.
2. **Read the panel**: `layout.Panel(name, 'targets/<name>.obj', half=True|False, sharp_deg=8)`; `p.report(20)` prints every feature
   chain (length, mean bend angle, convex share, 3D ends, flat-map ends); `p.plot('x.png')` draws the flat map (LSCM) with
   loops L#, chains c#. Use `secs.py` for sections through the mesh. Decide what each feature is (step / ridge / rolled edge /
   soft blend / fold / opening), WHICH chain is the top and which the bottom of a wall (check heights), and where features start and end.
3. **Lay out the cage** in a script `panels/<name>.py` (copy the structure of `panels/tail_panel.py`): nodes (by 3D anchor
   `xyz=` and/or flat-map `uv=`, optionally `snap='bnd'` or `snap=('chain', i)`), edges (`path='bnd'|'chain'|'line'`, `n` segments,
   `crease=tag`, `sharp=`), patches (4 node names in cycle order). `p.build(); p.write(cage.json, lines.json, mirror=True|False)`.
   - plain grid, lines boundary to boundary, doubled lines on walls/steps/folds, openings = cells left without a patch;
   - NO poles on creases (a pole is a point with 3 or 5+ edges inside the surface); if you need a pole, put it in a flat area;
   - few quads: dense only where the shape needs it (a whole tail-panel half is 15 quads);
   - creases only on real character lines; a rounded game-mesh edge of a few mm is best as a semi-sharp crease, sharpness ~3
     (2 rounds too much, fully sharp (10) sticks out 2–3 mm); a crease that ends at a sharp tip on the edge: mark that node
     `corner=True`; real outline corners: `corner=True` too;
   - centre panels: lay out the +x half (`keep_side=+1`), nodes on the centre cut must lie on x = 0 (snap to the boundary there);
     `write(..., mirror=True)` mirrors and welds.
4. **Fit**: `cd out; python3 /home/claude/skills/mesh-to-subd-nurbs/scripts/fit_subd_cage.py <name>_cage0.json ../targets/<name>.obj <name>_fit.json --lines <name>_lines.json [--mirror-x 0] --iters 12`
   (writes `<name>_fit_limit.npz`). Takes seconds to a few minutes.
5. **Check**: `python3 ../devwhere.py <name>_fit_limit.npz ../targets/<name>.obj 1.0` (uniform-area deviation, both directions,
   and WHERE the worst spots are); `python3 ../secs.py <name>_fit_limit.npz ../targets/<name>.obj out.png "x:VAL:a0:a1:b0:b1" ...`
   (sections, grey = mesh, blue = fit); `python3 /home/claude/skills/mesh-to-subd-nurbs/scripts/cage_quality.py <name>_fit.json`
   (poles, poles on creases, corner angles). Look at the pictures. Aim: p99 ≲ 1 mm both ways, max ≲ 2.5–3 mm and explained.
6. **Light pipeline stages** (NURBS sheet, .blend, SolidCraft reader check, Blender comparison):
   `cd /home/claude/v9; python3 pipeline.py <name> <name>_fit.json targets/<name>.obj --stages quality,nurbs,blend`
   **Do NOT run the `sdf`, `solid` or `checks` stages** (they need ~4 GB of memory and the machine has 7 GB; they run one at a time, after the layout).

## Lessons from the tail panel (already applied there)
- Rolled edges: peel them (above). Without peeling, a 5 mm roll spread over a 28 mm cage strip and broke the 3 mm solid.
- Identify features by measurement (chain listing, sections, heights), not by eye.
- Semi-sharp creases (sharpness 3) for small rounded edges; corner=True where a crease ends in a sharp tip at the outline.

## Lessons from the front clam, cabin, door and sill (apply them)
- **Outline corners**: find them by the outline's turning angle (a loop vertex turning > 40 deg), not by guessing a point
  on the edge. Three front-clam corners were first put 30-70 mm off the real corner and the fit missed 30-48 mm there.
- **Symmetric target**: compare the target with its mirror (sample, mirror x, distance). Peeling can eat one side differently
  (front clam: a 30 mm strip on one side only). If they differ, build the target from the good half + its mirror.
- **Openings with square corners** (vents, slots): put the opening-edge ring nodes exactly on the opening's corners and mark
  them `corner=True`; use a mitred offset for a rim loop; clean the opening outline first (close/open by 3 mm: game meshes have
  1-4 mm spikes there). Give the corner short spans: a grid line 20-40 mm from the corner (long 150+ mm spans next to a
  corner let the surface bulge 10-20 mm into the opening). Do NOT also make the rim corners corner vertices or crease the
  diagonal rim-to-edge edge on a narrow bar: on the front clam's 21 mm vent bar that folded the surface over itself.
- **Check every fitted surface for self-intersections**: `python3 ../selfx_surf.py <name>_fit_limit.npz` (uses bpy) (0 expected).
  Rings with 4-6 mm wide cells (a rim loop next to a narrow opening) fold over themselves; drop the rim loop there.
- **Long thin cells next to a crease bulge**: a creased fold needs a support line on each side (the doubled line). Without one,
  the front clam's crown crease bulged 6-10 mm over the flat strip next to it; with a line 45 mm inboard it fits.
- **No poles on creases**: ring outline corners are poles (valence 5). Stop a crease one row short of them instead of running
  it through.
- **Integer sharpness only** (2, 3, 10). A sharpness of 2.5 made Blender's surface differ from ours by 0.9 mm.
- **Fit hold**: `--hold 2` keeps the layout and lets creases sharpen; the default 3 can leave 3-5 mm at folds on big panels;
  1.5 lets support lines slide 50-100 mm. Measure the tangential slide of control points if you lower it.
- `pipeline.py` runs exactly the stages named in `--stages`; paths may be given relative to the working folder or out/.
- A low-poly game mesh is faceted: area-sampled deviation counts the chord sag of 100+ mm facets (1-3 mm on big panels).
  Say so in the notes when it is the cause, with a section showing it.
