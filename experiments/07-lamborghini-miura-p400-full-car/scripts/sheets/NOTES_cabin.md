# Cabin, door window frame, left sill (experiment 7)
Deviation is mm, mesh vertex to limit surface, unless noted. All quads, 0 poles in every piece.

| piece | quads | p50 | p99 | max | worst place |
|---|---|---|---|---|---|
| cabin_main (right half, mirrored at x=0) | 96 | 0.14 | 1.03 | 2.77 | pillar foot (752,-222,620); edge max 3.18 |
| door_frame: sail | 20 | 0.29 | 1.13 | 1.39 | edge max 1.53 |
| door_frame: bar (measured surface to mesh) | 14 | 0.57 | 1.62 | 1.98 | (792,622,669) |
| door_frame: cap | 5 | not measured | | | flat plate placed by hand |
| sill_left | 75 | 0.25 | 2.40 | 2.87 | intake lead-in (757,547,21), (717,282,10); edge max 3.1 |

- cabin_main: roof, gutter, A-pillar, cowl, piece inside the crest by the rear window. Crest edge follows curves/cabin_crest.json.
- door_frame replaces the genus-1 tube with THREE UNCONNECTED sheets in one cage file: sail with lip along the glass (crease 3), outer face of the rear bar, L-shaped top cap. The tube's inner and side faces are gone. Joints to the cap are butt joints, not sewn.
- The bar is ruled straight across between two fitted edges. Its foot (798,563,618)-(796.5,633,627) is on the skin, but is NOT part of door_belt.json, which has only the sail foot and the belt.
- door_belt.json has a real 14 mm jog at (771,-208)->(757,-195), and a short cut across at y 409-428.
- Known faults: cap overhangs a small notch by up to about 12 mm; sail zebra has a slight wave at the lower lip; sill zebra is about the same as exp 06, not better, and uneven by the diagonal intake.
- Not checked: self-intersection, Blender import, SolidCraft reader, gap between piece edges and the final trimmed skin.
- Rebuild (from sec/): `python cabin.py 1e9`, `python door.py`, `python sill.py`. Images: img/sec_cabin.png, sec_door.png, sec_sill.png.
