import sys,pickle;sys.path.insert(0,'/root/work/tk')
import ras,numpy as np
A=pickle.load(open('/root/work/asm.pkl','rb'))
H=('headliner','visor','overhead','mirror','windscreen')
M=lambda f:[(p['V'],p['F'],p['col']) for p in A if f(p['name'])]
nr=M(lambda n:not any(h in n for h in H));cut=M(lambda n:not any(h in n for h in H) and not('right' in n and 'door' in n))
S=(900,620);r=[]
for mode in('shade','zebra'):
    r.append([ras.render(nr,(-.5,.75,.75),S,mode=mode),ras.render(cut,(-1,.15,.35),S,mode=mode)])
ras.tile(r).save('/root/work/rev/step_views.png')
