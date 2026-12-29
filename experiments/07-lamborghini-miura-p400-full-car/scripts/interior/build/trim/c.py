from v import *
L='pillarTrim_a.blkleather_mgl'
for n,p in((L,0),(L,2),(L,5),('pillarTrim_a.carpet_001',1),('overheadConsole_a.chrome',0),('overheadConsole_a.blkleather_mgl',0)):
    print('##',n,p);dump(load(n,pieces=[p]))
