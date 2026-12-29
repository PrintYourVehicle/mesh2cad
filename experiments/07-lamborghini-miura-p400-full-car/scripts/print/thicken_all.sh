TK=${M2C_REPO:-../../..}/skills/print-ready-thickening/scripts
one(){ python $TK/thicken.py out/print/$1_surface.stl out/print/$1_3mm.stl --thickness 3 --voxel-budget 35e6 --decimate 0.9 > out/print/$1.log 2>&1; python $TK/verify_solid.py out/print/$1_3mm.stl out/print/$1_surface.stl > out/print/$1.verify 2>&1; echo done $1; }
export -f one; export TK; printf '%s\n' tail_panel sill_left door_left cabin_L front_clam_L rear_clam_L | xargs -P 2 -I{} bash -c 'one {}'
