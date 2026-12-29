# One skin, then cut the panels

For a set of panels that together form one surface, such as a car's outer body. Done once, on the Miura P400 (experiment 07); its scripts are in
`experiments/07-lamborghini-miura-p400-full-car/scripts/`. [Which of them fit another car](../../full-car-rebuild/references/script-map.md). General tools for steps 2, 3 and 8 are in this skill's `scripts/`.

## Steps

1. **One cage for the whole outer skin**, half plus mirror, no creases. Rows follow the body lines nose to tail: one row on the line and a close one on each side, for **every** line you want to see, also those on the bonnet. Columns ignore the panel gaps. Openings are ignored too: the
   skin passes over headlights and vents, and they are cut later.
2. **Fit for smoothness.** Targets are the mesh's *vertices*, never points on its flat facets. Use robust weights, and a smoothing term on the change of curvature (third
   differences along rows and columns). Check zebra, raise the smoothing locally where stripes wobble, then freeze the skin. Tool: `fair_fit.py`; list the rows that carry lines with `--keep`. Compare the lines' angles (`line_sharpness.py`) *before* freezing:
   afterwards every panel depends on the skin.
3. **Write large exact faces.** Where the cage is regular, its points are the control net of a uniform bicubic B-spline. Take the largest rectangles. Check every cell against
   the limit surface (0.03 mm). Cells beside irregular points become single patches interpolated through limit points. Tool: `large_faces.py`.
4. **Draw outlines as fair curves on the skin.** For a shut line, average the two mesh edges into one centre curve and offset it half the gap to each side.
5. **Trim in (u, v).** Invert the curves into each face, split the face into cells, keep the cells that lie on the panel.
6. **Flanges and lips** are strips whose first row is the trimmed edge itself.
7. **Parts that are not on the skin** (roof, pillars, window frames) get their own pole-free grids. Lay the joining edge on the skin, then use *that edge* as the skin's trim curve.
8. **Sew, then look at every loop of open edges**: length and place. An extra small loop is a crack. Tool: `open_edges.py`, which also finds slits that open at the outline.

## Rules learned

- Smoothness costs fit. Expect p99 to rise by 1–3 mm on a low-poly mesh, most of it at crisp folds.
- Both sides of a joint need vertices at the same places. Pass each neighbour's vertices on and split the edge there.
- Point spacing along an interpolated curve must grow gradually away from a tight corner. A long empty span beside a dense corner swings by more than 1 mm.
- Weld doubled points on the centre line before fitting; a twin 0–3 mm away is an open slit.
- A sewing tolerance hides gaps from OpenCASCADE's validity check. Open the STEP in a second program with `solidcraft_check.py`. By hand: `solidcraft-cli run continuity.json --in panel.step --results --json-out out.json`
  with `[{"command":"inspect.continuity","params":{"samples":9}}]` lists gap, angle and curvature jump for every edge, and warns about faces it had to leave out.
- Measure highlight quality as bumps and variation of curvature along fixed lines, away from edges and openings (`highlights.py`). Comparing a surface with a blurred copy of itself punishes real shape.
- For print meshes, weld the tessellation by the CAD model's shared edges (`step_to_mesh.py`). Welding by distance folds slivers over.
- After sewing, look for open edges that run side by side less than a few mm apart (`open_edges.py`). A slit that opens at the outline is part of the outline loop, so counting loops misses it.
