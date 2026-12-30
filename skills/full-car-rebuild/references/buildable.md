# From a model of a car to parts somebody can build

Learned in [experiment 08](../../../experiments/08-peel-p50-full-car/README.md). Read this when the parts must fit together, not only look right.

## Solids with real walls
- **Close the skin.** Run the cage over the windows, wheel openings and the floor, so that it is one closed solid. Openings are cut later.
- **Don't thicken, solve again.** For each depth t, solve the same cage so that its limit surface lies t mm inside, and write it as a closed solid too. A wall is `skin(0) - skin(4)`, a glass pane is `skin(0.5) - skin(3.5)` cut by the window outline, a door flange is `skin(4) - skin(15)`. All pieces fit because they come from the same family. Check the distance between two skins at a few thousand points.
- **Mesh with an absolute tolerance.** Several exporters scale the tolerance with the part, and long thin parts come out millimetres wrong. Compare mesh and CAD at a few points.
- Don't trust the kernel's volume on big trimmed faces. Use the closed mesh.

## Clash test
- Turn every part into a manifold solid and intersect all pairs whose boxes touch. 115 parts take five seconds.
- Judge by thickness, `2 x volume / area`, not by volume: large faces that only touch give a big volume of nothing.
- Then move things: steering lock, wheel travel, door. Also run one position that must fail, to see that the test works.
- **Look at every group in a picture.** A seat 430 mm beside its frame is a valid solid with no clash. Also look at the chassis without the body: whatever floats there is held by nothing strong. Our brake pedal did.

## Plans
Draw them early. Writing down the bolt, the bearing and the weld for every joint found mistakes no geometry check can find. Take the dimensions from the same constants that build the CAD.
Say plainly, once and where builders will read it, what has not been checked (we use the safety section of the guide), and point to it from every sheet. Steering, brakes and suspension need an engineer, and a script is not one.
- **Put a real motor in, with its real size, before you fix the chain line.** Ours ran into the arm brackets until we tried it (`drive.py`). A shaft near the pivot of the rear arm keeps the chain length almost constant.
- Weld map: outer edges of one piece that lie on another piece, drawn as beads (`welds.py`).

## Build guide
One HTML file of fixed A4 pages, printed to PDF by headless Chrome (`guide.py`). Grey for what is there, orange for what the step adds, names beside the picture with lines to the part. Pictures of tools and motors are modelled in Blender from simple shapes, so there is no licence question. Let the script print how many millimetres are left on each page.

## Pieces for a small printer
- Cut on a plain grid at 160 to 190 mm, split into connected pieces, then merge slivers into the neighbour if the pair still fits the bed.
- Pin holes for 1.75 mm filament fit in a 4 mm wall: 2 mm holes, 8 mm deep, only where the hole stays inside the wall all the way.
- Cut the number into the hidden side, and make a pulled-apart picture where every number can be seen at least once. Test that by script.
- Open every saved file again: size, closed, flat start on the bed.

## Plywood buck
- Split it where the body splits, so that every half can be pulled off.
- Rib edge = body surface minus the laminate. Take the smaller of the two sections at both faces of the plywood, so that no edge stands proud.
- Both ribs of a crossing must take the slot height from the same point.
- Put it together in 3D from the cut outlines, not from the design, and intersect the ribs.
