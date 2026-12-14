# build cages for a scale map, snap/mirror, then repair. usage: bash build_all.sh "front_clam:2 rear_clam:2 cabin:2 tail_panel:2 door_L:2 sill_covers:2"
cd /home/claude/miura
for kv in $1; do n=${kv%%:*}; s=${kv##*:}; k=sym; [ $n = door_L -o $n = sill_covers ] && k=nosym
  python3 cage_build.py $n $k qw/${n}_rem_p0_${s}_quadrangulation_smooth.obj | grep cage; done
python3 finalize.py > /dev/null 2>&1
python3 repair.py 2>&1 | grep -v "^Read\|Warn"
