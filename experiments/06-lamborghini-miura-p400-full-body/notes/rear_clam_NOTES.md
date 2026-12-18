# Miura P400 rear clam: SubD cage to NURBS (experiment 06)

Files: target `targets/rear_clam.obj` (prepared in the main run: rolled edges peeled at 6 mm), layout `panels/rear_clam.py`,
cage `out/rear_clam_cage0.json`, crease targets `out/rear_clam_lines.json`, fit `out/rear_clam_fit.json` + `rear_clam_fit_limit.npz`
(`--mirror-x 0 --iters 12 --hold 2`), flat map with cage `out/rear_clam_layout.png`, render `out/rear_clam_cage_views.png`,
worst-spot sections `out/rear_clam_sec_worst.png`, QA `out/rear_clam_qa.json`, NURBS `out/rear_clam_NURBS_surface.step/.brep`,
cage `out/rear_clam_SubD_cage.blend`. Helpers I wrote are in `rear_clam_work/` (`rc_common.py` feature polylines and rays,
`fit_rc.sh` build+fit+deviation, `devarea.py` clusters ranked by area, `devmap.py` signed deviation maps, `cagezoom.py`,
`render_zoom.py`, `chains_at.py`, `corners.py`, `peelcheck.py`; working pictures in `rear_clam_work/pics/`). No shared file was edited.

## Result

| | |
|---|---|
| Cage | **510 quads** (255 per half), 604 points, 174 crease edges (90 semi-sharp), 42 corner/pinned vertices, integer sharpness only (2, 3, 10) |
| Cage quality (fitted) | `510 quads; corner angle min 14 p5 56 max 176; quads with an angle < 40: 36; interior poles 2 (on creases 0); irregular boundary vertices 26` |
| Deviation, uniform area (devwhere, 40k samples) | surface to mesh p50 **0.27** / p99 **1.70** / max **4.52** mm; mesh to surface p50 **0.27** / p99 **1.75** / max **5.53** mm |
| Same, pipeline quality stage (60k samples) | surface to mesh 0.273 / 1.681 / 4.667; mesh to surface 0.273 / 1.769 / 6.096 mm |
| Self-intersections (`selfx_surf.py`) | 0 |
| NURBS sheet | 510 B-spline faces, sewn at 0.01 mm, valid, 196 free edges = the 196 open cage edges, interpolation error max 0.115 mm |
| SolidCraft reader (blendcheck) | accepted: 604 points, 510 quads, 174 edge creases, 42 vertex creases |
| Blender subdivision vs ours | max 0.018 mm, p99 0.0 (132,124 points) |

Above 3 mm: 0.1 % of the area each way. Above 1 mm: 5.0 / 5.2 %. p99 is 1.70/1.75, slightly above the 1.5 aim; what is left is
listed below (most of it is the tail-light bezel recess and the facets of the low-poly mesh).

## 1. Target and source mesh decisions

- Used `targets/rear_clam.obj` as given. **Symmetry**: target vs its mirror: p50 0.00, p99 0.00, max 0.27 mm. Symmetric.
- **What the peel removed** (`rear_clam_work/peelcheck.py`): 41,300 mm² (1.65 %), all in strips 2-5 mm wide along the outline. Along the
  valance front edge, the notch and the valance rear edge near (±450, 1950, 150), where the brief saw "a flat strip", the source has
  a 2-4 mm **upturned** lip (the fake thickness rolled upward there, so the strip's normals point the same way as the panel). Sections
  (`pics/rc_peel_valance.png`) show the peel took that lip plus at most 1-2 mm of flat. That moves the edge by 1-2 mm on a hidden
  underside edge. I kept the target as it is.

## 2. Features (measured: chains of the +x half `Panel(..., sharp_deg=8)`, sections in `rear_clam_work/pics`)

| Feature | Chains | Measurement | In the cage |
|---|---|---|---|
| Engine-opening lip (fender) | 62, 63/4 doubled (34+34 deg), 64 | vertical lip ~25 mm (x 551-580), lip top ~68 deg rounded | row L0 = lip bottom (outline), L1 = lip top, crease `lip` s3 |
| Front cross-bar | 33/35 (24+29 deg), 31, 25-29 | plate y 783-884, rear lip down to y 900; bar/wing seam c31 at x 550 | stations s1 (crease `bar_lip` s3) / s2 (outline) |
| Middle bar | 1 (98 deg), 0, 70, 2 | front flange y 1616-1624 (z 637→669), plate to y 1671; root seam with a 4 mm step (c70/c2) | stations sa (outline) / sb (crease `c1` s10) / sc (outline) |
| Crest of the wing top | 57/58 doubled (31+32 deg) → 55/59 | crest x 607→550; c61 (concave 20 deg) 5 mm inboard in front, 26 mm at the rear | row L2, crease `crest` s3 |
| Shelf along the tail-panel opening | 61 end, 66/69, measured | last 130 mm: flat 30 mm shelf + 8 mm rise to the crest; transverse valley at y ~2063 | row L1b (crease `shelf` s2 on measured foot), station sv1 (crease `band_valley` s2) |
| Crown | 44 + 51 doubled (17+19 deg), 42/43 at the front | x 794→725; in front (y 900-1350) a small step: concave c46 (37 deg) / c48 13-40 mm inboard | row L5, crease `crown` s3; support L4 near the concave line |
| Arch flange | fold 73-76-77-88-90-92-102-100-98-95-96 (~100 deg) + 84 (36 deg, 3 mm away); flare 81/82 (concave 14-17 deg) | flange 16 mm turned inward, fold ring continues along the lower rear quarter to x 561 | ring: rows L8/L9/L10 over the top, stations s1/s2/saf (front) and sc/sb/sa (rear, then along the bottom); crease `fold` s10 |
| Rear top fold | 121/122 doubled (44+44 deg) | ~88 deg fold, r ~3 mm | station se (top part), crease `top_fold` s10 |
| Rear vertical corner | 16 (46 deg) + 17 (25 deg) | rounded ~70 deg corner beside the tail light | station se (side part), crease `rear_corner` s10 |
| Ledge fold | 21 (65 deg) | rear face → down-facing ledge, z 342 | row L8 beyond P, crease `ledge_fold` s10 |
| Rear-opening side flange | 11, 10 (104 deg) + 109 (27 deg), 7 | flange ~16-25 mm, ends at the jog x 588 | station se below P, crease `side_fold` s10; side edge = station sR |
| Ledge / side-flange corner edge | measured | sharp corner from B (747,2061,336) up to the ledge fold next to P | sR between L8 and L9, crease `flange_corner` s10 |
| Tail-light opening L1 | 115-130, 22/23 (concave surround) | x 480-748, z 371-492; inner corners r 12-20, top-outer round r ~80, bottom-outer r ~12; bezel recess ~3 mm | cells left out; corner nodes at the middle of each round |
| Lower rear quarter | 97-113 (9-15 deg) | facet lines of the low-poly underside, no character lines | rows L11-L14, Rt; no creases |

**Outline corners** (loop turning angle, `rear_clam_work/corners.py`): front-bar jog (521,786) +59, (548,830) -62/-45; engine-opening
corners (564,902) (r ~25 round, -29/-35 over two vertices) and M0 (551,1617) -86; M3 (546,1675) +90; J1 (522,2166) +92 and the jog
J2 (516,2143); front-leg bottom corners (832,865) and (817,918) +73; flange end (559,1709) +98; valance root (564,1821) -89; notch
(516,1821) +77; flange end at the jog (587,1989) +85 / (588,2003) -97; rear-opening corner B. All are nodes with `corner=True`
(B, A0 and the arch-ring notch corners are concave with 3 faces).

## 3. Layout (one logical grid, `panels/rear_clam.py` header)

Rows run front→rear along the wing and round under the car. Stations run across, from the opening edges over the wing, down the
side and under the car. The bars, rear face and valance are parts of the same grid, not separate patches:
- **Bars**: the front bar is rows C/M/B/L0 × stations s0-s2. The middle bar is rows C/M/Lc/Lb × sa-sc. Each bar's lines continue across
  the wing as stations: s1/s2 become the arch's front flare and fold, sa/sb/sc become the arch's rear edge, fold and flare.
- **Arch flange ring**: over the arch top it is rows L8/L9/L10 (flare/fold/edge), and down its sides it is stations. The ring corners
  sit low on the arch sides (fold at z 420 front, z 400 rear). The front leg has rows F11/Ffb. The lower rear quarter has rows
  L11-L14/Rt, which start on the arch flange edge and the bottom flange edge, run rearward and wrap under into the valance.
- **Rear end**: station se is the rear-face outline crease: c121 (top fold) → K → c16 (rear corner) → P → c10 (side fold) → c7 →
  the valance rear edge. Station sR is the tail light's edge (top edge, big round and outer side), then the line under the light's
  outer corner, then the rear-opening side edge. The top rows L1b-L4 cross c121 and end on the light's top edge. The crown L5 crosses
  at K (crown, c121 and c16 meet there; valence 4, corner) and ends on the light's round. Side rows L6/L7 cross c16 and end on its
  outer side. L8 passes P and becomes the ledge fold c21. L9 ends at B. The rear face beyond sR has stations sR2/sR3/sR4/sM/sC.
  Inboard of the light it has rows T0 (top edge), T1, Tm (light top / middle of the inner edge), L7 (light bottom), L8 (ledge fold)
  and L9 (ledge edge).
- **Doubled lines**: L1/L2 (lip top / crest), L4/L5/L6 round the crown, L8/L9/L10 at the arch fold. Station sw runs ~25 mm in front
  of se over the whole length (top, side, side flange, valance) and supports the rear folds. Station sv1 sits on the shelf valley at
  the top and ~40 mm in front of the side fold on the side.
- **Openings** are cells left out: engine opening and tail-panel opening (outline in the half), arch notch, rear opening, valance
  notch, tail light.

**Poles**: 2 (one per side), at X, the lip-top corner over the middle bar's flange. The wing lip and the bar flange are one wall
that wraps a sharp vertical corner (c0). Developed, the wall is straight there, and the top surface round X spans 270 deg, so X is a
saddle point that needs 5 edges (wall corner, lip top, c1, bar root, station sb). The first version had X at valence 4: the corner
cell was folded along its diagonal and bulged 10-13 mm. Per the rules, the `lip` and `c1` creases stop one node short of X. Row Lc
(x 505) and station s5b's top end (y 1575) keep the creases' last, fading (dart) segments ~30 mm long.

**Crease table** (tag: sharpness, target): bar_lip 3 c35; lip 3 c62+63+64; c1 10 c1; crest 3 c57+55; crown 3 c42+44; fold 10
c73…96; top_fold 10 c121; rear_corner 10 c16; ledge_fold 10 c21; side_fold 10 c11+10+7; flange_corner 10 measured B→P;
shelf 2 measured foot line; band_valley 2 measured. Crease ends: K and P are corners (3-4 creases); the others end on the outline,
at the centre plane or at a vertex where another crease meets.

## 4. Worst spots (`out/rear_clam_sec_worst.png`, left to right) and causes

1. **X, the middle-bar lip corner** (±546, 1629, 665): 5.5 mm mesh→surface on ~3 samples. The uncreased pole (no crease may run through
   it) rounds the 98 deg c1 fold over its last ~10 mm into X. The cost of the no-pole-on-crease rule; a crease through X would remove it.
2. **Jog at the tail-panel opening's rear corner** (±525, 2161, 554): 4.9 mm on ~3 samples. The inner edge turns up 8 mm in its last 20 mm
   before the top fold (upturned lip at the jog), and the jog's two cells cannot follow it.
3. **Tail light's outer side** (±755, 2107, 403): 3.9 mm. Between the light edge and c16 there are only 10-20 mm, with a ~3 mm bezel
   recess (concave c22) in it. The single strip of cells is straight across.
4. **Band above the tail light** (x 560-720, z 495-510): ±2-3 mm; the largest area left. Same bezel recess (concave c23, a kink 15 mm
   above the light). A line along it cannot be ended: both its ends would land on the light's edge, which runs parallel to it, or
   would squeeze between P and the ledge fold (6 mm). So the recess is not modelled.
5. **K, the box corner** (±733, 2150, 536): 3.5 mm. Crown, top fold and rear corner meet in a rounded corner (c115-c120); the cage makes it
   one sharp corner vertex.
6. **Crown step in front** (x ~780, y 900-1300): up to ~3 mm, mostly 2-2.5. A 37 deg concave line 13-40 mm inboard of the crown. Putting
   L4 on it with a crease made things worse (see 5).
7. **Facets** (the side's stripes in `pics/rc_dev_all.png`, section y 1900): the side and lower quarter are long low-poly facets; the
   ±1-1.5 mm alternating bands follow the facet strips (chord sag). That is most of the remaining p99 area outside the rear end.

## 5. What I tried that did not work, or was changed

- **First layout** (390 quads): max 17-19 mm. Causes: the valance-root corner placed 30 mm off (moved to the measured -89 deg vertex);
  the engine opening's front corner is a 25 mm round over two vertices (node moved to its middle); the light's inner corner nodes sat
  at the ends of the rounds, so the inner edge bulged 9 mm into the opening (moved to the middle of the rounds; extra row Tm at the
  middle of the inner edge); the valance notch's inner side was one span over a curve (node moved).
- **Folded corner cells**: the wall corner at X (above) and the ledge/side-flange corner at B. B was a cell diagonal and missed by 7-10 mm.
  The fix moves the ledge-fold node next to P, so the line from B up to the ledge fold follows the corner edge, and creases that line.
- **Rear folds**: a semi-sharp (3) top fold rounded 15-18 mm off. Fully sharp (10) plus the support station sw 25 mm in front took
  p99 from 2.0 to 1.75.
- **Shelf near the rear of the inner band**: an extra row L1b plus a semi-sharp crease on its measured foot, and station sv1 moved onto
  the band's transverse valley. From 7 mm to under 3 mm.
- **Arch rear flange drooping 5 mm**: one boundary span across ~200 mm of the curved arch. Stations s2c and s5b were added.
- **Crown step crease** (L4 on c46/c48, sharpness 2), twice: no gain or worse (p99 2.17 vs 2.11; max 6.9). Reverted.
- **More fitter rounds** (20 instead of 12): p99 -0.05 mm only; kept 12.
- **Winding**: four hand-listed quads (bar corner, jog) were in the wrong cycle order. SolidCraft's reader rejected the .blend
  ("nonmanifold edge or inconsistent winding"). Fixed; the layout script now asserts consistent winding.

## 6. Open issues (honest)

- p99 1.70/1.75 mm is a little above the 1-1.5 aim. The rest is the bezel recess round the tail light, the crown step and facet chord sag.
- The arch flange ring corners make sliver cells (min angle 14 deg, 36 quads under 40 deg): a ring turning on a round arch puts the
  logical corner on a smooth curve. No self-intersections, but these cells deserve a look when thickening (the sdf/solid stages).
- 26 irregular boundary vertices: the opening, notch and arch-ring concave corners (3 faces), H2 on the light's top edge (3 faces), and
  J2 (concave jog corner with 2 faces, `corner=True`).
- Not run (lead's job): sdf, solid, checks stages.
