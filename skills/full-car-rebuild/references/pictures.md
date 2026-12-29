# Pictures

People judge a surface by its pictures, and so should you. Make the checking ones early.

## For checking (while you work)
- Zebra from front three-quarter, side, rear three-quarter and above, and along each body line from the nose and from the tail.
- Close-ups of each panel gap, each lamp, each window corner. Same camera for the mesh, the last version and this one.
- Use the CAD surface's own normals, not normals averaged from its triangles; averaged ones add waves that are not there.
- `scripts/showcase/viz.py` of experiment 07 draws shaded and zebra pictures in seconds, without Blender.

## For the README and for sharing
Experiment 07's [`images/`](../../../experiments/07-lamborghini-miura-p400-full-car/images/) is a set that worked:
1. **Mesh to NURBS:** the same view as game mesh, quad cage, surface and finished car, also merged into one picture.
2. **Character lines:** the painted car from many sides, the same with the lines drawn on it, and zebra.
3. **Spots people had criticised,** before and after, with the numbers, including the ones that are still wrong.
4. **Interior**, its stages, and an exploded view.
5. One overview sheet per set. For chat apps and social media pick 10–12, with the overviews first.

Settings: Blender Cycles, a dark studio with a few long strip lights (they draw the body lines), 1600 × 1000 or larger, lens 50–70 mm, camera at 1.2–1.7 m height. Orange or silver paint shows shape better than black or white.
Paint the inside of zero-thickness panels black. If wheels or anything else in the picture is not part of the rebuild, say so beside it.

The scripts are in [`scripts/images/`](../../../experiments/07-lamborghini-miura-p400-full-car/scripts/images/): `jobs.py` (exterior) and `ijobs.py` (interior) hold the list of cameras; `rl.py` has the materials and lights. They read from `~/w/`: change that first.
