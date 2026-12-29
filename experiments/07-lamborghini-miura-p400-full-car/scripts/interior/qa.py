import sys;sys.path.insert(0,'/root/work/tk')
from asm import *
P=parts();bad=0;print(len(P),'parts',sum(p['qa']['quads'] for p in P),'quads')
print(collections.Counter(p['qa'].get('material') for p in P))
for p in P:
    q=p['qa'];o=[q['surface']]+[v for k,v in q.items() if k.startswith('solid_')]
    for s in o:
        st=s['step']
        if s['self_intersections'][0] or isinstance(st,str) or not st['valid'] or 'FORM' not in s['solidcraft_reader'] or st['faces']!=st['quads']:print('BAD',p['group'],p['key'],s['self_intersections'],st);bad+=1
print('bad',bad)
