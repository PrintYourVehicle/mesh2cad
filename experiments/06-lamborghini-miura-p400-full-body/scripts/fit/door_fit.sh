#!/bin/bash
# rebuild + fit + deviation + quality for the left door
cd /home/claude/v9 && python3 panels/door_left.py 2>&1 | grep cage || exit 1
cd out && python3 /home/claude/skills/mesh-to-subd-nurbs/scripts/fit_subd_cage.py door_left_cage0.json ../targets/door_left.obj door_left_fit.json --lines door_left_lines.json --iters ${ITERS:-12} "$@" 2>&1 | tail -1
python3 ../devwhere.py door_left_fit_limit.npz ../targets/door_left.obj 1.0
python3 /home/claude/skills/mesh-to-subd-nurbs/scripts/cage_quality.py door_left_fit.json
