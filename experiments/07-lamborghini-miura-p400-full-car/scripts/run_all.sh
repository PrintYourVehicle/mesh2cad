#!/usr/bin/env bash
# Rebuild the eight outer panels from the frozen master skin. Usage: bash run_all.sh <empty work folder>
# The skin fit itself (skin/master.py, weld.py, mfit.py, mfit_D.py, blend.py) is not part of this script; output/cages/master_skin.json is its result.
# Needs: Python 3.11, numpy scipy trimesh shapely networkx pillow rtree libigl cadquery-ocp==8.0.1.2 (bpy for the .blend and the car renders), gcc.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); EXP=$(dirname "$HERE"); export M2C_REPO=$(cd "$EXP/../.." && pwd) M2C_SKILL="$(cd "$EXP/../.." && pwd)/skills/mesh-to-subd-nurbs/scripts"
W=$1; mkdir -p "$W/out/panels" "$W/sec" "$W/sec_before_join" "$W/img"; cp "$HERE"/{skin,panels,check,print,showcase}/* "$W"/
cp -r "$EXP/input/curves" "$EXP/input/targets" "$W"/; cp "$EXP"/input/sheets/*.json "$W/sec_before_join/"; cp "$EXP"/input/sheets/*.json "$W/sec/"; cp "$EXP/output/cages/master_skin.json" "$W/out/skin8.json"
cd "$W"; export PYTHONPATH=$PWD; gcc -O3 -shared -fPIC -o zcore.so zcore.c -lm
python mkcurves.py; python quadopen.py; python joinedges.py          # trim curves; plain sheets laid on the skin
for p in front_clam door_left quarter_left rear_clam; do python panels.py $p; done
python assemble.py                                                   # -> out/panels/*.step, .brep, .npz
