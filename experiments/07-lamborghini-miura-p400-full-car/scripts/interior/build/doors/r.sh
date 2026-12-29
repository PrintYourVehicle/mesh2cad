#!/bin/bash
source ~/ve/bin/activate; export OMP_NUM_THREADS=1; cd /root/work/build/doors; PYTHONPATH=/root/work/tk python "$@"
