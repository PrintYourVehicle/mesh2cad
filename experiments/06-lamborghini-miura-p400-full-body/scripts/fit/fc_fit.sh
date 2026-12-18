#!/bin/bash
# build + fit + deviation for the front clam; env vars pass through to the layout script
cd /home/claude/v9 && python3 panels/front_clam.py >/dev/null 2>&1 || { python3 panels/front_clam.py 2>&1 | tail -3; exit 1; }
cd out && S=/home/claude/skills/mesh-to-subd-nurbs/scripts
python3 $S/fit_subd_cage.py front_clam_cage0.json ../targets/front_clam_sym.obj front_clam_fit.json --lines front_clam_lines.json --mirror-x 0 --iters 12 --hold 2 2>&1 | tail -1
python3 ../devwhere.py front_clam_fit_limit.npz ../targets/front_clam_sym.obj ${THR:-3} 2>&1 | tail -18
