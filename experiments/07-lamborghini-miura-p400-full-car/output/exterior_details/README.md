# Experiment 07: Miura P400 exterior details

Lights, vents, window channels, glass and trim as closed CAD solids. Same scale and axes as experiment 06 (source model x1001.378; mm; +x = car's left, -y = front, z up).

| STEP file (`step/miura_p400_*.step`) | Parts | What is in it |
|---|---|---|
| headlights | 20 | per side: upper and lower eyelash grille, pivot rod, pod, chrome ring, fluted lens, reflector, bucket, bulb, socket |
| fog_lamps | 20 | the rectangular lamps in the mouth |
| nose | 29 | bonnet vent grilles, mouth frame, mouth and chin mesh, round mouth lamps, amber side markers, badge |
| windows | 54 | windscreen trim, seal and glass; side window channels, chrome, waist seals and glass; wipers, washer jets; door louvres, handle, lock |
| rear | 49 | 6 engine louvres, rear grille and surround, tail lamps, plate and lamps, boot lock, exhaust, silencer box, fasteners |
| badges | 12 | rear scripts, side marks, slotted roof vent plates |
| liners | 4 | black boxes behind the fog lamps; optional pans under the bonnet vents |
| race_kit (optional) | 18 | aftermarket parts found in the source: splitter, wing, stays, sill grilles |
| roof_vent_cutters (tools) | 48 | subtract from the roof to open the vent slots |

188 parts for the stock car, 206 with the race kit. `blender/miura_p400_exterior_details.blend` holds meshes of all of them, one collection per file; the race kit and cutters are hidden.
These are meshes for viewing. Edit the STEP files.

## How it was made
- These are mechanical parts, so they are drawn as plain CAD (extrusions, revolves, sweeps, lofts) from measurements of the mesh. The SubD method of experiments 04-06 is for body panels.
- Left side built, then mirrored. The wipers and the lettering are not mirror pairs and were built separately.
- Each script has a `MATE` table at the top with gaps and overlaps to the panels; change it and rerun.
- Five workers built the first pass in parallel, one group each. Three more replaced the guessed lamps, glass, wipers and tailpipes when the full model arrived.

## Checks
- Every part, read back from STEP: valid, closed, no open edges. OpenCASCADE's self-intersection check finds 0 faults on the 206 car parts. It was not run on the 48 cutters.
- `qa/*.json` has each part's distance to the mesh. Large values are mostly CAD backs and inner walls that the source, a skin, does not have.
- `qa/parts_touching.json` lists left-side and centre parts that run into each other by more than 0.3 mm. Fasteners and louvre ends are meant to. The left wiper rubber sinks 1.2 mm into the windscreen seal.
- SolidCraft 0.76 (`solidcraft-cli`) opens all nine files: every body arrives closed, 281 of 281. It logs small repairs on import; the largest is an edge 0.29 mm off its face, on the windscreen seal or trim. Body volumes agree with OpenCASCADE within 4 %; where they differ by more than 1 %, a fine mesh of the same body sides with SolidCraft.
- Looked at close up on the experiment 07 panels saved on 29 December between 02:55 and 03:09 UTC.

## Measured or guessed
- **Measured from the full model:** outlines, positions, lamp rings and lenses, glass surfaces, seal faces, wipers, tailpipes, lettering, louvres, grille pitch.
- **Guessed:** thicknesses (glass 4 mm, chrome strip 1.2 mm, housings 1.5-2.5 mm), hidden backs of the seals, lens flutes, bulb sockets, headlight pod depth, screw slots, sill grille slot pattern, and the exhaust run from the cross pipes into the silencer.
- **Added, not in the source:** bonnet vent pans, roof vent plates.
- **Changed on purpose:** the rear grille surround is 2.4 mm larger all round than in the source so it tucks behind the panel; slats and mesh set to one even pitch; wipers lowered up to about 9 mm onto the glass, where the source has them hovering; the number plate is blank; the badge is a plain shield.

## What did not work
- Some widths of the rear grille surround gave a solid that OpenCASCADE called clean but SolidCraft refused to import. Open every STEP in SolidCraft and count the bodies.
- Guessing the headlamp as a 178 mm circle. The full model has a raked oval ring, 254 x 280 mm.
- Fillets where the grille uprights meet the frame, and bevels on the lettering, failed in OpenCASCADE. Those edges are square.
- build123d's mesher treats its tolerance as relative to part size, which flattened long edges by up to 9 mm in pictures. `common.tess()` fixes it.
- Two bodies that are moved copies of each other lost one name in the STEP file. `common.own()` fixes it.

## Still open
- A thin line of light still shows at the top outer corners of the rear grille, between its surround and the rear clam.
- The outer 50 mm or so of the right wiper blade floats off the glass.
- The mouth frame stops about 9 mm short of the source's sharp tip at each end.
- Zebra lines bend slightly just behind the rolled front edge of the first engine louvre.
- The tail lenses are plain, without moulded ribs.
- The side badge's lettering and the bull on the nose badge are not modelled; they are pictures in the source, not shape.
- Not included: wheels, tyres, brakes, suspension, underbody. No door mirrors: the source has none.

## Rebuild
`pip install bpy build123d scipy trimesh shapely pillow`, then in `scripts/`: `python3 dump_source.py <full model .blend>`, `python3 parts/<group>.py` for each group (nose before liners), `python3 final.py`, `python3 to_blend.py out.blend`.
Set `PANEL_DIR` to the folder with the outer panels for the pictures.
