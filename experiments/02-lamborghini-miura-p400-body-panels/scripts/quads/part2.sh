# one part: half -> QuadWild -> mirrored, welded quad mesh -> coverage check
cd /home/claude/miura; N=$1; SYM=$2; S=${3:-3}; QW=/home/claude/tools/quadwild-bimdf/build/Build/bin
python3 prep.py $N $SYM
cd qw; rm -f ${N}_rem* ${N}_*quadrangulation* ${N}_*.txt 2>/dev/null; timeout 900 $QW/quadwild $N.obj 2 ${PCFG:-p35.txt} > ${N}_qw.log 2>&1
timeout 900 $QW/quad_from_patches ${N}_rem_p0.obj $S flow_s$S.txt > ${N}_qfp.log 2>&1; cd ..
F=qw/${N}_rem_p0_${S}_quadrangulation_smooth.obj
test -f $F || { echo "QUADWILD FAILED for $N"; tail -3 qw/${N}_qw.log qw/${N}_qfp.log; exit 1; }
python3 qcheck.py $N $F one
python3 cage_build.py $N $SYM $F
