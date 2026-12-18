#!/bin/bash
# build + fit + deviation for the rear clam (helper, rear clam only)
cd /home/claude/v9 && DIAG=1 PLOT=${PLOT:-0} python3 panels/rear_clam.py > /tmp/rc_build.log 2>&1 || { tail -5 /tmp/rc_build.log; exit 1; }
grep -v "^quad" /tmp/rc_build.log | tail -4
cd out && python3 /home/claude/skills/mesh-to-subd-nurbs/scripts/cage_quality.py rear_clam_cage0.json | head -1
python3 /home/claude/skills/mesh-to-subd-nurbs/scripts/fit_subd_cage.py rear_clam_cage0.json ../targets/rear_clam.obj rear_clam_fit.json --lines rear_clam_lines.json --mirror-x 0 --iters ${ITERS:-12} --hold ${HOLD:-2} 2>&1 | tail -1
python3 ../devwhere.py rear_clam_fit_limit.npz ../targets/rear_clam.obj ${THR:-3} 2>&1 | tail -20
