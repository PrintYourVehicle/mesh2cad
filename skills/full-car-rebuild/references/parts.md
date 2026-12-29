# Interior, lights and trim

## Which method for which part

| Part | Method |
|---|---|
| seats, dash pad, door cards, pods, headrests, boots | quad cage, SubD, NURBS (`mesh-to-subd-nurbs`) |
| rims, dials, knobs, bezels, steering wheel | true revolves and tubes, with the axis and radius measured from the mesh. A 12-sided bezel in a game mesh is a circle |
| lamps, grilles, louvres, glass, channels, seals, chrome, badges, exhaust | plain CAD (extrude, revolve, sweep, loft) with build123d, closed solids |

Experiment 07's part guide, written for helpers, is [`interior/tk/GUIDE.md`](../../../experiments/07-lamborghini-miura-p400-full-car/scripts/interior/tk/GUIDE.md). Copy it, change the scale and paths, and hand it out.

## Order
1. Freeze the skin and publish the finished panel sheets. Trim that is built on an older panel has to be moved.
2. Measure from the original model, not from the peeled targets: lips, seals and lamp rims are only there.
3. Build the left side and mirror it. Wipers, lettering, the driver's side and the seat belts are not mirror pairs.
4. One script per group with a table of gaps and overlaps at the top, so that a moved panel means changing numbers and running again.
5. Read every STEP back in OpenCASCADE and in SolidCraft and compare the number of bodies.

## Facts worth knowing
- **Headlights are rarely circles.** The Miura's ring is a raked oval, 254 × 280 mm. Fit an ellipse to the mesh first.
- **Window channels:** a chrome strip, a seal and the glass, each its own solid, running round the opening's edge curve.
- **Hidden backs are guesses.** Say so in the write-up, with the thickness you chose.
- **Give every body its own name and its own geometry.** Two moved copies of one body lost a name in the STEP file.
- build123d's mesher reads its tolerance relative to the part's size. Pass an absolute one, or long edges go flat in pictures.
- Export regular areas as exact bicubics. The interior went from 1.3 GB to 470 MB.
- Check the interior against the **3 mm** panels, not against the sheets.
- Parts that overlap where they mate are fine for a model to look at, and not for printing or machining. Say which one it is.
- Leave out logos, printed text and stitching.
