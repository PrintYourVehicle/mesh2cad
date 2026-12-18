#!/bin/bash
cd /home/claude/v9
python3 pipeline.py front_clam front_clam_fit.json targets/front_clam_sym.obj --halves --mirror-half --stages sdf,solid,checks > out/front_clam_heavy.log 2>&1; echo done front_clam >> out/queue.log
python3 pipeline.py cabin cabin_fit.json targets/cabin.obj --halves --mirror-half --stages sdf,solid,checks > out/cabin_heavy.log 2>&1; echo done cabin >> out/queue.log
python3 pipeline.py sill_left sill_left_fit.json targets/sill_left.obj --stages sdf,solid,checks > out/sill_left_heavy.log 2>&1; echo done sill >> out/queue.log
python3 pipeline.py door_left door_left_fit.json targets/door_left.obj --stages sdf,solid,checks > out/door_left_heavy.log 2>&1; echo done door >> out/queue.log
