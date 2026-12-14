import sys, numpy as np
exec(open('/home/claude/miura/repair.py').read().split("PARTS = {")[0])
exec(open('/home/claude/miura/cage_build.py').read().split("name, sym, src")[0])
for f in sys.argv[1:]:
    V, F = readobj(f); F = np.array(F); b, m = badfaces(V, F)
    print(f.split('/')[-1], len(F), 'quads', m, 'bad %.1f%%' % (100 * b.mean()))
