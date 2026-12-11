# SolidCraft MCP: commands used and traps

Connect: the app runs with `solidcraft --control 27878 <design.sc>`. For anything non-trivial, read the server's own
`skill_reference {"skill":"solidcraft-modeling"}` first.

## Commands this workflow uses
| Purpose | Command |
|---|---|
| look at it | `screenshot {source:"model", camera:{target,yaw,pitch,distance}}`. Set the camera explicitly; the default iso view may be badly framed |
| import CAD | `file.insert_step {path}`: reads STEP, IGES and 3dm. **Read its warnings**: they are the B-rep checker's findings |
| verify NURBS | `body_topology {body}`: every face `surface_type: spline`, `exact: true` |
| size / closed / volume | `measure {summary:true}` / `measure {body}` (area, face/edge counts, `closed`) |
| defects | `inspect_design` → `defects` (`needs_repair` means fix it upstream; `repaired` is usually fine) |
| deviation | `pointcloud.insert {path,name}` + `pointcloud.deviation {cloud, body, tolerance}` |
| sections of the mesh | `mesh.section_stack` (it works, but Python slicing is easier to script) |
| mirror a finished part | `solid.mirror {bodies, plane:"YZ"}` |
| join surfaces | `surface.stitch {bodies, tolerance, allow_open}` (strict, see below) |
| export | `file.export_step {path, bodies}`, `file.export_stl {path, bodies, chord:0.02}` |
| tidy | `body.rename`, `browser.visibility {visible, items}`, `timeline.delete {features}`, `pointcloud.delete`, `save` |

## Traps
- **The sandbox folder.** The MCP reads and writes only inside `%TEMP%\solidcraft-mcp-<pid>-…\`. Copy files in before an import and copy
  the results out afterwards. The folder name changes with the server's process id.
- **`pointcloud.deviation` is slow on big clouds.** 110k points ran for over an hour and froze the app, and it **cannot be cancelled**.
  Use ≤ 5k points (3k samples took about 2 min) and do the dense checks in Python. If the app freezes: stop that one SolidCraft window process
  (not the MCP bridge process), then relaunch it with `--control 27878 <file.sc>`. The user will see a "Recover unsaved design?" dialog; Discard is
  correct if you saved after the last change.
- **`surface.stitch` is very strict** (≈ 0.001 mm). It refused two mirrored halves with 0.05 mm gaps. Write the joined shell yourself, with
  shared edges.
- **`surface.thicken`** refuses offsets larger than the smallest concave radius (see thickness.md).
- **No IGES export.** Use `scripts/igesio.py`; the importer rejects B-spline surfaces with more than about 4,000 control points per direction.
- **Import messages and what they mean:**
  - "pcurves failed: an edge lies X mm off the face" → the edge and the surface disagree. Use C0 corners and shared edges, and put the trims on the surface.
  - "Control Net doubles back on itself" → a strip's rows reverse; see surfacing.md rule 6.
  - "faces turned over: their loops disagree with their same_sense" → your same_sense is inverted. The importer flips them, but fix it.
  - "edges lie off their faces' surfaces by more than 0.001 mm: their tolerances are the gaps they have" → fine up to ~0.2 mm.
  - "spline patches continued past their knot range to their faces' trims" → a trim curve pokes slightly outside the surface domain; harmless.
- The importer places an OBJ with a **translation** of its own. Record it, and apply it to every reference cloud.
- `batch` with `dry_run: true` is a cheap way to test an import (an IGES round trip, say) without adding it to the design.
