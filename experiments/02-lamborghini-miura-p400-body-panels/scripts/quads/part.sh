# full pipeline for one part: prep -> QuadWild -> cage -> fit -> eval
set -e; cd /home/claude/miura; N=$1; SYM=$2; S=${3:-4}; QW=/home/claude/tools/quadwild-bimdf/build/Build/bin
python3 prep.py $N $SYM
cd qw; rm -f ${N}_rem* ${N}_*quadrangulation*; timeout 600 $QW/quadwild $N.obj 2 p35.txt > /dev/null 2>&1 || true
timeout 600 $QW/quad_from_patches ${N}_rem_p0.obj $S flow_s$S.txt > /dev/null 2>&1 || true; cd ..
test -f qw/${N}_rem_p0_${S}_quadrangulation_smooth.obj || { echo "QUADWILD FAILED for $N"; exit 1; }
python3 cage_build.py $N $SYM qw/${N}_rem_p0_${S}_quadrangulation_smooth.obj
SIDE=$([ $SYM = sym ] && echo "" || echo "+") python3 fit_generic.py $N
SIDE=$([ $SYM = sym ] && echo "" || echo "+") python3 eval_part.py $N
