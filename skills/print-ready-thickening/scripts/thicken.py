#!/usr/bin/env python3
"""Open surface (STL/OBJ, normals pointing OUT of the part) -> closed solid of given thickness, design surface kept exactly.
SDF method (thicken_core.py): back surface by marching cubes of a signed distance field, edge walls perpendicular to the
surface, material that would poke through another part of the surface trimmed automatically, back side optionally decimated.

usage: thicken.py surface.stl solid.stl [--thickness 3] [--mode back|front|both] [--quality standard|high]
                  [--decimate 0.9] [--voxel-budget 35e6]
Memory: about 4.3 GB at a 35e6 voxel budget. Run ONE part per process; split big panels (split_surface.py) rather than
raising the budget, because the voxel size grows with the part's area.
"""
import argparse, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thicken_core as tc
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('surface'); ap.add_argument('out'); ap.add_argument('--thickness', type=float, default=3.0)
ap.add_argument('--mode', default='back'); ap.add_argument('--quality', default='standard')
ap.add_argument('--decimate', type=float, default=0.9); ap.add_argument('--voxel-budget', type=float)
a = ap.parse_args()
tc.DECIMATE = a.decimate
if a.voxel_budget: tc.QUALITY_LIMIT[a.quality] = a.voxel_budget
info = tc.load_surface(a.surface); t = time.time()
res = tc.thicken(info, thickness=a.thickness, mode=a.mode, quality=a.quality)
tc.save_stl(res.mesh, a.out)
print(f'{os.path.basename(a.surface)}: {time.time() - t:.0f}s |', ' | '.join(res.log), '| warnings:', res.warnings)
